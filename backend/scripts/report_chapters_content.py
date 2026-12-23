"""
Structured technical content, tables, citations, and screenshots metadata for
LegalSaathi AI VTU 7th-Semester Project Report.
"""

PROJECT_META = {
    "short_title": "LEGALSATHI AI: Multilingual Legal Assistant",
    "cover_name": "“LEGALSATHI AI”",
    "cover_subtitle": "Sovereign Multilingual Legal Rights Awareness & Statutory Assistant",
    "full_title": "LEGALSATHI AI: Sovereign Multilingual Legal Rights Awareness & Statutory Assistant",
    "student_name": "NIKHIL A",
    "student_name_mixed": "Nikhil A",
    "usn": "1ST23IS022",
    "students": [
        ("NIKHIL A", "1ST23IS022"),
    ],
    # Full 4-member group list (if submitting as a group):
    # "team_students": [("HARSHA G A", "1ST23IS011"), ("LIKHIL B", "1ST23IS014"), ("NIKHIL A", "1ST23IS022"), ("SANJAY D D", "1ST23IS031")],
    "guide_name": "Prof. B S Umashankar",
    "guide_desig": "Associate Professor, Dept. of ISE",
    "coordinator_name": "Prof. Padmavathi H G",
    "coordinator_desig": "Assistant Professor, Dept. of ISE",
    "hod_name": "Dr. K Ananthapadmanabha",
    "principal_name": "Dr. H G Chandrakanth",
    "chairman_name": "Dr. V Nagaraj",
    "year": "2026-27",
}

ABSTRACT_PARAGRAPHS = [
    (
        "LEGALSATHI AI: Sovereign Multilingual Legal Rights Awareness & Statutory Assistant is a full-stack "
        "web application designed to help Indian citizens understand their statutory rights and procedural "
        "remedies in plain language. Following India’s July 1, 2024 statutory transition—where the Bharatiya "
        "Nyaya Sanhita (BNS 2023), Bharatiya Nagarik Suraksha Sanhita (BNSS 2023), and Bharatiya Sakshya "
        "Adhiniyam (BSA 2023) replaced the IPC, CrPC, and Evidence Act—the platform bridges the justice "
        "awareness divide by grounding conversational guidance in verified statutory records with citations."
    ),
    (
        "The application accepts typed or voice queries across 11 Indian languages (English, Hindi, Kannada, "
        "Tamil, Telugu, Bengali, Marathi, Gujarati, Malayalam, Punjabi, and Odia), backed by Unicode script "
        "detection and Romanized-to-Indic normalization (/api/speech/normalize-script). Every query undergoes "
        "regex-based PII redaction (Aadhaar, PAN, phone, email, IFSC, bank account, Voter ID, Passport) and "
        "emergency detection surfacing helplines 112, 1091/181, 1930, and 15100 (NALSA Legal Aid)."
    ),
    (
        "For statutory grounding, a Hybrid Retrieval engine combines Pure-Python BM25, Scikit-learn TF-IDF, "
        "multilingual character n-grams, and domain reranking over 19 verified legal records spanning 16 "
        "statutes across 8 legal categories. A Temporal & Jurisdiction Date Guard checks optional incident "
        "dates against the July 1, 2024 cutoff (Section 531 BNSS and Section 358 BNS) to determine whether "
        "repealed IPC/CrPC rules or modern BNS/BNSS provisions apply."
    ),
    (
        "To deliver low-latency recall and privacy, a dual-layer cache (L1 RAM LRU dictionary plus L2 SQLite "
        "response_cache.db) pairs with a Dual Intelligence Orchestrator combining air-gapped local Ollama "
        "(llama3.2:1b) inference and Google Gemini Flash failover. A Multimodal Document Analyzer processes PDF, "
        "TXT, PNG, JPG, and JPEG uploads in RAM using PyMuPDF and Tesseract OCR with a 60-minute TTL purge."
    ),
    (
        "Built with React 18, Vite 5.4, Tailwind CSS, Python 3.11, FastAPI, and three SQLite3 datastores "
        "(response_cache.db, feedback.db, consultations.db), the system also provides a Source Provenance "
        "Registry and a Verified Advocates Directory spanning 20 profiles across 12 languages."
    ),
    (
        "Live verification confirms 29/33 automated pytest tests pass (with 4 environment/threshold failures "
        "documented), 93.8% Hybrid Top-1 precision versus 81.2% baseline TF-IDF (+12.5%), 100.0% language "
        "consistency and emergency detection, and 0.001 s (~1 ms) L1 cache hits, alongside 0/2 strict "
        "no-coverage rejections when permissive synthesis fallback is active."
    ),
]

