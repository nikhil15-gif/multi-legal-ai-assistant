/**
 * API Service for communicating with LegalSaathi AI backend.
 * Enhanced with state jurisdiction tracking, incident date temporal alignment,
 * PII redaction controls, statute version registry, and retrieval engine comparison.
 */

import {
  askOfflineDocument,
  buildOfflineChatResponse,
  deleteOfflineDocument,
  getOfflineEmergencyContacts,
  getOfflineLawyerById,
  getOfflineLawyers,
  getOfflineLegalCategories,
  getOfflineLegalProvision,
  getOfflineStatuteRegistry,
  searchOfflineLegalKnowledge,
  summarizeOfflineDocument,
  uploadOfflineDocument
} from './offlineLegalFallback';
import {
  askDirectGeminiDocument,
  callDirectGeminiChat,
  callDirectGeminiTranscribe,
  deleteDirectGeminiDocument,
  getStoredGeminiKey,
  hasDirectGeminiKey,
  setStoredGeminiKey,
  summarizeDirectGeminiDocument,
  testDirectGeminiKey,
  uploadDirectGeminiDocument
} from './directGeminiMobile';
import { isNativeAndroidSpeechAvailable } from './nativeSpeech';

export {
  getStoredGeminiKey,
  setStoredGeminiKey,
  hasDirectGeminiKey,
  testDirectGeminiKey
};

const API_URL_STORAGE_KEY = 'legalsaathi_api_url';
const AUTO_DISCOVERY_ORIGINS = ['http://10.71.142.225:8000', 'http://10.0.2.2:8000'];
const UNREACHABLE_HTTP_CODES = new Set([502, 503, 504, 530]);
let offlineCooldownUntil = 0;
let discoveredBackendOrigin = '';
let autoDiscoveryPromise = null;
let autoDiscoverySuppressed = false;

function isOfflineCooldownActive() {
  return Date.now() < offlineCooldownUntil;
}

function markServerUnreachable() {
  offlineCooldownUntil = Date.now() + 15000;
}

function markServerReachable() {
  offlineCooldownUntil = 0;
}

function isNetworkFailure(err) {
  return (
    err?.name === 'TypeError' ||
    err?.name === 'AbortError' ||
    /failed to fetch|networkerror|load failed|network request failed/i.test(err?.message || '')
  );
}

function isUnexpectedResponse(response) {
  if (UNREACHABLE_HTTP_CODES.has(response.status)) return true;
  const contentType = (response.headers?.get('content-type') || '').toLowerCase();
  return response.ok && contentType && !contentType.includes('json');
}

async function fetchWithTimeout(url, options = {}, timeoutMs = 8000) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(url, { ...options, signal: controller.signal });
  } finally {
    clearTimeout(timeoutId);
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
  markServerReachable();
  const cleaned = normalizeServerInput(rawUrl);
  discoveredBackendOrigin = '';
  autoDiscoverySuppressed = !cleaned;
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
  if (discoveredBackendOrigin) {
    return `${discoveredBackendOrigin}/api`;
  }
  if (isNativeMobileApp()) {
    return '';
  }
  return '/api';
}

export async function probeAutoBackendUrl(timeoutMs = 1200) {
  if (!isNativeMobileApp() || autoDiscoverySuppressed) return '';
  if (normalizeServerInput(getStoredBackendUrl()) || normalizeServerInput(import.meta.env.VITE_API_URL || '')) {
    return '';
  }
  if (discoveredBackendOrigin) {
    return discoveredBackendOrigin;
  }
  if (autoDiscoveryPromise) {
    return autoDiscoveryPromise;
  }

  autoDiscoveryPromise = new Promise((resolve) => {
    let settled = false;
    let remaining = AUTO_DISCOVERY_ORIGINS.length;

    const finishIfDone = () => {
      if (!settled && remaining <= 0) {
        settled = true;
        resolve('');
      }
    };

    AUTO_DISCOVERY_ORIGINS.forEach((origin) => {
      fetchWithTimeout(`${origin}/api/health`, {}, timeoutMs)
        .then(async (response) => {
          if (!response.ok || isUnexpectedResponse(response)) return null;
          const data = await response.json().catch(() => null);
          if (data && (data.status === 'healthy' || data.service)) {
            return origin;
          }
          return null;
        })
        .then((matchedOrigin) => {
          if (!settled && matchedOrigin) {
            settled = true;
            discoveredBackendOrigin = matchedOrigin;
            markServerReachable();
            resolve(matchedOrigin);
          }
        })
        .catch(() => null)
        .finally(() => {
          remaining -= 1;
          finishIfDone();
        });
    });
  }).finally(() => {
    autoDiscoveryPromise = null;
  });

  return autoDiscoveryPromise;
}

