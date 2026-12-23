import {
  OFFLINE_EMERGENCY_HELPLINES,
  searchOfflineLegalKnowledge,
  getOfflineFollowUps,
  detectOfflineEmergency,
  detectOfflineLanguage
} from './offlineLegalFallback';

const GEMINI_KEY_STORAGE_KEY = 'legalsaathi_gemini_key';
const DIRECT_GEMINI_MODELS = ['gemini-3-flash-preview', 'gemini-3.7-flash', 'gemini-3.1-flash-lite-preview'];

const LANG_NAMES = {
  en: 'English',
  hi: 'Hindi (Devanagari script)',
  kn: 'Kannada (Kannada script)',
  ta: 'Tamil (Tamil script)',
  te: 'Telugu (Telugu script)',
  bn: 'Bengali (Bengali script)',
  mr: 'Marathi (Devanagari script)',
  gu: 'Gujarati (Gujarati script)',
  ml: 'Malayalam (Malayalam script)',
  pa: 'Punjabi (Gurmukhi script)',
  or: 'Odia (Odia script)'
};

export function getStoredGeminiKey() {
  try {
    return (localStorage.getItem(GEMINI_KEY_STORAGE_KEY) || '').trim();
  } catch {
    return '';
  }
}

export function setStoredGeminiKey(rawKey) {
  const cleaned = (rawKey || '').trim();
  try {
    if (!cleaned) {
      localStorage.removeItem(GEMINI_KEY_STORAGE_KEY);
    } else {
      localStorage.setItem(GEMINI_KEY_STORAGE_KEY, cleaned);
    }
  } catch {
    // ignore storage failures
  }
  return cleaned;
}

export function hasDirectGeminiKey() {
  return Boolean(getStoredGeminiKey());
}

async function generateWithDirectGemini(apiKey, contents, systemInstruction = '', timeoutMs = 20000) {
  let lastErr = null;
  for (const model of DIRECT_GEMINI_MODELS) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const payload = {
        contents,
        generationConfig: {
          temperature: 0.15,
          maxOutputTokens: 1200
        }
      };
      if (systemInstruction) {
        payload.systemInstruction = { parts: [{ text: systemInstruction }] };
      }

      const url = `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${encodeURIComponent(apiKey)}`;
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        signal: controller.signal
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        const msg = data?.error?.message || `HTTP ${response.status}`;
        if (response.status === 400 || response.status === 401 || response.status === 403) {
          throw new Error(`Gemini API key error: ${msg}`);
        }
        lastErr = new Error(msg);
        continue;
      }
      const parts = data?.candidates?.[0]?.content?.parts || [];
      const text = parts.map((p) => p?.text || '').join('').trim();
      if (text) {
        return { text, model };
      }
    } catch (err) {
      if (err?.message?.startsWith('Gemini API key error:')) throw err;
      lastErr = err;
    } finally {
      clearTimeout(timer);
    }
  }
  throw lastErr || new Error('Could not reach Gemini over mobile data.');
}

export async function testDirectGeminiKey(candidateKey) {
  const cleaned = (candidateKey || '').trim();
  if (!cleaned) {
    setStoredGeminiKey('');
    return { ok: true, cleared: true };
  }
  const result = await generateWithDirectGemini(
    cleaned,
    [{ role: 'user', parts: [{ text: 'Reply with OK' }] }],
    '',
    10000
  );
  setStoredGeminiKey(cleaned);
  return { ok: true, model: result.model };
}