CH1_BACKGROUND = [
    (
        "Access to basic legal awareness is foundational for citizen empowerment under constitutional "
        "democracy. Across India, everyday disputes involving consumer defects, unpaid wages, landlord "
        "eviction threats, land boundary demarcations, online banking fraud, domestic violence, and police "
        "refusal to register First Information Reports (FIRs) frequently go unaddressed because citizens cannot "
        "read dense statutory language or identify the proper legal forum. When information is sought through "
        "informal advice or commercial search engines, citizens either face impenetrable gazette PDFs written "
        "in formal English or receive generic chatbot answers that invent non-existent statutory sections."
    ),
    (
        "This awareness gap widened significantly on July 1, 2024, when India enacted a sweeping criminal "
        "justice overhaul by repealing three colonial-era statutes—the Indian Penal Code, 1860 (IPC), "
        "the Code of Criminal Procedure, 1973 (CrPC), and the Indian Evidence Act, 1872 (IEA)—and bringing "
        "into force the Bharatiya Nyaya Sanhita, 2023 (BNS), Bharatiya Nagarik Suraksha Sanhita, 2023 (BNSS), "
        "and Bharatiya Sakshya Adhiniyam, 2023 (BSA). Citizens whose grievances occurred prior to July 1, 2024 "
        "remain governed by saved IPC/CrPC transitional rules under Section 531 BNSS and Section 358 BNS, whereas "
        "post-cutoff incidents follow the modern codes. Most general-purpose tools fail to make this distinction."
    ),
    (
        "LEGALSATHI AI brings verified statutory retrieval, vernacular speech interaction, document OCR "
        "examination, and constitutional legal-aid navigation into one unified web platform. Public users "
        "can ask questions in 11 Indian languages, obtain plain-language guidance anchored to canonical "
        "India Code and government URLs, examine uploaded legal documents strictly within volatile local "
        "memory with PII masking, benchmark hybrid search against lexical TF-IDF, and connect with verified "
        "advocates or NALSA 15100 free legal aid panels."
    ),
    (
        "The architecture is implemented with React 18, Vite 5.4, and Tailwind CSS for the responsive Editorial "
        "Gazette user interface; FastAPI and Uvicorn in Python 3.11 for asynchronous API orchestration; "
        "Pure-Python BM25, Scikit-learn TF-IDF, and multilingual character n-grams for retrieval; PyMuPDF "
        "and Tesseract OCR for document parsing; local Ollama (llama3.2:1b) paired with Google Gemini "
        "Flash for dual inference; and SQLite3 for persistent response caching, citizen feedback, and "
        "advocate consultation bookings."
    ),
]

CH1_PROBLEM = [
    (
        "The project addresses the absence of a confidential, vernacular, and verifiable legal information "
        "platform tailored to Indian statutory law. Ordinary citizens often rely on commercial large language "
        "models (LLMs) that hallucinate section numbers, cite repealed colonial penal provisions without "
        "temporal checking, fail to answer regional-language voice queries accurately in native Indic scripts, "
        "and transmit unredacted personal documents containing Aadhaar, PAN, and bank details to third-party servers."
    ),
    (
        "Therefore, an integrated web application is required to sanitize personally identifiable data before "
        "inference, detect emergencies for immediate helpline guidance, normalize Romanized speech transcripts "
        "into native scripts, retrieve verified Indian statutes using hybrid semantic-lexical search with inline "
        "source citations, enforce IPC-versus-BNS cutoff verification, execute locally when offline privacy is "
        "needed, and guide eligible citizens toward verified Bar Council advocates and NALSA 15100 legal aid."
    ),
]

CH1_OBJECTIVES = [
    "To provide a responsive multilingual web interface supporting 11 Indian languages (English, Hindi, Kannada, Tamil, Telugu, Bengali, Marathi, Gujarati, Malayalam, Punjabi, and Odia) with automated script detection.",
    "To normalize phonetic Romanized regional voice transcripts (such as spoken Kannada or Hindi) into native Indic script in the input box for user verification prior to submission.",
    "To retrieve verified statutory provisions across 19 curated legal records and 16 official acts using Hybrid RAG (Pure-Python BM25, TF-IDF cosine vector matching, and multilingual character n-grams).",
    "To display transparent claim-level citations containing Act name, section number, effective date, applicability scope, and canonical government source URLs beside generated guidance.",
    "To implement temporal and state-jurisdiction filtering that automatically detects pre- and post-July 1, 2024 applicability under Section 531 BNSS and Section 358 BNS.",
    "To deliver coexistent Dual AI inference pairing offline local Ollama execution (100% air-gapped privacy) with Google Gemini Flash cloud failover and a dual-layer L1 RAM / L2 SQLite response cache.",
    "To inspect uploaded PDF, TXT, PNG, JPG, and JPEG documents locally in memory using PyMuPDF and Tesseract OCR, performing automatic 8-pattern PII redaction, prompt-injection neutralization, and 60-minute TTL purging.",
    "To maintain a Verified Advocates & Legal Aid Directory (20 counsels across 12 languages), a Source Provenance & Amendment Registry, and SQLite-backed Citizen Feedback and Consultation Booking logs.",
]

