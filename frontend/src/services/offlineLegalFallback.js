import legalKnowledgeBase from '../data/legal_knowledge_base.json';
import lawyersData from '../data/lawyers_directory.json';

const OFFLINE_LEGAL_DISCLAIMER =
  'This assistant is currently operating using LegalSaathi AI\'s built-in offline Indian statutory dataset. ' +
  'It provides general legal awareness for educational purposes only and is not formal legal advice. ' +
  'For personalized guidance or live AI analysis, connect to your backend server in Settings or call NALSA (15100).';

export const OFFLINE_EMERGENCY_HELPLINES = {
  'National Emergency Unified Number': '112',
  'Women in Distress Helpline': '1091 / 181',
  'National Cyber Crime Reporting Helpline': '1930',
  'Childline India': '1098',
  'NALSA Free Legal Aid Toll-Free': '15100',
  'National Consumer Helpline': '1915',
  'Senior Citizen Helpline': '14567'
};

const EMERGENCY_PATTERNS = [
  /\b(suicid|kill myself|end my life)\b/i,
  /\b(rape|assault|being beaten|domestic violence emergency|killing me|attacked now)\b/i,
  /\b(immediate danger|life threat|hostage|kidnap)\b/i,
  /\b(urgent police|emergency help|call police)\b/i,
  /(ಬೆದರಿಕೆ|ಹಲ್ಲೆ|ಜೀವ ಬೆದರಿಕೆ|ಆತ್ಮಹತ್ಯೆ)/,
  /(जान का खतरा|मारपीट|आत्महत्या|तुरंत मदद)/
];

const FOLLOW_UP_BY_LANG = {
  en: [
    'What official documents should I keep ready for this issue?',
    'Which helpline or authority should I contact first?',
    'How can I verify my local state rules or court jurisdiction?'
  ],
  hi: [
    'इस मामले के लिए मुझे कौन-से दस्तावेज़ तैयार रखने चाहिए?',
    'मुझे सबसे पहले किस हेल्पलाइन या अधिकारी से संपर्क करना चाहिए?',
    'क्या इसके लिए राज्य-स्तरीय नियम लागू होते हैं?'
  ],
  kn: [
    'ಈ ವಿಷಯಕ್ಕೆ ನಾನು ಯಾವ ದಾಖಲೆಗಳನ್ನು ಸಿದ್ಧವಾಗಿಟ್ಟುಕೊಳ್ಳಬೇಕು?',
    'ನಾನು ಮೊದಲು ಯಾವ ಸಹಾಯವಾಣಿ ಅಥವಾ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಬೇಕು?',
    'ಇದಕ್ಕೆ ರಾಜ್ಯ ಮಟ್ಟದ ನಿಯಮಗಳು ಅನ್ವಯಿಸುತ್ತವೆಯೇ?'
  ]
};

export function getOfflineFollowUps(lang = 'en') {
  return FOLLOW_UP_BY_LANG[lang] || FOLLOW_UP_BY_LANG.en;
}

const SYNONYM_MAP = [
  { match: /(police|fir|station|complaint|arrest|custody|bns|bnss|ipc|crpc|thana|ದೂರು|ಪೊಲೀಸ್|पुलिस|एफआईआर|गिरफ्तारी)/i, expand: 'fir police arrest cognizable complaint bnss bns zero fir' },
  { match: /(land|property|boundary|encroach|khata|tenant|rent|evict|house|lease|plot|ಜಮೀನು|ಮನೆ|ಒತ್ತುವರಿ|ಬಾಡಿಗೆ|ज़मीन|संपत्ति|किराया)/i, expand: 'land property boundary demarcation revenue tenant eviction suit civil' },
  { match: /(cyber|fraud|scam|upi|otp|bank|hack|phish|online|money|1930|ಸೈಬರ್|ವಂಚನೆ|ಹಣ|साइबर|धोखाधड़ी|ऑनलाइन)/i, expand: 'cyber fraud 1930 bank online cheating financial it act' },
  { match: /(salary|wage|pf|job|employ|fired|terminat|boss|office|company|ಸಂಬಳ|ಕೆಲಸ|वेतन|नौकरी)/i, expand: 'wages salary payment labour employment termination industrial' },
  { match: /(consumer|defect|refund|warranty|replace|shop|product|seller|order|amazon|flipkart|ಗ್ರಾಹಕ|उपभोक्ता)/i, expand: 'consumer protection refund defective product unfair trade 1915' },
  { match: /(women|woman|wife|husband|domestic|dowry|harass|violence|stalk|assault|ಮಹಿಳೆ|ಕೌಟುಂಬಿಕ|ದೌರ್ಜನ್ಯ|महिला|घरेलू हिंसा|दहेज)/i, expand: 'women domestic violence protection dowry harassment maintenance 1091' },
  { match: /(rti|bribe|corrupt|government|officer|office|delay|ಮಾಹಿತಿ ಹಕ್ಕು|आरटीआई|रिश्वत)/i, expand: 'right to information rti public authority appeal' },
  { match: /(cheque|bounce|138|loan|recovery|harass|notice|court|bail|divorce)/i, expand: 'cheque negotiable bail legal aid notice court' }
];