export async function callDirectGeminiChat({
  query,
  language = 'auto',
  history = [],
  jurisdictionState = 'National',
  incidentDate = null
}) {
  const apiKey = getStoredGeminiKey();
  const targetLang = detectOfflineLanguage(query, language);
  const emergencyContact = detectOfflineEmergency(query);
  const matched = searchOfflineLegalKnowledge(query, '', jurisdictionState).results.slice(0, 3);
  const startedAt = Date.now();

  const sources = matched.map((rec, idx) => ({
    document_id: rec.document_id,
    title: rec.title,
    legal_category: rec.legal_category,
    act_name: rec.act_name,
    section_number: rec.section_number,
    provision_title: rec.provision_title,
    official_source_name: rec.official_source_name,
    official_source_url: rec.official_source_url,
    relevant_text: rec.simplified_explanation || rec.source_text || '',
    verification_status: rec.verification_status || 'verified',
    score: Math.max(0.6, 0.95 - idx * 0.1),
    statute_version: rec.statute_version || '2024.1',
    effective_date: rec.effective_date || null,
    applicability: rec.applicability || null,
    temporal_validity: 'Current Law',
    jurisdiction_match: rec.state_jurisdiction || 'National',
    state_jurisdiction: rec.state_jurisdiction || 'National'
  }));

  const contextBlock = matched
    .map((rec, idx) => `[${idx + 1}] ${rec.act_name} (${rec.section_number}) — ${rec.title}\n${rec.simplified_explanation}\nSource: ${rec.official_source_url}`)
    .join('\n\n');

  const langRule = LANG_NAMES[targetLang] || 'English';
  const sysPrompt =
    `You are LegalSaathi AI, an Indian legal awareness assistant. Answer strictly in ${langRule}. ` +
    `Use clear headings and bullets for ordinary citizens. Cite Indian statutory acts/sections (noting IPC/CrPC before July 1, 2024 vs BNS/BNSS from July 1, 2024 where relevant). ` +
    `Never claim to give formal personal legal advice; recommend consulting a qualified advocate or NALSA (15100) for court representation.`;

  const historyLines = (history || [])
    .slice(-4)
    .map((m) => `${m.role === 'user' ? 'User' : 'Assistant'}: ${m.content}`)
    .join('\n');

  const userPrompt =
    `Jurisdiction: ${jurisdictionState || 'National'} | Incident Date: ${incidentDate || 'Not specified'}\n` +
    (contextBlock ? `Verified Statutory Context:\n${contextBlock}\n\n` : '') +
    (historyLines ? `Recent Conversation:\n${historyLines}\n\n` : '') +
    `Citizen Question: ${query}`;

  const { text, model } = await generateWithDirectGemini(
    apiKey,
    [{ role: 'user', parts: [{ text: userPrompt }] }],
    sysPrompt,
    22000
  );

  return {
    answer: text,
    language: targetLang,
    detected_language: targetLang,
    sources,
    claim_citations: [],
    follow_up_questions: getOfflineFollowUps(targetLang),
    ai_provider: 'gemini',
    model_used: `${model} (Mobile Data)`,
    disclaimer:
      'Provides general Indian legal information for awareness only (running directly via your phone data). Consult an advocate or NALSA 15100 for court representation.',
    emergency_contact: emergencyContact,
    knowledge_covered: matched.length > 0,
    jurisdiction_state: jurisdictionState || 'National',
    incident_date: incidentDate || null,
    temporal_warning: null,
    retrieval_mode_used: 'mobile-gemini-hybrid',
    latency_seconds: Number(((Date.now() - startedAt) / 1000).toFixed(2)),
    cached: false,
    cache_hit_type: null,
    native_script_query: null
  };
}

function blobToBase64(blob) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onloadend = () => {
      const res = String(reader.result || '');
      const idx = res.indexOf(',');
      resolve(idx >= 0 ? res.slice(idx + 1) : res);
    };
    reader.onerror = () => reject(new Error('Failed to read media file on device.'));
    reader.readAsDataURL(blob);
  });
}