CH1_SCOPE = [
    (
        "The implemented scope covers multilingual citizen legal awareness chat, browser and audio voice "
        "transcription across 11 Indian languages, Hybrid vs TF-IDF vs Semantic live search benchmarking, "
        "state/date jurisdiction filtering (All India & States such as Karnataka), Statute Provenance "
        "and Version tracking (statute_update_audit.jsonl), local in-memory document upload and OCR Q&A "
        "with regex PII redaction and immediate or 60-minute automatic memory purge, a 20-advocate directory "
        "with NALSA 15100 filtering and booking persistence, dual-layer response caching (response_cache.db), "
        "and citizen feedback collection (feedback.db)."
    ),
    (
        "The scope explicitly establishes that LegalSaathi AI is an educational legal-awareness assistant "
        "and does not constitute formal legal representation, court filing automation, or a substitute for "
        "qualified advocates. Urgent distress triggers prominently direct users to call 112 (Emergency) or "
        "15100 (NALSA). While the general-counsel extension enables LLM answers on uncovered queries when "
        "cloud/local inference is available, formal production deployment requires enabling strict closed-world "
        "gating, expanded state-by-state statutory corpora, HTTPS transport security, and certified legal audit review."
    ),
]

CH2_RELATED = [
    ("2.1.1 Multilingual legal information access and script normalization", [
        (
            "India recognizes 22 scheduled languages written in diverse Unicode script blocks such as "
            "Devanagari (Hindi, Marathi), Kannada, Tamil, Telugu, Bengali, Gujarati, Malayalam, Gurmukhi "
            "(Punjabi), and Odia. Standard statutory repositories such as India Code and court portals publish "
            "acts predominantly in formal English, creating severe barriers for non-English speakers."
        ),
        (
            "In voice-enabled citizen applications, browser speech recognition engines frequently return "
            "phonetic Romanized strings (for example, spoken Kannada rendered in Latin letters) rather than "
            "native Indic orthography. LegalSaathi AI addresses this with regex root detection for Romanized "
            "Kannada and Hindi plus the /api/speech/normalize-script endpoint, ensuring queries appear in "
            "native script for user confirmation before legal retrieval runs."
        ),
    ]),
    ("2.1.2 Retrieval-Augmented Generation (RAG) and hybrid search", [
        (
            "Standard generative LLMs store parametric knowledge that decays over time and cannot reliably "
            "reproduce exact Indian statutory section numbers or URLs. Retrieval-Augmented Generation (RAG), "
            "introduced by Lewis et al. (2020), grounds language models on non-parametric document indexes "
            "so outputs remain anchored to verifiable sources."
        ),
        (
            "LegalSaathi AI advances baseline keyword matching through a deterministic Hybrid retrieval pipeline "
            "combining Scikit-learn sublinear TF-IDF cosine similarity, Pure-Python BM25 lexical scoring (providing "
            "resilient zero-DLL execution even when system security policies block compiled extensions), "
            "cross-lingual keyword concept expansion (CONCEPT_MAP covering English, Hindi, and Kannada legal terms), "
            "and a domain reranker weighing jurisdiction state and July 1, 2024 statutory transition matches."
        ),
    ]),
    ("2.1.3 Temporal validity across statutory transitions", [
        (
            "Unlike static question-answering datasets, criminal law in India transitioned from the IPC (1860) "
            "and CrPC (1973) to the BNS (2023) and BNSS (2023) on July 1, 2024. Applying post-2024 penal sections "
            "to an incident that occurred before that cutoff violates settled transitional savings clauses."
        ),
        (
            "LegalSaathi AI models effective_date, statute_version, and repealed_by_or_replaces fields directly "
            "in each LegalRecord schema, computing automated temporal jurisdictional warnings whenever an incident "
            "date precedes 2024-07-01."
        ),
    ]),
    ("2.1.4 Privacy-preserving document analysis and PII redaction", [
        (
            "Uploaded citizen legal agreements—such as tenancy leases, employment contracts, or consumer receipts—"
            "routinely contain Aadhaar numbers, PAN cards, telephone numbers, bank account details, and addresses. "
            "Uploading unredacted files directly to third-party APIs creates confidentiality risks, while untrusted "
            "document text can embed prompt-injection payloads attempting to override system rules."
        ),
        (
            "LegalSaathi AI quarantines extracted document text inside <UNTRUSTED_DOCUMENT_EVIDENCE> delimiters, "
            "strips known instruction-override strings via sanitize_document_content, masks eight Indian PII classes "
            "in memory via redact_pii before AI summarization, and expires in-memory sessions automatically after 60 minutes."
        ),
    ]),
    ("2.1.5 Dual-layer caching and edge/cloud AI coexistence", [
        (
            "Repeated citizen questions (such as consumer refund procedures or FIR rights) incur unnecessary "
            "API cost and latency if recomputed from scratch. LegalSaathi AI combines an L1 in-memory LRU RAM "
            "dictionary (up to 500 entries) with L2 persistent SQLite storage (response_cache.db), checking both "
            "exact normalized MD5/SHA256-free keys and semantic similarity (0.6 SequenceMatcher + 0.4 token Jaccard >= 0.82) "
            "while verifying that cached answers match the requested native Indic script."
        ),
    ]),
]