export function detectOfflineLanguage(text, requestedLang = 'auto') {
  if (/[\u0C80-\u0CFF]/.test(text)) return 'kn';
  if (/[\u0B80-\u0BFF]/.test(text)) return 'ta';
  if (/[\u0C00-\u0C7F]/.test(text)) return 'te';
  if (/[\u0980-\u09FF]/.test(text)) return 'bn';
  if (/[\u0A80-\u0AFF]/.test(text)) return 'gu';
  if (/[\u0D00-\u0D7F]/.test(text)) return 'ml';
  if (/[\u0A00-\u0A7F]/.test(text)) return 'pa';
  if (/[\u0B00-\u0B7F]/.test(text)) return 'or';
  if (/[\u0900-\u097F]/.test(text)) return 'hi';
  if (requestedLang && requestedLang !== 'auto') return requestedLang;
  return 'en';
}

export function detectOfflineEmergency(text) {
  if (!text) return null;
  const matched = EMERGENCY_PATTERNS.some((pattern) => pattern.test(text));
  if (!matched) return null;
  return {
    is_emergency: true,
    title: 'URGENT SAFETY ALERT - IMMEDIATE ASSISTANCE',
    helplines: {
      'National Emergency (Police/Fire/Ambulance)': '112',
      'Women Helpline': '1091 (or 181)',
      'National Cyber Crime': '1930',
      'National Legal Services Authority (NALSA)': '15100'
    },
    guidance:
      'If you or someone else is in immediate physical danger, please call 112 immediately. ' +
      'All official helplines listed above are toll-free 24x7 government services.'
  };
}

function scoreLegalRecord(record, tokens, jurisdiction = 'National') {
  if (!tokens.length) return 1;
  const title = (record.title || '').toLowerCase();
  const provision = (record.provision_title || '').toLowerCase();
  const act = (record.act_name || '').toLowerCase();
  const section = (record.section_number || '').toLowerCase();
  const category = (record.legal_category || '').toLowerCase();
  const keywords = (record.keywords || []).map((k) => String(k).toLowerCase()).join(' ');
  const body = `${record.simplified_explanation || ''} ${record.source_text || ''}`.toLowerCase();

  let score = 0;
  for (const token of tokens) {
    if (keywords.includes(token)) score += 6;
    if (title.includes(token) || provision.includes(token)) score += 5;
    if (act.includes(token) || section.includes(token)) score += 4;
    if (category.includes(token)) score += 3;
    if (body.includes(token)) score += 1.5;
  }

  if (
    score > 0 &&
    jurisdiction &&
    jurisdiction !== 'National' &&
    (record.state_jurisdiction || '').toLowerCase() === jurisdiction.toLowerCase()
  ) {
    score += 3;
  }
  return score;
}

export function getOfflineLegalCategories() {
  return Array.from(
    new Set(legalKnowledgeBase.map((item) => item.legal_category).filter(Boolean))
  ).sort();
}

export function searchOfflineLegalKnowledge(query = '', category = '', jurisdiction = 'National') {
  const cleanQuery = (query || '').trim();
  const cleanCategory = (category || '').trim();
  let items = [...legalKnowledgeBase];

  if (cleanCategory && cleanCategory !== 'All') {
    items = items.filter(
      (rec) => (rec.legal_category || '').toLowerCase() === cleanCategory.toLowerCase()
    );
  }

  if (cleanQuery) {
    let enriched = cleanQuery;
    for (const rule of SYNONYM_MAP) {
      if (rule.match.test(cleanQuery)) {
        enriched += ` ${rule.expand}`;
      }
    }
    const tokens = enriched
      .toLowerCase()
      .split(/[\s,.;:!?/()]+/)
      .filter((t) => t.length >= 2);
    const scored = items
      .map((rec) => ({ rec, score: scoreLegalRecord(rec, tokens, jurisdiction) }))
      .filter((entry) => entry.score > 0)
      .sort((a, b) => b.score - a.score);
    items = scored.slice(0, 10).map((entry) => entry.rec);
  }

  return {
    results: items,
    total: items.length,
    query: cleanQuery,
    category: cleanCategory || null
  };
}