export function shouldUseRemoteVoiceEndpoint() {
  if (hasDirectGeminiKey()) return true;
  const base = getApiBaseUrl();
  return Boolean(base) && !isOfflineCooldownActive();
}

export async function testBackendUrl(candidateUrl) {
  markServerReachable();
  const cleaned = normalizeServerInput(candidateUrl);
  const targetBase = cleaned
    ? `${cleaned}/api`
    : (isNativeMobileApp() ? '' : '/api');

  if (!targetBase) {
    return {
      ok: true,
      apiBase: 'Standalone (On-Device)',
      cleanedOrigin: '',
      data: { knowledge_base_records: getOfflineLegalCategories().length ? 19 : 0 }
    };
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 5000);
  try {
    const response = await fetch(`${targetBase}/health`, { signal: controller.signal });
    if (!response.ok) {
      throw new Error(`Server responded with HTTP ${response.status}`);
    }
    const contentType = (response.headers?.get('content-type') || '').toLowerCase();
    if (contentType && !contentType.includes('json')) {
      throw new Error(`Expected JSON from ${targetBase}/health, received non-JSON page`);
    }
    const data = await response.json();
    markServerReachable();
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

  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) {
    if (hasDirectGeminiKey()) {
      return callDirectGeminiChat({
        query,
        language,
        history,
        jurisdictionState,
        incidentDate
      });
    }
    return buildOfflineChatResponse({
      query,
      language,
      jurisdictionState,
      incidentDate,
      retrievalMode
    });
  }

  try {
    const response = await fetchWithTimeout(`${apiBase}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    }, 25000);
    if (isUnexpectedResponse(response)) {
      markServerUnreachable();
      if (hasDirectGeminiKey()) {
        return callDirectGeminiChat({ query, language, history, jurisdictionState, incidentDate });
      }
      return buildOfflineChatResponse({
        query,
        language,
        jurisdictionState,
        incidentDate,
        retrievalMode
      });
    }
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `Server error: ${response.status}`);
    }
    markServerReachable();
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) {
      markServerUnreachable();
      if (hasDirectGeminiKey()) {
        return callDirectGeminiChat({ query, language, history, jurisdictionState, incidentDate });
      }
      return buildOfflineChatResponse({
        query,
        language,
        jurisdictionState,
        incidentDate,
        retrievalMode
      });
    }
    throw err;
  }
}

export async function transcribeAudioRecording(audioBlob, language = 'auto') {
  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) {
    if (hasDirectGeminiKey()) {
      return callDirectGeminiTranscribe(audioBlob, language);
    }
    throw new Error('No backend server connected. Using on-device speech mode or configure Gemini Key in Settings.');
  }

  const formData = new FormData();
  const extension = audioBlob.type.includes('mp4')
    ? 'mp4'
    : audioBlob.type.includes('ogg')
      ? 'ogg'
      : 'webm';
  formData.append('file', audioBlob, `voice-question.${extension}`);

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 20_000);
  let response;
  try {
    response = await fetch(`${apiBase}/speech/transcribe?language=${encodeURIComponent(language)}`, {
      method: 'POST',
      body: formData,
      signal: controller.signal
    });
  } catch (error) {
    markServerUnreachable();
    if (hasDirectGeminiKey()) {
      return callDirectGeminiTranscribe(audioBlob, language);
    }
    if (error.name === 'AbortError') {
      throw new Error('Voice server timed out. Check your backend connection in Settings or try a shorter clip.');
    }
    throw error;
  } finally {
    clearTimeout(timeoutId);
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || 'Voice transcription failed. Please try again or type your question.');
  }
  markServerReachable();
  return data;
}

export async function synthesizeSpeech(text, language = 'en') {
  const apiBase = getApiBaseUrl();
  if (!apiBase) {
    throw new Error('No remote voice server configured.');
  }
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 25_000);
  let response;
  try {
    response = await fetch(`${apiBase}/speech/synthesize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language }),
      signal: controller.signal
    });
  } catch (error) {
    markServerUnreachable();
    if (error.name === 'AbortError') {
      throw new Error('Preparing the voice took too long. Tap Listen to try again.');
    }
    throw new Error('Could not connect to the voice service. Check Settings or try again.');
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
  markServerReachable();
  return audioBlob;
}

export async function normalizeScript(text, language = 'auto') {
  const apiBase = getApiBaseUrl();
  if (!text || !text.trim() || !apiBase || isOfflineCooldownActive()) return { text, language, converted: false };
  try {
    const response = await fetchWithTimeout(`${apiBase}/speech/normalize-script`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language })
    }, 3500);
    if (!response.ok) return { text, language, converted: false };
    return await response.json();
  } catch {
    return { text, language, converted: false };
  }
}