CH2_TECH_CONTEXT = [
    (
        "The user interface is built on React 18, Vite 5.4, and Tailwind CSS 3.4, styled with an Editorial "
        "Legal Gazette visual system and responsive task bar [1]–[3]. The backend API is implemented with "
        "Python 3.11, FastAPI 0.119, Uvicorn, and Pydantic V2 schemas for asynchronous request validation [4]."
    ),
    (
        "Statutory retrieval uses Pure-Python BM25, Scikit-learn TF-IDF vectorizers, and multilingual character "
        "n-grams [5], [6]. Document parsing combines PyMuPDF (fitz) for native PDFs and pytesseract over Pillow "
        "for scanned images [7], [8]. AI inference coexists across local Ollama (llama3.2:1b) for offline "
        "edge execution and Google Gemini Flash (gemini-3.8-flash / gemini-3.1-flash-lite-preview) for fast "
        "cloud failover [9], [10]. Persistent metadata is stored in SQLite3 across response_cache.db, "
        "feedback.db, and consultations.db [11]."
    ),
]

CH2_GAP = [
    (
        "Existing legal portals such as India Code provide authentic legislative texts but assume legal literacy "
        "and English fluency, offering no conversational workflow or regional voice support. Conversely, commercial "
        "AI assistants offer fluent dialogue but frequently fabricate non-existent IPC sections, fail to separate "
        "pre- and post-July 2024 criminal statutes, lack verifiable source registries, and expose unredacted PII."
    ),
    (
        "Prior academic work—including general RAG (Lewis et al. [12]), English legal transformers such as "
        "LEGAL-BERT (Chalkidis et al. [13]), and IndicNLP benchmarks (Kakwani et al. [14])—leaves an architectural "
        "gap bridging vernacular 11-script accessibility, deterministic BNS/BNSS temporal grounding, air-gapped "
        "local execution, and free legal-aid triage. LegalSaathi AI addresses this unified gap while maintaining "
        "honest evaluation metrics rather than claiming unmeasured judicial accuracy."
    ),
]

FR_ROWS = [
    ["FR-01", "The system shall accept citizen legal queries in 11 Indian languages (en, hi, kn, ta, te, bn, mr, gu, ml, pa, or) and 'auto' detect mode.", "High"],
    ["FR-02", "The system shall detect Indic Unicode script blocks and common Romanized Kannada/Hindi patterns.", "High"],
    ["FR-03", "The system shall normalize Romanized speech transcripts into native Indic scripts via /api/speech/normalize-script.", "High"],
    ["FR-04", "The system shall accept audio uploads and transcribe speech via Gemini audio or local Faster-Whisper.", "High"],
    ["FR-05", "The system shall scan all queries for urgent distress keywords and return 112, 1091, 1930, and NALSA 15100 helplines.", "High"],
    ["FR-06", "The system shall check L1 RAM cache and L2 SQLite response_cache before running RAG and AI generation.", "High"],
    ["FR-07", "The system shall retrieve statutory records using Hybrid, TF-IDF, or Dense Semantic modes with side-by-side comparison.", "High"],
    ["FR-08", "The system shall cross-lingually translate non-English queries to English if initial direct retrieval returns zero records.", "Medium"],
    ["FR-09", "The system shall attach ClaimCitation and SourceCitation metadata (Act, Section, Effective Date, URL) to grounded replies.", "High"],
    ["FR-10", "The system shall compare user incident_date against July 1, 2024 and issue IPC vs BNS/BNSS transition warnings.", "High"],
    ["FR-11", "The system shall enforce target native script compliance (>=25% target script ratio) and translate mismatches automatically.", "High"],
    ["FR-12", "The system shall accept PDF, TXT, PNG, JPG, and JPEG files up to 10 MB, extracting text via PyMuPDF or Tesseract OCR.", "High"],
    ["FR-13", "The system shall sanitize prompt injections and locally redact 8 PII classes (Aadhaar, PAN, phone, email, IFSC, account, Voter ID, Passport).", "High"],
    ["FR-14", "The system shall expire uploaded documents in RAM after 60 minutes TTL and support immediate DELETE /api/documents/{id}.", "High"],
    ["FR-15", "The system shall expose a Statute Provenance Registry tracking versions, amendments, and verified legislative URLs.", "Medium"],
    ["FR-16", "The system shall provide a searchable Directory of 20 Advocates with language/city filters, Free Legal Aid toggle, and SQLite booking.", "Medium"],
]

