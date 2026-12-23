/**
 * API Service for communicating with LegalSaathi AI backend.
 * Enhanced with state jurisdiction tracking, incident date temporal alignment,
 * PII redaction controls, statute version registry, and retrieval engine comparison.
 */

const API_BASE = import.meta.env.VITE_API_URL || '/api';

export async function sendChatMessage(
  query,
  language = 'auto',
  history = [],
  jurisdictionState = 'National',
  incidentDate = null,
  retrievalMode = 'hybrid',
  aiProvider = 'auto'
) {
  const payload = {
    query,
    language,
    history,
    auto_detect: language === 'auto',
    jurisdiction_state: jurisdictionState || 'National',
    incident_date: incidentDate || null,
    retrieval_mode: retrievalMode || 'hybrid',
    ai_provider: aiProvider || 'auto'
  };

  const response = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `Server error: ${response.status}`);
  }
  return response.json();
}

export async function transcribeAudioRecording(audioBlob, language = 'auto') {
  const formData = new FormData();
  const extension = audioBlob.type.includes('mp4') ? 'mp4' : 'webm';
  formData.append('file', audioBlob, `voice-question.${extension}`);

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 120_000);
  let response;
  try {
    response = await fetch(`${API_BASE}/speech/transcribe?language=${encodeURIComponent(language)}`, {
      method: 'POST',
      body: formData,
      signal: controller.signal
    });
  } catch (error) {
    if (error.name === 'AbortError') {
      throw new Error('Voice transcription took too long. Try a shorter recording, then tap the microphone again.');
    }
    throw error;
  } finally {
    clearTimeout(timeoutId);
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || 'Voice transcription failed. Please try again or type your question.');
  }
  return data;
}

export async function synthesizeSpeech(text, language = 'en') {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 90_000);
  let response;
  try {
    response = await fetch(`${API_BASE}/speech/synthesize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language }),
      signal: controller.signal
    });
  } catch (error) {
    if (error.name === 'AbortError') {
      throw new Error('Preparing the voice took too long. Tap Listen to try again.');
    }
    throw new Error('Could not connect to the voice service. Check that the app server is running, then try again.');
  } finally {
    clearTimeout(timeoutId);
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Could not prepare the voice. Tap Listen to try again.');
  }
  const audioBlob = await response.blob();
  if (!audioBlob.size || !audioBlob.type.includes('audio')) {
    throw new Error('The voice service returned no playable audio. Tap Listen to try again.');
  }
  return audioBlob;
}

export async function normalizeScript(text, language = 'auto') {
  if (!text || !text.trim()) return { text: '', language: 'en', converted: false };
  try {
    const response = await fetch(`${API_BASE}/speech/normalize-script`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language })
    });
    if (!response.ok) return { text, language, converted: false };
    return await response.json();
  } catch {
    return { text, language, converted: false };
  }
}

export async function fetchAiStatus() {
  const response = await fetch(`${API_BASE}/ai/status`);
  if (!response.ok) throw new Error('Failed to fetch AI provider status');
  return response.json();
}

export async function fetchHealth() {
  const response = await fetch(`${API_BASE}/health`);
  if (!response.ok) throw new Error('Backend health check failed');
  return response.json();
}

export async function fetchLegalCategories() {
  const response = await fetch(`${API_BASE}/legal/categories`);
  if (!response.ok) throw new Error('Failed to fetch legal categories');
  return response.json();
}

export async function searchLegalKnowledge(query = '', category = '', jurisdiction = 'National') {
  const params = new URLSearchParams();
  if (query) params.append('q', query);
  if (category) params.append('category', category);
  if (jurisdiction) params.append('jurisdiction', jurisdiction);
  const response = await fetch(`${API_BASE}/legal/search?${params.toString()}`);
  if (!response.ok) throw new Error('Legal search failed');
  return response.json();
}

export async function compareRetrieval(query, jurisdiction = 'National', incidentDate = null) {
  const params = new URLSearchParams();
  params.append('q', query);
  if (jurisdiction) params.append('jurisdiction', jurisdiction);
  if (incidentDate) params.append('incident_date', incidentDate);
  const response = await fetch(`${API_BASE}/legal/retrieval/compare?${params.toString()}`);
  if (!response.ok) throw new Error('Retrieval comparison failed');
  return response.json();
}

export async function fetchStatuteRegistry() {
  const response = await fetch(`${API_BASE}/legal/sources/registry`);
  if (!response.ok) throw new Error('Failed to fetch statute sources registry');
  return response.json();
}

export async function updateStatuteSource(payload) {
  const response = await fetch(`${API_BASE}/legal/sources/update`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || 'Failed to update statute source');
  return data;
}

export async function fetchLegalProvision(documentId) {
  const response = await fetch(`${API_BASE}/legal/provisions/${documentId}`);
  if (!response.ok) throw new Error('Failed to fetch legal provision');
  return response.json();
}

export async function fetchEmergencyContacts() {
  const response = await fetch(`${API_BASE}/emergency/contacts`);
  if (!response.ok) throw new Error('Failed to fetch emergency contacts');
  return response.json();
}

export async function uploadDocument(file, redactPii = true) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('redact_pii', redactPii.toString());

  const response = await fetch(`${API_BASE}/documents/upload`, {
    method: 'POST',
    body: formData
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to upload document');
  }
  return response.json();
}

export async function askDocument(docId, question, language = 'auto', purgeAfter = false) {
  const response = await fetch(`${API_BASE}/documents/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      doc_id: docId,
      question,
      language,
      purge_after_answer: purgeAfter
    })
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to query document');
  }
  return response.json();
}

