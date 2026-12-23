/**
 * API Service for communicating with LegalSaathi AI backend.
 * Enhanced with state jurisdiction tracking, incident date temporal alignment,
 * PII redaction controls, statute version registry, and retrieval engine comparison.
 */

import {
  buildOfflineChatResponse,
  getOfflineEmergencyContacts,
  getOfflineLawyerById,
  getOfflineLawyers,
  getOfflineLegalCategories,
  getOfflineLegalProvision,
  getOfflineStatuteRegistry,
  searchOfflineLegalKnowledge
} from './offlineLegalFallback';

const API_URL_STORAGE_KEY = 'legalsaathi_api_url';
const UNREACHABLE_HTTP_CODES = new Set([502, 503, 504, 530]);
const BACKEND_OFFLINE_COOLDOWN_MS = 20_000;
let backendOfflineUntil = 0;

function markBackendReachable() {
  backendOfflineUntil = 0;
}

function markBackendOffline() {
  backendOfflineUntil = Date.now() + BACKEND_OFFLINE_COOLDOWN_MS;
}

function isBackendRecentlyOffline() {
  return Date.now() < backendOfflineUntil;
}

function isNetworkFailure(err) {
  return (
    err?.name === 'TypeError' ||
    err?.name === 'AbortError' ||
    /failed to fetch|networkerror|load failed|network request failed/i.test(err?.message || '')
  );
}

async function fetchWithTimeout(url, options = {}, timeoutMs = 2500) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(url, { ...options, signal: controller.signal });
  } finally {
    clearTimeout(timeoutId);
  }
}

async function fetchJsonWithFallback(path, offlineFallbackFn, errorMessage, timeoutMs = 2500) {
  if (isBackendRecentlyOffline()) {
    return offlineFallbackFn();
  }
  try {
    const response = await fetchWithTimeout(`${getApiBaseUrl()}${path}`, {}, timeoutMs);
    if (UNREACHABLE_HTTP_CODES.has(response.status)) {
      markBackendOffline();
      return offlineFallbackFn();
    }
    if (!response.ok) throw new Error(errorMessage);
    markBackendReachable();
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) {
      markBackendOffline();
      return offlineFallbackFn();
    }
    throw err;
  }
}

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
  markBackendReachable();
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
  const timeoutId = setTimeout(() => controller.abort(), 5000);
  try {
    const response = await fetch(`${targetBase}/health`, { signal: controller.signal });
    if (!response.ok) {
      throw new Error(`Server responded with HTTP ${response.status}`);
    }
    const data = await response.json();
    markBackendReachable();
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

  const fallbackPayload = {
    query,
    language,
    jurisdictionState,
    incidentDate,
    retrievalMode
  };

  if (isBackendRecentlyOffline()) {
    try {
      const probe = await fetchWithTimeout(`${getApiBaseUrl()}/health`, {}, 1500);
      if (!probe.ok) {
        return buildOfflineChatResponse(fallbackPayload);
      }
      markBackendReachable();
    } catch {
      return buildOfflineChatResponse(fallbackPayload);
    }
  }

  try {
    const response = await fetch(`${getApiBaseUrl()}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (UNREACHABLE_HTTP_CODES.has(response.status)) {
      markBackendOffline();
      return buildOfflineChatResponse(fallbackPayload);
    }
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `Server error: ${response.status}`);
    }
    markBackendReachable();
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) {
      markBackendOffline();
      return buildOfflineChatResponse(fallbackPayload);
    }
    throw err;
  }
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
  try {
    const response = await fetchWithTimeout(`${getApiBaseUrl()}/ai/status`, {}, 2500);
    if (UNREACHABLE_HTTP_CODES.has(response.status)) {
      markBackendOffline();
      throw new Error('Failed to fetch AI provider status');
    }
    if (!response.ok) throw new Error('Failed to fetch AI provider status');
    markBackendReachable();
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) markBackendOffline();
    throw err;
  }
}

export async function fetchHealth() {
  const response = await fetchWithTimeout(`${getApiBaseUrl()}/health`, {}, 2500);
  if (!response.ok) throw new Error('Backend health check failed');
  markBackendReachable();
  return response.json();
}

export async function fetchLegalCategories() {
  return fetchJsonWithFallback('/legal/categories', getOfflineLegalCategories, 'Failed to fetch legal categories');
}

export async function searchLegalKnowledge(query = '', category = '', jurisdiction = 'National') {
  const params = new URLSearchParams();
  if (query) params.append('q', query);
  if (category) params.append('category', category);
  if (jurisdiction) params.append('jurisdiction', jurisdiction);
  return fetchJsonWithFallback(
    `/legal/search?${params.toString()}`,
    () => searchOfflineLegalKnowledge(query, category, jurisdiction),
    'Legal search failed'
  );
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
  return fetchJsonWithFallback('/legal/sources/registry', getOfflineStatuteRegistry, 'Failed to fetch statute sources registry');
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
  return fetchJsonWithFallback(
    `/legal/provisions/${documentId}`,
    () => getOfflineLegalProvision(documentId),
    'Failed to fetch legal provision'
  );
}

export async function fetchEmergencyContacts() {
  return fetchJsonWithFallback('/emergency/contacts', getOfflineEmergencyContacts, 'Failed to fetch emergency contacts');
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
  return fetchJsonWithFallback(
    `/feedback?${params.toString()}`,
    () => ({ items: [], stats: null }),
    'Failed to load feedback reviews'
  );
}

export async function fetchFeedbackCategories() {
  return fetchJsonWithFallback(
    '/feedback/categories',
    () => ({ categories: [] }),
    'Failed to load feedback categories'
  );
}

export async function fetchLawyers({ query = '', specialization = '', city = '', court = '', language = '', legalAid = false } = {}) {
  const params = new URLSearchParams();
  if (query) params.append('q', query);
  if (specialization && specialization !== 'All') params.append('specialization', specialization);
  if (city && city !== 'All') params.append('city', city);
  if (court && court !== 'All') params.append('court', court);
  if (language && language !== 'All') params.append('language', language);
  if (legalAid) params.append('legal_aid', 'true');
  const filterArgs = { query, specialization, city, court, language, legalAid };
  return fetchJsonWithFallback(
    `/lawyers?${params.toString()}`,
    () => getOfflineLawyers(filterArgs),
    'Failed to fetch lawyers directory'
  );
}

export async function fetchLawyerById(lawyerId) {
  return fetchJsonWithFallback(
    `/lawyers/${lawyerId}`,
    () => getOfflineLawyerById(lawyerId),
    'Failed to load lawyer details'
  );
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
  return fetchJsonWithFallback('/cache/stats', () => null, 'Failed to load cache statistics');
}

export async function clearCacheMemory() {
  const response = await fetch(`${getApiBaseUrl()}/cache/clear`, {
    method: 'POST'
  });
  if (!response.ok) throw new Error('Failed to clear cache memory');
  return response.json();
}