NFR_ROWS = [
    ["NFR-01", "Privacy & Confidentiality", "Private documents stay strictly in local RAM; 8 PII patterns are masked prior to summarization; offline Ollama mode runs without external network calls."],
    ["NFR-02", "Security", "Document Q&A quarantines extracted text inside boundary delimiters and filters known jailbreak/prompt-injection directives."],
    ["NFR-03", "Latency & Caching", "L1 RAM cache hits return within ~1 ms; L2 SQLite persistence retains responses across server restarts."],
    ["NFR-04", "Reliability & Resilience", "Pure-Python BM25 & char n-gram fallback activates automatically if Scikit-learn compiled extensions are blocked; Gemini automatically fails over to Ollama."],
    ["NFR-05", "Maintainability", "Modular FastAPI routers, service classes, and React page components decouple presentation, retrieval, caching, and LLM orchestration."],
    ["NFR-06", "Usability", "Plain-language responses, audio read-aloud TTS (/api/speech/synthesize), follow-up questions, and light/dark themes support diverse citizens."],
    ["NFR-07", "Verifiability", "Every grounded statutory claim includes Act name, Section number, effective date, applicability, and official source URL."],
    ["NFR-08", "Testability", "Core API routes, document sanitization, PII redaction, retrieval precision, and cache behavior are verified by automated test suites."],
]

HW_ROWS = [
    ["HW-01", "Development Workstation", "64-bit laptop/desktop capable of running Python 3.11, Node.js tooling, and React/Vite development server."],
    ["HW-02", "System Memory (RAM)", "Minimum 8 GB RAM; 16 GB RAM recommended for concurrent FastAPI backend, Vite server, and local Ollama LLM execution."],
    ["HW-03", "Storage", "At least 5 GB free SSD space for Python virtual environment, Tesseract OCR models, Ollama llama3.2:1b weights, and SQLite databases."],
    ["HW-04", "Audio & Input Hardware", "Standard microphone on PC or smartphone for regional voice capture; modern browser on desktop or mobile for UI access."],
]

SW_ROWS = [
    ["SW-01", "Windows 10/11 (64-bit) / macOS / Linux", "Operating system environment for local server and development tooling."],
    ["SW-02", "Python 3.11 & FastAPI 0.119", "Backend REST API gateway, Pydantic V2 validation, and service orchestration."],
    ["SW-03", "React 18, Vite 5.4, Tailwind CSS 3.4", "Responsive Editorial Gazette frontend client and build system."],
    ["SW-04", "Scikit-learn & PurePython BM25", "Hybrid lexical/semantic statutory retrieval and ranking engine."],
    ["SW-05", "Local Ollama (llama3.2:1b)", "Air-gapped on-device LLM inference on localhost:11434."],
    ["SW-06", "Google Gemini Flash & Transcribe", "Cloud AI failover generation, Romanized script normalization, and speech STT/TTS."],
    ["SW-07", "Faster-Whisper 1.2.1", "Optional local offline speech transcription engine."],
    ["SW-08", "PyMuPDF 2.1, Pillow & Tesseract 5", "Digital PDF text extraction and multilingual scanned image OCR (eng, hin, kan)."],
    ["SW-09", "SQLite 3", "Persistent relational storage for cache memory, feedback reviews, and lawyer bookings."],
    ["SW-10", "Pytest 9.2", "Automated unit, integration, retrieval, and document security verification."],
]

