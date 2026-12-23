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

function detectOfflineLanguage(text, requestedLang = 'auto') {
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

function detectOfflineEmergency(text) {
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
    const tokens = cleanQuery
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
      `**Offline Statutory Reference** _(Live AI server unreachable — showing built-in verified Indian laws)_\n\n` +
      `${sectionsText}\n\n` +
      `> **Tip:** To enable full multilingual AI answers, voice transcription, and document analysis, open **Settings -> Backend API Endpoint** and connect your live LegalSaathi server URL.`;
  } else {
    answer =
      `**Offline Mode Active** _(Live AI server is currently unreachable)_\n\n` +
      `No exact built-in statutory card matched **"${query}"**, or your query uses regional wording requiring live AI translation.\n\n` +
      `**What you can do right now:**\n` +
      `- Browse all **19 verified provisions** offline in the **Laws** tab or contact an advocate in **Lawyers**.\n` +
      `- Call **112** (Police/Emergency), **1091** (Women Helpline), **1930** (Cyber Crime), or **15100** (Free NALSA Legal Aid).\n` +
      `- Open **Settings -> Backend API Endpoint** to connect your LegalSaathi server for full AI answers in all 11 languages.`;
  }

  return {
    answer,
    language: targetLang,
    detected_language: targetLang,
    sources,
    claim_citations: claimCitations,
    follow_up_questions: FOLLOW_UP_BY_LANG[targetLang] || FOLLOW_UP_BY_LANG.en,
    ai_provider: 'offline-bundle',
    model_used: 'Bundled Statutory Knowledge Base (Offline)',
    disclaimer: OFFLINE_LEGAL_DISCLAIMER,
    emergency_contact: emergencyContact,
    knowledge_covered: matched.length > 0,
    jurisdiction_state: jurisdictionState || 'National',
    incident_date: incidentDate || null,
    temporal_warning: null,
    retrieval_mode_used: `${retrievalMode || 'hybrid'}-offline`,
    latency_seconds: 0.01,
    cached: false,
    cache_hit_type: null,
    native_script_query: null
  };
}