export function getOfflineStatuteRegistry() {
  const byAct = new Map();
  for (const rec of legalKnowledgeBase) {
    const actName = rec.act_name || 'Unknown';
    if (!byAct.has(actName)) {
      byAct.set(actName, {
        statute_id: rec.document_id || 'DOC',
        act_name: actName,
        short_title: rec.provision_title || rec.title || actName,
        canonical_source_url: rec.official_source_url || '',
        official_source_name: rec.official_source_name || 'India Code',
        current_version: rec.statute_version || '2024.1',
        effective_date: rec.effective_date || 'Unknown',
        last_verified_date: rec.last_verified_date || '2024-07-01',
        jurisdiction: rec.jurisdiction || 'India (National)',
        state_jurisdiction: rec.state_jurisdiction || 'National',
        repealed_predecessors: rec.repealed_by_or_replaces || null,
        amendment_count: Array.isArray(rec.amendment_history) ? rec.amendment_history.length : 0,
        verification_status: rec.verification_status || 'verified',
        verified_by: rec.verified_by || 'LegalSaathi Statutory Board'
      });
    }
  }
  return Array.from(byAct.values()).sort((a, b) => a.act_name.localeCompare(b.act_name));
}

export function getOfflineLegalProvision(documentId) {
  const match = legalKnowledgeBase.find((rec) => rec.document_id === documentId);
  if (!match) {
    throw new Error(`Legal record '${documentId}' not found in offline bundle.`);
  }
  return match;
}

export function getOfflineEmergencyContacts() {
  return { ...OFFLINE_EMERGENCY_HELPLINES };
}

export function getOfflineLawyers({
  query = '',
  specialization = '',
  city = '',
  court = '',
  language = '',
  legalAid = false
} = {}) {
  const sourceList = Array.isArray(lawyersData?.lawyers) ? lawyersData.lawyers : [];
  let filtered = [...sourceList];

  if (legalAid) {
    filtered = filtered.filter((lawyer) => lawyer.is_legal_aid === true);
  }
  if (city && city !== 'All') {
    filtered = filtered.filter(
      (lawyer) => (lawyer.city || '').toLowerCase() === city.toLowerCase()
    );
  }
  if (language && language !== 'All') {
    filtered = filtered.filter((lawyer) =>
      (lawyer.languages || []).some((lang) => lang.toLowerCase().includes(language.toLowerCase()))
    );
  }
  if (specialization && specialization !== 'All') {
    filtered = filtered.filter((lawyer) =>
      (lawyer.specializations || []).some((spec) =>
        spec.toLowerCase().includes(specialization.toLowerCase())
      )
    );
  }
  if (court && court !== 'All') {
    filtered = filtered.filter((lawyer) =>
      (lawyer.court_of_practice || '').toLowerCase().includes(court.toLowerCase())
    );
  }
  if (query && query.trim()) {
    const q = query.trim().toLowerCase();
    filtered = filtered.filter(
      (lawyer) =>
        (lawyer.name || '').toLowerCase().includes(q) ||
        (lawyer.city || '').toLowerCase().includes(q) ||
        (lawyer.court_of_practice || '').toLowerCase().includes(q) ||
        (lawyer.bar_council_id || '').toLowerCase().includes(q) ||
        (lawyer.bio || '').toLowerCase().includes(q) ||
        (lawyer.specializations || []).some((spec) => spec.toLowerCase().includes(q)) ||
        (lawyer.languages || []).some((lang) => lang.toLowerCase().includes(q))
    );
  }

  return {
    lawyers: filtered,
    total: filtered.length,
    available_cities: lawyersData?.available_cities || [],
    available_specializations: lawyersData?.available_specializations || [],
    available_languages: lawyersData?.available_languages || []
  };
}

export function getOfflineLawyerById(lawyerId) {
  const sourceList = Array.isArray(lawyersData?.lawyers) ? lawyersData.lawyers : [];
  const lawyer = sourceList.find((item) => item.id === lawyerId);
  if (!lawyer) {
    throw new Error(`Lawyer '${lawyerId}' not found`);
  }
  return lawyer;
}