ARCH_COMP_ROWS = [
    ["React Frontend Client", "Citizen queries, files, filters", "Render Gazette UI, record voice, show citations, manage chat history in localStorage", "HTTP/JSON API calls and rendered bilingual UI"],
    ["FastAPI Gateway & Guards", "HTTP requests, UploadFile bytes", "Validate Pydantic schemas, mask PII, scan emergencies (112/15100), route endpoints", "Validated payloads or HTTP error codes"],
    ["CacheMemoryService (L1+L2)", "Normalized query, lang, state, date", "Exact RAM lookup, SQLite persistence, semantic matching (>=0.82), script validation", "Cached JSON response (~1 ms) or cache miss"],
    ["LegalRetrievalService", "Sanitized / translated query", "Hybrid scoring via BM25, TF-IDF, char n-grams, state & date domain reranking", "Top-k ranked LegalRecord & SourceCitation objects"],
    ["AIService (Ollama + Gemini)", "Prompt, context, target script", "Generate plain-language guidance with citations; enforce script & fallback localization", "Grounded multilingual legal explanation"],
    ["DocumentService & OCR", "PDF / TXT / PNG / JPG / JPEG", "PyMuPDF / Tesseract extraction, injection filtering, PII redaction, 60-min TTL cleanup", "Redacted excerpts, Q&A answers, summaries"],
    ["SQLite Databases & JSON KB", "Records, reviews, bookings", "Persist response_cache, cache_metrics, feedback_reviews, consultations, statute audits", "Durable structured rows & verified statutes"],
]

TRANSITION_RULES_ROWS = [
    ["Query Submitted", "Cache Lookup", "Sanitize control chars; run detect_emergency; normalize query key."],
    ["Cache Hit (RAM / DB)", "Deliver Response", "Verify target Indic script matches (>=25% native chars); reject & regenerate if mismatched."],
    ["Cache Miss", "Hybrid RAG Search", "Execute direct retrieval; translate to English via cross-lingual fallback if 0 matches."],
    ["Records Found & Incident < 2024-07-01", "Grounded Response + Warning", "Attach Section 531 BNSS / Section 358 BNS warning explaining IPC 1860 applicability."],
    ["Records Found & Incident >= 2024-07-01", "Grounded Response", "Generate response in target script with mandatory ClaimCitation brackets."],
    ["No Records Found", "Counsel / No-Coverage Notice", "Provide statutory civic awareness via AI or synthesized No-Coverage notice routing to NALSA 15100."],
    ["Document Uploaded", "In-Memory Hold (60 min)", "Redact 8 PII categories; quarantine text; purge automatically after TTL or manual Delete."],
]

TECH_STACK_ROWS = [
    ["Frontend framework", "React 18.3.1", "Component-based single-page interface (Home, Chat, Laws, Documents, Lawyers, About, Settings)."],
    ["Build tooling", "Vite 5.4 & Node.js", "Fast development server (port 5173), API proxying to port 8000, production bundler."],
    ["Styling", "Tailwind CSS 3.4 & Lucide", "Responsive utility styling, light/dark modes, Editorial Gazette typography & icons."],
    ["Backend framework", "FastAPI 0.119 & Uvicorn", "Asynchronous REST gateway across 8 specialized route modules."],
    ["Information Retrieval", "PurePython BM25 & Scikit-learn", "Hybrid lexical/character n-gram/TF-IDF retrieval with zero-DLL fallback."],
    ["Edge & Cloud AI", "Ollama (llama3.2:1b) & Gemini", "Coexistent offline privacy execution and cloud failover synthesis."],
    ["Document OCR", "PyMuPDF & pytesseract", "Multi-page PDF parsing and scanned image OCR (English, Hindi, Kannada)."],
    ["Speech Pipeline", "WebSpeech, Gemini & Whisper", "Audio capture, transcription, script normalization, and WAV TTS synthesis."],
    ["Persistent Storage", "SQLite 3 & JSON", "response_cache.db, feedback.db, consultations.db, legal_knowledge_base.json."],
    ["Testing & QA", "Pytest 9.2", "Automated API, retrieval, document security, and multilingual verification."],
]