export async function fetchAiStatus() {
  const apiBase = getApiBaseUrl();
  const buildLocalStatus = () => {
    const androidVoiceReady = isNativeAndroidSpeechAvailable()
      || (typeof window !== 'undefined' && Boolean(window.SpeechRecognition || window.webkitSpeechRecognition));
    if (hasDirectGeminiKey()) {
      return {
        provider: 'gemini',
        ollama_reachable: false,
        target_model_installed: false,
        gemini_configured: true,
        gemini_reachable: true,
        gemini_model: 'gemini-3-flash-preview',
        active_model: 'gemini-3-flash-preview (Mobile Data)',
        is_ready: true,
        speech_ready: true,
        speech_message: 'Direct Mobile-Data Gemini Voice & Android Native Speech ready.',
        message: 'Direct Mobile-Data Gemini Flash active (runs via your phone data).'
      };
    }
    return {
      provider: 'on-device',
      ollama_reachable: false,
      target_model_installed: false,
      gemini_configured: false,
      gemini_reachable: false,
      active_model: 'On-Device Legal Engine',
      is_ready: true,
      speech_ready: androidVoiceReady,
      speech_message: androidVoiceReady
        ? 'Android Native Speech & On-Device TTS ready (works on mobile data).'
        : 'Add a Gemini API key above to enable cloud voice transcription on this device.',
      message: 'Standalone On-Device Mode active (19 Laws · 20 Advocates · Android Voice).'
    };
  };

  if (!apiBase || isOfflineCooldownActive()) {
    return buildLocalStatus();
  }
  try {
    const response = await fetchWithTimeout(`${apiBase}/ai/status`, {}, 3500);
    if (!response.ok || isUnexpectedResponse(response)) {
      if (isUnexpectedResponse(response)) markServerUnreachable();
      if (hasDirectGeminiKey() || isNativeMobileApp()) return buildLocalStatus();
      throw new Error('Failed to fetch AI provider status');
    }
    markServerReachable();
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) markServerUnreachable();
    if (hasDirectGeminiKey() || isNativeMobileApp()) return buildLocalStatus();
    throw err;
  }
}

export async function fetchHealth() {
  const apiBase = getApiBaseUrl();
  if (!apiBase) return { status: 'healthy', mode: 'on-device' };
  const response = await fetchWithTimeout(`${apiBase}/health`, {}, 3500);
  if (!response.ok) throw new Error('Backend health check failed');
  markServerReachable();
  return response.json();
}

export async function fetchLegalCategories() {
  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) return getOfflineLegalCategories();
  try {
    const response = await fetchWithTimeout(`${apiBase}/legal/categories`, {}, 3500);
    if (isUnexpectedResponse(response)) {
      markServerUnreachable();
      return getOfflineLegalCategories();
    }
    if (!response.ok) throw new Error('Failed to fetch legal categories');
    markServerReachable();
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) {
      markServerUnreachable();
      return getOfflineLegalCategories();
    }
    throw err;
  }
}

export async function searchLegalKnowledge(query = '', category = '', jurisdiction = 'National') {
  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) return searchOfflineLegalKnowledge(query, category, jurisdiction);
  const params = new URLSearchParams();
  if (query) params.append('q', query);
  if (category) params.append('category', category);
  if (jurisdiction) params.append('jurisdiction', jurisdiction);
  try {
    const response = await fetchWithTimeout(`${apiBase}/legal/search?${params.toString()}`, {}, 3500);
    if (isUnexpectedResponse(response)) {
      markServerUnreachable();
      return searchOfflineLegalKnowledge(query, category, jurisdiction);
    }
    if (!response.ok) throw new Error('Legal search failed');
    markServerReachable();
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) {
      markServerUnreachable();
      return searchOfflineLegalKnowledge(query, category, jurisdiction);
    }
    throw err;
  }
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
  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) return getOfflineStatuteRegistry();
  try {
    const response = await fetchWithTimeout(`${apiBase}/legal/sources/registry`, {}, 3500);
    if (isUnexpectedResponse(response)) {
      markServerUnreachable();
      return getOfflineStatuteRegistry();
    }
    if (!response.ok) throw new Error('Failed to fetch statute sources registry');
    markServerReachable();
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) {
      markServerUnreachable();
      return getOfflineStatuteRegistry();
    }
    throw err;
  }
}

export async function updateStatuteSource(payload) {
  const apiBase = getApiBaseUrl();
  if (!apiBase) throw new Error('Updating the statute registry requires a connected backend server in Settings.');
  const response = await fetch(`${apiBase}/legal/sources/update`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || 'Failed to update statute source');
  return data;
}