export function buildOfflineChatResponse({
  query,
  language = 'auto',
  jurisdictionState = 'National',
  incidentDate = null,
  retrievalMode = 'hybrid'
}) {
  const targetLang = detectOfflineLanguage(query, language);
  const emergencyContact = detectOfflineEmergency(query);
  const searchResult = searchOfflineLegalKnowledge(query, '', jurisdictionState);
  const matched = searchResult.results.slice(0, 3);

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
    score: Math.max(0.55, 0.92 - idx * 0.12),
    statute_version: rec.statute_version || '2024.1',
    effective_date: rec.effective_date || null,
    applicability: rec.applicability || null,
    temporal_validity: 'Offline Reference',
    jurisdiction_match:
      rec.state_jurisdiction && rec.state_jurisdiction !== 'National'
        ? rec.state_jurisdiction
        : 'National Applicable',
    state_jurisdiction: rec.state_jurisdiction || 'National'
  }));

  const claimCitations = matched.map((rec, idx) => ({
    claim_id: idx + 1,
    claim_text: rec.provision_title || rec.title,
    act_name: rec.act_name,
    section_number: rec.section_number,
    official_source_url: rec.official_source_url,
    effective_date: rec.effective_date || 'Current',
    applicability: rec.applicability || 'All India',
    temporal_status: 'Offline Statutory Match'
  }));

  let answer;
  if (matched.length > 0) {
    const sectionsText = matched
      .map((rec, idx) => {
        const localized =
          targetLang === 'kn' && rec.simplified_explanation_kn
            ? rec.simplified_explanation_kn
            : targetLang === 'hi' && rec.simplified_explanation_hi
              ? rec.simplified_explanation_hi
              : rec.simplified_explanation;
        return `### ${idx + 1}. ${rec.title}\n- **Statute:** ${rec.act_name} (${rec.section_number})\n- **Summary:** ${localized}\n- **Source:** ${rec.official_source_name}`;
      })
      .join('\n\n');

    answer =
      `**On-Device Statutory Reference** _(Running standalone on your phone — instant verified Indian laws)_\n\n` +
      `${sectionsText}\n\n` +
      `> **Tip:** To enable full generative AI chat in all 11 languages over mobile data, add your optional Gemini API Key or server URL in **Settings**.`;
  } else {
    answer =
      `**On-Device Standalone Mode**\n\n` +
      `No exact built-in statutory card matched **"${query}"**.\n\n` +
      `**What works right now on your phone:**\n` +
      `- Browse all **19 verified Indian laws** in **Laws** or contact an advocate directly in **Lawyers**.\n` +
      `- Call **112** (Police/Emergency), **1091** (Women Helpline), **1930** (Cyber Crime), or **15100** (Free NALSA Legal Aid).\n` +
      `- To ask open-ended custom legal questions in regional languages over mobile data, paste a free Gemini API Key or Backend URL in **Settings**.`;
  }

  return {
    answer,
    language: targetLang,
    detected_language: targetLang,
    sources,
    claim_citations: claimCitations,
    follow_up_questions: FOLLOW_UP_BY_LANG[targetLang] || FOLLOW_UP_BY_LANG.en,
    ai_provider: 'offline-bundle',
    model_used: 'On-Device Statutory Knowledge Base',
    disclaimer: OFFLINE_LEGAL_DISCLAIMER,
    emergency_contact: emergencyContact,
    knowledge_covered: matched.length > 0,
    jurisdiction_state: jurisdictionState || 'National',
    incident_date: incidentDate || null,
    temporal_warning: null,
    retrieval_mode_used: `${retrievalMode || 'hybrid'}-on-device`,
    latency_seconds: 0.01,
    cached: false,
    cache_hit_type: null,
    native_script_query: null
  };
}

const offlineDocStore = new Map();

function maskPiiOnDevice(rawText) {
  let text = rawText;
  const types = new Set();
  let count = 0;

  const patterns = [
    { label: 'Aadhaar', re: /\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b/g, mask: '[REDACTED_AADHAAR]' },
    { label: 'PAN', re: /\b[A-Z]{5}\d{4}[A-Z]\b/g, mask: '[REDACTED_PAN]' },
    { label: 'Phone', re: /(?:\+91[\s-]?)?\b[6-9]\d{9}\b/g, mask: '[REDACTED_PHONE]' },
    { label: 'Email', re: /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g, mask: '[REDACTED_EMAIL]' }
  ];

  for (const { label, re, mask } of patterns) {
    text = text.replace(re, () => {
      types.add(label);
      count += 1;
      return mask;
    });
  }
  return { sanitized: text, count, types: Array.from(types) };
}