DATA_MODEL_ROWS = [
    ["response_cache.cache_key", "Composite normalized query + lang + jurisdiction + date", "Indexed lookup key guaranteeing context-isolated cache hits."],
    ["response_cache.response_json", "Serialized ChatResponse payload", "Checked by answer_matches_language() before serving Indic queries."],
    ["cache_metrics.total_saved_ms", "Cumulative inference latency saved", "Updated atomically on L1 RAM and L2 SQLite exact/semantic hits."],
    ["feedback_reviews.rating", "Integer 1 to 5 star citizen rating", "Validated via Pydantic ge=1, le=5 bounds before SQLite insert."],
    ["feedback_reviews.category", "Review topic (Legal Accuracy, UI, Speed, etc.)", "Aggregated for live distribution statistics in /api/feedback."],
    ["consultations.reference_id", "Unique booking reference ID (e.g. LSA-XXXX)", "Links citizen consultation booking with verified advocate record."],
    ["consultations.urgency", "Citizen-indicated case urgency level", "Stored with preferred mode (In-Person, Video Call, Phone)."],
    ["LegalRecord.document_id", "Unique statute identifier (e.g. PROP-001)", "Primary key across legal_knowledge_base.json & citation cards."],
    ["LegalRecord.effective_date", "YYYY-MM-DD statutory commencement date", "Evaluated by _check_temporal_validity against 2024-07-01 cutoff."],
    ["statute_update_audit.jsonl", "Append-only amendment audit entries", "Written whenever /api/legal/registry/update modifies statute versions."],
]

LIVE_TEST_SAMPLE_ROWS = [
    ["Languages Supported", "11 Languages (`en`, `hi`, `kn`, `ta`, `te`, `bn`, `mr`, `gu`, `ml`, `pa`, `or`) + `auto`", "Verified live via `/api/languages` and Settings UI"],
    ["Verified Statutory KB", "19 Records covering 16 Canonical Acts across 8 Legal Categories", "Indexed on startup into PurePython BM25 + Hybrid engine"],
    ["Verified Advocates", "20 Advocate profiles spanning 12 regional languages", "Verified live via `tests/test_lawyers_languages.py` (PASSED)"],
    ["Cache Memory Store", "76 Persisted entries in `response_cache.db`; 0.001 s (~1 ms) L1 RAM hit", "Measured live in `/api/cache/stats` and `fig_chat_en.png`"],
    ["Citizen Reviews Store", "7 Feedback entries stored in `feedback.db` (`feedback_reviews`)", "Verified by direct SQLite inspection and Settings UI"],
    ["Consultation Bookings", "2 Consultation booking rows stored in `consultations.db`", "Verified by direct SQLite table inspection"],
]

USE_CASE_ROWS = [
    ["Indian Citizen / Victim", "Submit text/voice queries in 11 languages; filter by state & date; review citations; call 112/15100.", "Requires valid query string; voice normalization requires microphone or audio file."],
    ["Document Reviewer", "Upload PDF, TXT, PNG, JPG, JPEG; inspect PII-redacted text; ask document questions; delete immediately.", "File size <= 10 MB; allowed formats strictly enforced."],
    ["Legal Researcher", "Search 8 law categories; inspect Source Version Registry; compare TF-IDF vs Dense vs Hybrid scores.", "Knowledge base loaded (19 records indexed on startup)."],
    ["Legal Aid Seeker / Reviewer", "Filter 20 advocates by city, specialization, language, or Free Legal Aid; book consultation; submit review.", "Valid form fields (phone/name/rating 1..5); persisted to SQLite."],
]

RESULTS_TABLE_ROWS = [
    ["Automated pytest Suite", "29 / 33 passed (4 failed in run)", "Core API, documents, PII redaction, advocates, and standard retrieval passed; 4 failures stem from external network rate limits (503), updated exception string, and permissive fallback threshold."],
    ["Hybrid Benchmark (evaluate.py)", "15 / 16 P@1 (93.8%) | MRR 0.969", "+12.5% P@1 gain over TF-IDF baseline (13/16 = 81.2%, MRR 0.844) across English, Hindi, and Kannada queries; avg latency 111.2 ms."],
    ["Citation & Source Verification", "15/16 Act & Section (93.8%), 16/16 URL (100%)", "Every matched statutory record returned canonical India Code or ministry URLs."],
    ["Language & Emergency Checks", "19 / 19 passed (100.0%)", "All English, Hindi, Kannada, Romanized, and urgent-distress benchmark cases passed."],
    ["Out-of-Scope No-Coverage", "0 / 2 rejected strictly", "Current uncovered_prompt LLM counseling fallback answers out-of-scope queries instead of hard rejecting; requires toggle for strict closed-world mode."],
    ["Live Advocates & Language Filter", "20 Advocates, PASSED (live API)", "Gujarati, Malayalam, Punjabi, Odia (3 advocates each) and Free Legal Aid NALSA filters verified live."],
    ["L1 Cache Recall & Live UI", "0.001 s (~1 ms) exact hit (76 cached rows)", "Verified live in ChatPage badge (`CACHE HIT (~1ms)`) and `/api/cache/stats`."],
]