export async function summarizeDocument(docId, language = 'en', purgeAfter = false) {
  const response = await fetch(`${API_BASE}/documents/summarize`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      doc_id: docId,
      language,
      purge_after_summary: purgeAfter
    })
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to summarize document');
  }
  return response.json();
}

export async function deleteDocument(docId) {
  const response = await fetch(`${API_BASE}/documents/${docId}`, {
    method: 'DELETE'
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Failed to remove document: ${response.status}`);
  return data;
}

export async function submitFeedback(feedbackData) {
  const response = await fetch(`${API_BASE}/feedback`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(feedbackData)
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || 'Failed to submit review');
  return data;
}

export async function fetchFeedbackList(limit = 20, offset = 0, category = null) {
  const params = new URLSearchParams();
  if (limit) params.append('limit', limit);
  if (offset) params.append('offset', offset);
  if (category && category !== 'All') params.append('category', category);
  const response = await fetch(`${API_BASE}/feedback?${params.toString()}`);
  if (!response.ok) throw new Error('Failed to load feedback reviews');
  return response.json();
}

export async function fetchFeedbackCategories() {
  const response = await fetch(`${API_BASE}/feedback/categories`);
  if (!response.ok) throw new Error('Failed to load feedback categories');
  return response.json();
}

export async function fetchLawyers({ query = '', specialization = '', city = '', court = '', language = '', legalAid = false } = {}) {
  const params = new URLSearchParams();
  if (query) params.append('q', query);
  if (specialization && specialization !== 'All') params.append('specialization', specialization);
  if (city && city !== 'All') params.append('city', city);
  if (court && court !== 'All') params.append('court', court);
  if (language && language !== 'All') params.append('language', language);
  if (legalAid) params.append('legal_aid', 'true');
  const response = await fetch(`${API_BASE}/lawyers?${params.toString()}`);
  if (!response.ok) throw new Error('Failed to fetch lawyers directory');
  return response.json();
}

export async function fetchLawyerById(lawyerId) {
  const response = await fetch(`${API_BASE}/lawyers/${lawyerId}`);
  if (!response.ok) throw new Error('Failed to load lawyer details');
  return response.json();
}

export async function bookConsultation(bookingData) {
  const response = await fetch(`${API_BASE}/lawyers/consultation`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(bookingData)
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || 'Failed to submit consultation request');
  return data;
}

export async function fetchCacheStats() {
  const response = await fetch(`${API_BASE}/cache/stats`);
  if (!response.ok) throw new Error('Failed to load cache statistics');
  return response.json();
}

export async function clearCacheMemory() {
  const response = await fetch(`${API_BASE}/cache/clear`, {
    method: 'POST'
  });
  if (!response.ok) throw new Error('Failed to clear cache memory');
  return response.json();
}