export async function fetchLegalProvision(documentId) {
  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) return getOfflineLegalProvision(documentId);
  try {
    const response = await fetchWithTimeout(`${apiBase}/legal/provisions/${documentId}`);
    if (UNREACHABLE_HTTP_CODES.has(response.status)) return getOfflineLegalProvision(documentId);
    if (!response.ok) throw new Error('Failed to fetch legal provision');
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) return getOfflineLegalProvision(documentId);
    throw err;
  }
}

export async function fetchEmergencyContacts() {
  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) return getOfflineEmergencyContacts();
  try {
    const response = await fetchWithTimeout(`${apiBase}/emergency/contacts`);
    if (UNREACHABLE_HTTP_CODES.has(response.status)) return getOfflineEmergencyContacts();
    if (!response.ok) throw new Error('Failed to fetch emergency contacts');
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) return getOfflineEmergencyContacts();
    throw err;
  }
}

export async function uploadDocument(file, redactPii = true) {
  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) {
    return hasDirectGeminiKey()
      ? uploadDirectGeminiDocument(file, redactPii)
      : uploadOfflineDocument(file, redactPii);
  }
  const formData = new FormData();
  formData.append('file', file);
  formData.append('redact_pii', redactPii.toString());

  try {
    const response = await fetch(`${apiBase}/documents/upload`, {
      method: 'POST',
      body: formData
    });
    if (isUnexpectedResponse(response)) {
      markServerUnreachable();
      return hasDirectGeminiKey()
        ? uploadDirectGeminiDocument(file, redactPii)
        : uploadOfflineDocument(file, redactPii);
    }
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || 'Failed to upload document');
    }
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) {
      markServerUnreachable();
      return hasDirectGeminiKey()
        ? uploadDirectGeminiDocument(file, redactPii)
        : uploadOfflineDocument(file, redactPii);
    }
    throw err;
  }
}

export async function askDocument(docId, question, language = 'auto', purgeAfter = false) {
  if (docId?.startsWith('mobile-doc-')) return askDirectGeminiDocument(docId, question, language);
  if (docId?.startsWith('local-txt-')) return askOfflineDocument(docId, question, language);
  const apiBase = getApiBaseUrl();
  if (!apiBase) throw new Error('Document session requires a connected backend server.');
  const response = await fetch(`${apiBase}/documents/ask`, {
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
  if (docId?.startsWith('mobile-doc-')) return summarizeDirectGeminiDocument(docId, language);
  if (docId?.startsWith('local-txt-')) return summarizeOfflineDocument(docId, language);
  const apiBase = getApiBaseUrl();
  if (!apiBase) throw new Error('Document session requires a connected backend server.');
  const response = await fetch(`${apiBase}/documents/summarize`, {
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
  if (docId?.startsWith('mobile-doc-')) return deleteDirectGeminiDocument(docId);
  if (docId?.startsWith('local-txt-')) return deleteOfflineDocument(docId);
  const apiBase = getApiBaseUrl();
  if (!apiBase) return { doc_id: docId, success: true, message: 'Removed locally.' };
  const response = await fetch(`${apiBase}/documents/${docId}`, {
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
  const filterArgs = { query, specialization, city, court, language, legalAid };
  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) return getOfflineLawyers(filterArgs);
  const params = new URLSearchParams();
  if (query) params.append('q', query);
  if (specialization && specialization !== 'All') params.append('specialization', specialization);
  if (city && city !== 'All') params.append('city', city);
  if (court && court !== 'All') params.append('court', court);
  if (language && language !== 'All') params.append('language', language);
  if (legalAid) params.append('legal_aid', 'true');
  try {
    const response = await fetchWithTimeout(`${apiBase}/lawyers?${params.toString()}`, {}, 3500);
    if (isUnexpectedResponse(response)) {
      markServerUnreachable();
      return getOfflineLawyers(filterArgs);
    }
    if (!response.ok) throw new Error('Failed to fetch lawyers directory');
    markServerReachable();
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) {
      markServerUnreachable();
      return getOfflineLawyers(filterArgs);
    }
    throw err;
  }
}

export async function fetchLawyerById(lawyerId) {
  const apiBase = getApiBaseUrl();
  if (!apiBase || isOfflineCooldownActive()) return getOfflineLawyerById(lawyerId);
  try {
    const response = await fetchWithTimeout(`${apiBase}/lawyers/${lawyerId}`);
    if (UNREACHABLE_HTTP_CODES.has(response.status)) return getOfflineLawyerById(lawyerId);
    if (!response.ok) throw new Error('Failed to load lawyer details');
    return response.json();
  } catch (err) {
    if (isNetworkFailure(err)) return getOfflineLawyerById(lawyerId);
    throw err;
  }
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