ACRONYMS_ROWS = [
    ["AI", "Artificial Intelligence"],
    ["API", "Application Programming Interface"],
    ["BM25", "Best Matching 25 (Probabilistic Information Retrieval Ranking)"],
    ["BNS", "Bharatiya Nyaya Sanhita, 2023"],
    ["BNSS", "Bharatiya Nagarik Suraksha Sanhita, 2023"],
    ["BSA", "Bharatiya Sakshya Adhiniyam, 2023"],
    ["CrPC", "Code of Criminal Procedure, 1973"],
    ["CSS", "Cascading Style Sheets"],
    ["DLSA", "District Legal Services Authority"],
    ["FIR", "First Information Report"],
    ["FR / NFR", "Functional Requirement / Non-Functional Requirement"],
    ["IPC", "Indian Penal Code, 1860"],
    ["ISE", "Information Science and Engineering"],
    ["JSON", "JavaScript Object Notation"],
    ["LLM", "Large Language Model"],
    ["MRR", "Mean Reciprocal Rank"],
    ["NALSA", "National Legal Services Authority (Helpline 15100)"],
    ["OCR", "Optical Character Recognition"],
    ["PII", "Personally Identifiable Information"],
    ["RAG", "Retrieval-Augmented Generation"],
    ["REST", "Representational State Transfer"],
    ["SQL", "Structured Query Language"],
    ["TF-IDF", "Term Frequency–Inverse Document Frequency"],
    ["TTL", "Time To Live (60-minute In-Memory Retention Limit)"],
    ["UML", "Unified Modeling Language"],
    ["USN", "University Seat Number"],
    ["VTU", "Visvesvaraya Technological University"],
]

REFERENCES_LIST = [
    "[1] Meta Open Source, “React Documentation.” [Online]. Available: https://react.dev/",
    "[2] VoidZero / Evan You, “Vite: Next Generation Frontend Tooling.” [Online]. Available: https://vite.dev/",
    "[3] Tailwind Labs, “Tailwind CSS Documentation.” [Online]. Available: https://tailwindcss.com/docs",
    "[4] S. Ramirez, “FastAPI Framework Documentation.” [Online]. Available: https://fastapi.tiangolo.com/",
    "[5] F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
    "[6] S. Robertson and H. Zaragoza, “The Probabilistic Relevance Framework: BM25 and Beyond,” Foundations and Trends in Information Retrieval, vol. 3, no. 4, pp. 333–389, 2009.",
    "[7] Artifex Software, “PyMuPDF (fitz) Documentation.” [Online]. Available: https://pymupdf.readthedocs.io/",
    "[8] R. Smith, “An Overview of the Tesseract OCR Engine,” in Proc. Ninth Int. Conf. on Document Analysis and Recognition (ICDAR), pp. 629–633, 2007.",
    "[9] Ollama, “Get up and running with large language models locally.” [Online]. Available: https://ollama.com/",
    "[10] Google DeepMind, “Gemini: A Family of Highly Capable Multimodal Models,” arXiv:2312.11805, 2023.",
    "[11] SQLite Consortium, “SQLite Documentation.” [Online]. Available: https://www.sqlite.org/docs.html",
    "[12] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
    "[13] I. Chalkidis, M. Fergadiotis, P. Malakasiotis, N. Aletras, and I. Androutsopoulos, “LEGAL-BERT: The Muppets straight out of Law School,” in Proc. Findings of EMNLP, pp. 2898–2904, 2020.",
    "[14] D. Kakwani et al., “IndicNLPSuite: Monolingual Corpora, Evaluation Benchmarks and Pre-trained Multilingual Language Models for Indian Languages,” in Proc. Findings of EMNLP, pp. 4948–4961, 2020.",
    "[15] Ministry of Law and Justice, Government of India, “The Bharatiya Nyaya Sanhita, 2023 (Act No. 45 of 2023),” The Gazette of India Extraordinary, Dec. 2023.",
    "[16] Ministry of Law and Justice, Government of India, “The Bharatiya Nagarik Suraksha Sanhita, 2023 (Act No. 46 of 2023),” The Gazette of India Extraordinary, Dec. 2023.",
    "[17] Legislative Department, Government of India, “India Code: Digital Repository of All Central and State Acts.” [Online]. Available: https://www.indiacode.nic.in/",
    "[18] National Legal Services Authority (NALSA), “Legal Services Authorities Act, 1987 & Toll-Free Helpline 15100.” [Online]. Available: https://nalsa.gov.in/",
]