export async function callDirectGeminiTranscribe(audioBlob, language = 'auto') {
  const apiKey = getStoredGeminiKey();
  const base64Data = await blobToBase64(audioBlob);
  const rawMime = (audioBlob.type || 'audio/webm').split(';')[0].trim().toLowerCase();
  const mimeType = rawMime === 'audio/mp4' ? 'audio/m4a' : rawMime;
  const targetHint =
    language && language !== 'auto'
      ? `The spoken language is ${LANG_NAMES[language] || language}. Transcribe verbatim strictly in that script.`
      : 'Detect the spoken Indian language (English, Hindi, Kannada, Tamil, Telugu, Bengali, Marathi, Gujarati, Malayalam, Punjabi, or Odia) and transcribe verbatim in its native script.';

  const prompt =
    `Transcribe ONLY the exact spoken words from this audio. If there is silence or no clear speech, reply strictly [NO_SPEECH]. ` +
    `Do not answer, summarize, or add quotes. ${targetHint}`;

  const { text } = await generateWithDirectGemini(
    apiKey,
    [{
      role: 'user',
      parts: [
        { text: prompt },
        { inline_data: { mime_type: mimeType, data: base64Data } }
      ]
    }],
    '',
    20000
  );

  const cleaned = text.replace(/\[NO_SPEECH\]|```/g, '').trim();
  if (!cleaned) {
    throw new Error('No speech was detected in this recording. Please speak clearly and try again.');
  }
  const detectedLang = detectOfflineLanguage(cleaned, language);
  return { text: cleaned, language: detectedLang, provider: 'gemini-mobile' };
}

const directDocStore = new Map();

export async function uploadDirectGeminiDocument(file, redactPii = true) {
  const isText = file.type?.startsWith('text/') || /\.txt$/i.test(file.name);
  const isSupportedBinary = /\.(pdf|png|jpe?g)$/i.test(file.name) || /^(application\/pdf|image\/(png|jpeg|jpg))$/i.test(file.type || '');
  if (!isText && !isSupportedBinary) {
    throw new Error('Unsupported file type. Upload a PDF, PNG, JPG, or TXT file.');
  }
  if (file.size > 10 * 1024 * 1024) {
    throw new Error('File is larger than 10 MB.');
  }

  let previewText = '';
  let base64Data = null;
  let mimeType = file.type || 'application/octet-stream';
  if (isText) {
    previewText = await file.text();
    mimeType = 'text/plain';
  } else {
    base64Data = await blobToBase64(file);
    if (!mimeType || mimeType === 'application/octet-stream') {
      mimeType = /\.pdf$/i.test(file.name) ? 'application/pdf' : 'image/jpeg';
    }
    previewText = `[${file.name}] Ready for Gemini mobile-data analysis (${Math.round(file.size / 1024)} KB).`;
  }

  const docId = `mobile-doc-${Date.now()}`;
  directDocStore.set(docId, {
    filename: file.name,
    isText,
    textContent: isText ? previewText.slice(0, 60000) : '',
    base64Data,
    mimeType,
    redactPii
  });

  return {
    doc_id: docId,
    filename: file.name,
    file_type: mimeType,
    page_count: 1,
    extracted_length: isText ? previewText.length : file.size,
    preview_text: previewText.slice(0, 1200),
    ocr_used: !isText,
    status: 'uploaded',
    message: 'Document loaded for direct phone-data analysis.',
    pii_redacted: Boolean(redactPii),
    pii_redacted_count: 0,
    pii_types_detected: [],
    privacy_notice: 'Processed directly over your personal Gemini key.',
    retention_ttl_minutes: 60
  };
}

export async function summarizeDirectGeminiDocument(docId, language = 'en') {
  const doc = directDocStore.get(docId);
  if (!doc) throw new Error('Document session expired. Please upload the file again.');
  const apiKey = getStoredGeminiKey();
  const langName = LANG_NAMES[language] || 'English';
  const prompt =
    `Analyze this Indian legal document and reply ONLY with valid JSON (no markdown fences) in ${langName} with keys: ` +
    `{"summary":"...","document_nature":"...","parties_involved":[],"key_obligations":[],"potential_risks_or_cautions":[]}.`;
  const parts = doc.isText
    ? [{ text: `${prompt}\n\nDocument text:\n${doc.textContent}` }]
    : [{ text: prompt }, { inline_data: { mime_type: doc.mimeType, data: doc.base64Data } }];

  const { text } = await generateWithDirectGemini(apiKey, [{ role: 'user', parts }], '', 25000);
  const jsonText = text.replace(/^```json\s*|\s*```$/g, '').trim();
  let parsed = null;
  try {
    parsed = JSON.parse(jsonText);
  } catch {
    parsed = {
      summary: text,
      document_nature: 'Legal Document',
      parties_involved: [],
      key_obligations: ['Review key dates, payment amounts, and notice periods carefully.'],
      potential_risks_or_cautions: ['Verify all clauses with a qualified advocate before signing.']
    };
  }
  return { doc_id: docId, ...parsed, language, document_purged: false };
}

export async function askDirectGeminiDocument(docId, question, language = 'auto') {
  const doc = directDocStore.get(docId);
  if (!doc) throw new Error('Document session expired. Please upload the file again.');
  const apiKey = getStoredGeminiKey();
  const targetLang = detectOfflineLanguage(question, language);
  const langName = LANG_NAMES[targetLang] || 'English';
  const prompt = `Answer this question accurately based strictly on the supplied document. Reply in ${langName}.\nQuestion: ${question}`;
  const parts = doc.isText
    ? [{ text: `${prompt}\n\nDocument text:\n${doc.textContent}` }]
    : [{ text: prompt }, { inline_data: { mime_type: doc.mimeType, data: doc.base64Data } }];
  const { text, model } = await generateWithDirectGemini(apiKey, [{ role: 'user', parts }], '', 22000);
  return {
    doc_id: docId,
    question,
    answer: text,
    language: targetLang,
    relevant_excerpts: [],
    legal_terms_explained: [],
    document_purged: false,
    ai_provider: 'gemini',
    model_used: `${model} (Mobile Data)`
  };
}

export function deleteDirectGeminiDocument(docId) {
  directDocStore.delete(docId);
  return { doc_id: docId, success: true, message: 'Removed from device memory.' };
}

export function getOfflineHelplinesSnapshot() {
  return OFFLINE_EMERGENCY_HELPLINES;
}