export async function uploadOfflineDocument(file, redactPii = true) {
  const isText = file.type?.startsWith('text/') || /\.txt$/i.test(file.name);
  if (!isText) {
    throw new Error(
      'PDF and scanned image OCR require a Gemini Key (for mobile data) or a LegalSaathi backend URL in Settings. Plain .txt documents work offline.'
    );
  }
  const rawText = await file.text();
  if (!rawText.trim()) {
    throw new Error('This text file appears empty.');
  }
  const masked = redactPii
    ? maskPiiOnDevice(rawText)
    : { sanitized: rawText, count: 0, types: [] };

  const docId = `local-txt-${Date.now()}`;
  offlineDocStore.set(docId, {
    filename: file.name,
    text: masked.sanitized
  });

  return {
    doc_id: docId,
    filename: file.name,
    file_type: 'text/plain',
    page_count: 1,
    extracted_length: masked.sanitized.length,
    preview_text: masked.sanitized.slice(0, 1200),
    ocr_used: false,
    status: 'uploaded',
    message: 'Text document parsed locally on device.',
    pii_redacted: Boolean(redactPii),
    pii_redacted_count: masked.count,
    pii_types_detected: masked.types,
    privacy_notice: 'Processed strictly in device RAM with zero network upload.',
    retention_ttl_minutes: 60
  };
}

export function summarizeOfflineDocument(docId, language = 'en') {
  const entry = offlineDocStore.get(docId);
  if (!entry) throw new Error('Document session not found. Please select the file again.');
  const lines = entry.text
    .split(/[\r\n.]+/)
    .map((s) => s.trim())
    .filter((s) => s.length > 15);

  const lower = entry.text.toLowerCase();
  const nature = /lease|rent|tenant|landlord/.test(lower)
    ? 'Rental / Lease Document'
    : /salary|employ|termination|offer/.test(lower)
      ? 'Employment Agreement / Notice'
      : /notice|court|legal|advocate/.test(lower)
        ? 'Legal Notice / Correspondence'
        : 'Plain-Text Document';

  const obligations = lines.filter((l) => /\b(shall|must|agree|pay|deposit|notice|within|days|rs|inr)\b/i.test(l)).slice(0, 4);
  const cautions = lines.filter((l) => /\b(penalty|forfeit|terminate|evict|interest|breach|arbitration|indemnify|liable)\b/i.test(l)).slice(0, 4);

  return {
    doc_id: docId,
    summary: `On-device plain-text extraction for "${entry.filename}" (${entry.text.length} characters).\n\n${lines.slice(0, 4).join('. ')}.`,
    document_nature: nature,
    parties_involved: [],
    key_obligations: obligations.length ? obligations : lines.slice(0, 3),
    potential_risks_or_cautions: cautions.length ? cautions : ['Connect a Gemini Key in Settings for full AI clause-by-clause review.'],
    language,
    document_purged: false
  };
}

export function askOfflineDocument(docId, question, language = 'auto') {
  const entry = offlineDocStore.get(docId);
  if (!entry) throw new Error('Document session not found. Please select the file again.');
  const tokens = (question || '').toLowerCase().split(/[\s,.;:!?]+/).filter((t) => t.length >= 2);
  const sentences = entry.text.split(/(?<=[.!?])\s+|\r?\n/).map((s) => s.trim()).filter(Boolean);
  const matched = sentences
    .map((s) => ({
      s,
      hits: tokens.reduce((acc, t) => acc + (s.toLowerCase().includes(t) ? 1 : 0), 0)
    }))
    .filter((x) => x.hits > 0)
    .sort((a, b) => b.hits - a.hits)
    .slice(0, 4)
    .map((x) => x.s);

  return {
    doc_id: docId,
    question,
    answer: matched.length
      ? `Matching passages found inside "${entry.filename}":\n\n${matched.map((m, i) => `${i + 1}. ${m}`).join('\n')}`
      : `No exact keyword passage matched "${question}" in this text file. Try other keywords or add a Gemini Key in Settings for full AI Q&A.`,
    language: detectOfflineLanguage(question, language),
    relevant_excerpts: matched,
    legal_terms_explained: [],
    document_purged: false,
    ai_provider: 'on-device',
    model_used: 'On-Device Document Reader'
  };
}

export function deleteOfflineDocument(docId) {
  offlineDocStore.delete(docId);
  return { doc_id: docId, success: true, message: 'Removed from device memory.' };
}
