/**
 * API Service for communicating with LegalSaathi AI backend.
 * Enhanced with state jurisdiction tracking, incident date temporal alignment,
 * PII redaction controls, statute version registry, and retrieval engine comparison.
 */

const API_URL_STORAGE_KEY = 'legalsaathi_api_url';

export function isNativeMobileApp() {
  if (typeof window === 'undefined') return false;
  return Boolean(
    window.Capacitor?.isNativePlatform?.()
    || window.location?.protocol === 'capacitor:'
  );
}

function normalizeServerInput(rawUrl) {
  const trimmed = (rawUrl || '').trim();
  if (!trimmed || trimmed === '/api' || trimmed.toLowerCase() === 'proxy') {
    return '';
  }
  let normalized = trimmed.replace(/\/+$/, '');
  if (!/^https?:\/\//i.test(normalized)) {
    const looksLocal = /^(localhost|127\.0\.0\.1|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/i.test(normalized);
    normalized = `${looksLocal ? 'http' : 'https'}://${normalized}`;
  }
  if (/\/api$/i.test(normalized)) {
    normalized = normalized.slice(0, -4);
  }
  return normalized.replace(/\/+$/, '');
}

export function getStoredBackendUrl() {
  try {
    return localStorage.getItem(API_URL_STORAGE_KEY) || '';
  } catch {
    return '';
  }
}

export function setStoredBackendUrl(rawUrl) {
  const cleaned = normalizeServerInput(rawUrl);
  try {
    if (!cleaned) {
      localStorage.removeItem(API_URL_STORAGE_KEY);
    } else {
      localStorage.setItem(API_URL_STORAGE_KEY, cleaned);
    }
  } catch {
    // ignore storage errors
  }
  return cleaned;
}

export function getApiBaseUrl() {
  const stored = normalizeServerInput(getStoredBackendUrl());
  if (stored) {
    return `${stored}/api`;
  }
  const envUrl = normalizeServerInput(import.meta.env.VITE_API_URL || '');
  if (envUrl) {
    return `${envUrl}/api`;
  }
  if (isNativeMobileApp()) {
    return 'http://10.0.2.2:8000/api';
  }
  return '/api';
}

export async function testBackendUrl(candidateUrl) {
  const cleaned = normalizeServerInput(candidateUrl);
  const targetBase = cleaned
    ? `${cleaned}/api`
    : (isNativeMobileApp() ? 'http://10.0.2.2:8000/api' : '/api');

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 8000);
  try {
    const response = await fetch(`${targetBase}/health`, { signal: controller.signal });
    if (!response.ok) {
      throw new Error(`Server responded with HTTP ${response.status}`);
    }
    const data = await response.json();
    return { ok: true, apiBase: targetBase, cleanedOrigin: cleaned, data };
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new Error(`Connection timed out reaching ${targetBase}/health`);
    }
    throw new Error(`Could not reach ${targetBase}/health (${err.message})`);
  } finally {
    clearTimeout(timeoutId);
  }
}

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

  const response = await fetch(`${getApiBaseUrl()}/chat`, {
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
  const extension = audioBlob.type.includes('mp4')
    ? 'mp4'
    : audioBlob.type.includes('ogg')
      ? 'ogg'
      : 'webm';
  formData.append('file', audioBlob, `voice-question.${extension}`);

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 120_000);
  let response;
  try {
    response = await fetch(`${getApiBaseUrl()}/speech/transcribe?language=${encodeURIComponent(language)}`, {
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
    response = await fetch(`${getApiBaseUrl()}/speech/synthesize`, {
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
    const response = await fetch(`${getApiBaseUrl()}/speech/normalize-script`, {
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
  const response = await fetch(`${getApiBaseUrl()}/ai/status`);
  if (!response.ok) throw new Error('Failed to fetch AI provider status');
  return response.json();
}

export async function fetchHealth() {
  const response = await fetch(`${getApiBaseUrl()}/health`);
  if (!response.ok) throw new Error('Backend health check failed');
  return response.json();
}

export async function fetchLegalCategories() {
  const response = await fetch(`${getApiBaseUrl()}/legal/categories`);
  if (!response.ok) throw new Error('Failed to fetch legal categories');
  return response.json();
}

export async function searchLegalKnowledge(query = '', category = '', jurisdiction = 'National') {
  const params = new URLSearchParams();
  if (query) params.append('q', query);
  if (category) params.append('category', category);
  if (jurisdiction) params.append('jurisdiction', jurisdiction);
  const response = await fetch(`${getApiBaseUrl()}/legal/search?${params.toString()}`);
  if (!response.ok) throw new Error('Legal search failed');
  return response.json();
}

export async function compareRetrieval(query, jurisdiction = 'National', incidentDate = null) {
  const params = new URLSearchParams();
  params.append('q', query);
  if (jurisdiction) params.append('jurisdiction', jurisdiction);
  if (incidentDate) params.append('incident_date', incidentDate);
  const response = await fetch(`${getApiBaseUrl()}/legal/retrieval/compare?${params.toString()}`);
  if (!response.ok) throw new Error('Retrieval comparison failed');
  return response.json();
}

export async function fetchStatuteRegistry() {
  const response = await fetch(`${getApiBaseUrl()}/legal/sources/registry`);
  if (!response.ok) throw new Error('Failed to fetch statute sources registry');
  return response.json();
}

export async function updateStatuteSource(payload) {
  const response = await fetch(`${getApiBaseUrl()}/legal/sources/update`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || 'Failed to update statute source');
  return data;
}

export async function fetchLegalProvision(documentId) {
  const response = await fetch(`${getApiBaseUrl()}/legal/provisions/${documentId}`);
  if (!response.ok) throw new Error('Failed to fetch legal provision');
  return response.json();
}

export async function fetchEmergencyContacts() {
  const response = await fetch(`${getApiBaseUrl()}/emergency/contacts`);
  if (!response.ok) throw new Error('Failed to fetch emergency contacts');
  return response.json();
}

export async function uploadDocument(file, redactPii = true) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('redact_pii', redactPii.toString());

  const response = await fetch(`${getApiBaseUrl()}/documents/upload`, {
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
  const response = await fetch(`${getApiBaseUrl()}/documents/ask`, {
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
  const response = await fetch(`${getApiBaseUrl()}/documents/summarize`, {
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
  const response = await fetch(`${getApiBaseUrl()}/documents/${docId}`, {
    method: 'DELETE'
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Failed to remove document: ${response.status}`);
  return data;
}

export async function submitFeedback(feedbackData) {
  const response = await fetch(`${getApiBaseUrl()}/feedback`, {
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
  const response = await fetch(`${getApiBaseUrl()}/feedback?${params.toString()}`);
  if (!response.ok) throw new Error('Failed to load feedback reviews');
  return response.json();
}

export async function fetchFeedbackCategories() {
  const response = await fetch(`${getApiBaseUrl()}/feedback/categories`);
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
  const response = await fetch(`${getApiBaseUrl()}/lawyers?${params.toString()}`);
  if (!response.ok) throw new Error('Failed to fetch lawyers directory');
  return response.json();
}

export async function fetchLawyerById(lawyerId) {
  const response = await fetch(`${getApiBaseUrl()}/lawyers/${lawyerId}`);
  if (!response.ok) throw new Error('Failed to load lawyer details');
  return response.json();
}

export async function bookConsultation(bookingData) {
  const response = await fetch(`${getApiBaseUrl()}/lawyers/consultation`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(bookingData)
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || 'Failed to submit consultation request');
  return data;
}

export async function fetchCacheStats() {
  const response = await fetch(`${getApiBaseUrl()}/cache/stats`);
  if (!response.ok) throw new Error('Failed to load cache statistics');
  return response.json();
}

export async function clearCacheMemory() {
  const response = await fetch(`${getApiBaseUrl()}/cache/clear`, {
    method: 'POST'
  });
  if (!response.ok) throw new Error('Failed to clear cache memory');
  return response.json();
}
