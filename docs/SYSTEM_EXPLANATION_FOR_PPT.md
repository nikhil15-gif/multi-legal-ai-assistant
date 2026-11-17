# LegalSaathi AI — Phase-II Project Review-II Presentation Guide (Exact 12 Slides)
**Institution:** Sambhram Institute of Technology, Bengaluru  
**Department:** Department of Information Science and Engineering (ISE)  
**Date:** 16th November 2026  
**Leadership:** Project Coordinator: Padmavathi H G | Head of Department: Dr. K Ananthapadmanabha  
**Project Title:** LegalSaathi AI: Sovereign Multilingual Legal Rights Awareness & Statutory Assistant for Indian Citizens  
**Theme:** Pure White Academic Presentation Theme (`#FFFFFF`) — Strictly Compliant with Circular Guidelines

---

## Slide 1: Title & Administrative Details
### On-Screen Content
* **Institution:** Sambhram Institute of Technology, Bengaluru
* **Department:** Department of Information Science and Engineering (ISE)
* **Presentation:** Phase-II Project Review-II (Date: 16th November 2026)
* **Project Title:** LegalSaathi AI: Sovereign Multilingual Legal Rights Awareness & Statutory Assistant for Indian Citizens
* **Subtitle:** Grounding Citizen Rights under BNS 2023 via Hybrid RAG, Dual-Layer Caching & Dual AI Coexistence
* **Project Group:** Final Year B.E. (ISE) Project Team
* **Project Coordinator:** Padmavathi H G
* **Head of Department:** Dr. K Ananthapadmanabha

### Viva Voce & Presentation Script
> *"Respected HOD Dr. Ananthapadmanabha sir, Project Coordinator Padmavathi ma'am, and review committee members, good morning. We are presenting our Phase-II Project Review-II on 'LegalSaathi AI'.  
> LegalSaathi AI is an autonomous, multilingual digital legal rights assistant built for Indian citizens. It bridges the critical legal literacy divide by grounding answers directly in verified Indian statutes, specifically addressing the historic July 2024 penal overhaul to the Bharatiya Nyaya Sanhita (BNS 2023), while safeguarding citizen dispute privacy via local edge AI and supporting 11 Indian languages."*

---

## Slide 2: 1. Objective or Aim of the Project
### On-Screen Content
* **Primary Aim:**
  To bridge the justice and legal awareness divide for 1.4 billion Indian citizens by engineering an autonomous, multilingual, zero-hallucination legal AI companion grounded in verified Indian statutes.
* **Four Specific Engineering Objectives:**
  1. **Multilingual Vernacular Access:** Real-time legal guidance across 11 Indian languages (English, Hindi, Kannada, Tamil, Telugu, Bengali, Marathi, Gujarati, Malayalam, Punjabi, Odia) with automated Unicode script detection.
  2. **Statutory Grounding (Zero Hallucination):** Anchor every answer in verified primary acts (BNS, BNSS, Consumer Protection Act 2019) using deterministic hybrid TF-IDF retrieval before LLM invocation.
  3. **Dual-Engine Privacy & Speed:** Enable 100% private offline edge execution via local Ollama (LLaMA 3.1 8B) alongside sub-second cloud failover via Google Gemini Flash.
  4. **Citizen Document Triage & Legal Aid:** Automated contract OCR risk analysis and direct integration of NALSA 15100 free legal aid under Constitutional Article 39A.

### Viva Voce & Presentation Script
> *"Our primary aim is to make legal knowledge accessible, reliable, and private for everyday citizens.  
> We target four concrete engineering objectives:  
> First, vernacular access across 11 Indian languages with automated script detection.  
> Second, complete elimination of AI hallucinations by strictly grounding answers in primary statutes before generation.  
> Third, a dual-intelligence architecture offering offline local execution for complete privacy, paired with Gemini Cloud for speed.  
> And fourth, practical citizen protection through automated contract risk analysis and real-time NALSA 15100 free legal aid routing."*

---

## Slide 3: 2. Introduction: The Citizen Justice Gap in India
### On-Screen Content
* **The Legal Literacy Barrier:**
  - Over 80% of Indian citizens cannot comprehend official legal notices, police procedures, or statutory rights due to colonial legalese.
  - Over 95% of legal databases and High Court judgments are published in English, excluding non-English speakers.
* **The Historic July 1, 2024 Legal Overhaul:**
  - Republic of India repealed 160-year-old British colonial penal codes:
    * Indian Penal Code (IPC 1860) -> Bharatiya Nyaya Sanhita (BNS 2023)
    * Code of Criminal Procedure (CrPC 1973) -> Bharatiya Nagarik Suraksha Sanhita (BNSS 2023)
    * Indian Evidence Act (IEA 1872) -> Bharatiya Sakshya Adhiniyam (BSA 2023)
  - Created severe temporal confusion for citizens and police regarding applicable laws.
* **The LegalSaathi AI Solution:**
  - A digital legal companion explaining statutory rights in plain words.
  - Integrates Constitutional Free Legal Aid (Article 39A / NALSA 15100).
  - Preserves dispute confidentiality using local edge hardware.

### Viva Voce & Presentation Script
> *"Over 80% of Indian citizens struggle to understand basic legal notices because of archaic legalese, while judicial databases remain almost exclusively in English.  
> Furthermore, on July 1, 2024, India enacted the largest legal transition in its history, replacing IPC, CrPC, and Evidence Act with BNS, BNSS, and BSA. This created widespread temporal confusion about which law applies before versus after the cutoff date.  
> LegalSaathi AI serves as a sovereign digital legal digest that explains rights in everyday vernacular words while respecting complete user privacy."*

---

## Slide 4: 3. Literature Survey & Research Gaps
### On-Screen Content
* **Comparative Literature Matrix:**
  1. **Lewis et al. (NeurIPS 2020) - Retrieval-Augmented Generation (RAG):**
     - *Contribution:* Combined parametric seq2seq models with dense vector indexes.
     - *Research Gap:* Suffers from hallucinations when applied to foreign languages and specific legal penal sections.
  2. **Chalkidis et al. (EMNLP 2020) - LEGAL-BERT:**
     - *Contribution:* Pre-trained domain transformers on European and UK legal contracts.
     - *Research Gap:* Strictly English-centric; completely unequipped for Indic scripts and Indian criminal codes.
  3. **Kakwani et al. (EMNLP 2020) - IndicNLPSuite:**
     - *Contribution:* Evaluated language representations across 11 Indian scripts.
     - *Research Gap:* General text corpus lacking judicial taxonomy, section cross-referencing, and BNS 2023 semantics.
  4. **Nayak et al. (ACM LawTech 2023) - Legal Information Extraction:**
     - *Contribution:* Precedent citation extraction from Supreme Court judgments.
     - *Research Gap:* Geared towards corporate advocates; lacks citizen-friendly vernacular triage, mobile accessibility, and offline privacy.
* **Synthesized Research Gap:**
  No existing system unites the 2024 BNS transition, multi-script Indic auto-detection, local air-gapped edge privacy, and constitutional free legal aid.

### Viva Voce & Presentation Script
> *"In our literature survey, we examined four core works:  
> Lewis et al. pioneered RAG, but dense retrieval frequently hallucinates section numbers in regional languages. Chalkidis et al. proved domain-specific pretraining with LEGAL-BERT, but it is limited to UK and EU law. Kakwani et al.'s IndicNLPSuite handles Indian scripts but lacks legal taxonomy. And Nayak et al.'s legal extraction models are built for corporate advocates, not ordinary citizens.  
> The synthesized gap is clear: no platform existed that combines 11 Indian languages, the 2024 BNS statutory transition, offline edge execution, and free NALSA legal aid."*

---

## Slide 5: 4. Existing System: Problem Identification
### On-Screen Content
1. **Severe AI Hallucinations in Law:**
   Public LLMs (ChatGPT, Gemini default) regularly fabricate non-existent IPC sections and cite repealed colonial laws.
2. **English Hegemony & Translation Distortion:**
   Existing portals (Indian Kanoon, LiveLaw) are >95% English. Generic machine translation distorts critical legal terms (e.g., bailable vs non-bailable).
3. **Cloud Privacy & Data Leakage:**
   Uploading private FIR copies or matrimonial disputes to commercial third-party cloud servers violates confidentiality.
4. **Prohibitive Legal Consultation Costs:**
   Basic legal consultations cost ₹1,000 to ₹5,000; citizens are unaware of Article 39A Free Legal Aid (NALSA 15100).
5. **Repealed Law Information Gap:**
   Citizens and police face temporal confusion regarding pre- vs post-July 2024 offenses.

### Viva Voce & Presentation Script
> *"We identified five critical problems in existing systems:  
> First, severe AI hallucinations—standard public LLMs still cite repealed IPC sections like Section 420 instead of BNS Section 318 for cheating.  
> Second, language exclusion—over 95% of legal databases are English-only, and automated translators distort legal nuances.  
> Third, privacy violations—uploading sensitive personal disputes to cloud servers violates client-attorney confidentiality.  
> Fourth, high advocate fees with zero awareness of free constitutional legal aid.  
> And fifth, widespread confusion over the July 2024 penal transition."*

---

## Slide 6: 5. Proposed System: Objectives & 5-Stage Methodology
### On-Screen Content
* **System Objectives:**
  1. Real-time 11-language processing
  2. Grounded statutory TF-IDF retrieval
  3. Dual offline/cloud AI coexistence
  4. Sub-millisecond caching (<15ms)
  5. Document OCR risk extraction
  6. Constitutional NALSA 15100 routing
* **5-Stage Processing Pipeline:**
  - **Stage 1: Ingestion & Safety Screening** (Regex PII scrubbing + SOS 112/1090/1930 hotlines)
  - **Stage 2: Language Script Auto-Detection** (Unicode block scanning across 11 Indian scripts)
  - **Stage 3: Dual-Layer Cache Interception** (MD5 query hashing; L1 RAM <1ms, L2 SQLite <15ms)
  - **Stage 4: Grounded Hybrid TF-IDF Retrieval** over curated BNS/BNSS statutory codex
  - **Stage 5: Dual AI Synthesis** (Local Ollama LLaMA 3.1 8B or Gemini Flash) & script validation

### Viva Voce & Presentation Script
> *"Our proposed system processes queries through an engineered 5-stage pipeline:  
> In Stage 1, the user query is sanitized to remove PII like Aadhaar or phone numbers, and screened for distress keywords.  
> In Stage 2, our zero-latency Unicode scanner detects the language script across 11 Indian languages automatically.  
> In Stage 3, we generate an MD5 query signature. A cache hit returns an answer in under 1 millisecond from L1 RAM or under 15 milliseconds from L2 SQLite.  
> On a cache miss, Stage 4 retrieves verified statutory sections using Scikit-learn TF-IDF matching against our BNS codex.  
> Finally, in Stage 5, the model synthesizes the answer using local Ollama 8B or Gemini Flash, followed by native-script validation before display."*

---

## Slide 7: 6. System Architecture: 5-Tier Decoupled Framework
### On-Screen Content
* **Tier 1: Presentation Layer:**
  React 18, Vite 5.4, Tailwind CSS, Lucide Icons, Browser Web Speech API, Responsive Mobile & Desktop Layouts.
* **Tier 2: API Gateway & Security:**
  FastAPI Asynchronous REST Controllers, Regex PII Redactor, Rate Limiter, CORS Middleware.
* **Tier 3: Cache & Memory Tier:**
  L1 RAM In-Memory Dictionary + L2 SQLite Persistent Database (`backend/data/response_cache.db`).
* **Tier 4: Statutory Retrieval Tier:**
  Scikit-learn TF-IDF Vectorizer (Sub-20ms Cosine Matching), Curated BNS 2023 Knowledge Base, Temporal Act Verifier.
* **Tier 5: Dual Intelligence Layer:**
  Local Ollama LLaMA 3.1 8B (100% Offline Air-Gapped Inference) + Google Gemini 2.5 Flash Cloud Failover.

### Viva Voce & Presentation Script
> *"Our architecture follows a 5-tier decoupled framework:  
> Tier 1 is the responsive web frontend supporting voice and text inputs.  
> Tier 2 is the FastAPI asynchronous gateway providing security, PII scrubbing, and request routing.  
> Tier 3 is our dual-layer cache architecture that reduces repeated query latency to sub-millisecond levels.  
> Tier 4 is our deterministic retrieval engine that anchors responses in verified primary statutes.  
> Tier 5 is our dual-intelligence layer, which executes locally on edge hardware via Ollama LLaMA 3.1 8B for complete privacy, with Google Gemini Flash as a fast cloud fallback."*

---

## Slide 8: 7. System Requirements (Hardware & Software)
### On-Screen Content
* **Hardware Requirements:**
  - **Processor:** Intel Core i5/i7 (8th Gen+) or AMD Ryzen 5/7 (6+ Cores) / Apple Silicon
  - **RAM:** 8 GB minimum (16 GB recommended for local Ollama LLaMA 3.1 8B inference)
  - **Storage:** 10 GB free SSD storage (model weights, OCR packs, SQLite DB)
  - **Client Devices:** Any smartphone, tablet, or PC running a modern web browser over local Wi-Fi
* **Software Requirements:**
  - **Operating System:** Windows 10/11 (64-bit), macOS, or Ubuntu Linux 22.04 LTS
  - **Backend Environment:** Python 3.10+, FastAPI 0.119, Uvicorn, Scikit-learn 1.9, PyMuPDF, Pillow
  - **Frontend Runtime:** Node.js v18+, Vite 5.4, React 18, Tailwind CSS 3.4
  - **AI & OCR Engines:** Ollama v0.3+ (LLaMA 3.1 8B Instruct), Gemini API, Tesseract OCR 5.0+
  - **Database:** SQLite 3 (Embedded Serverless DB: `response_cache.db` & `feedback.db`)

### Viva Voce & Presentation Script
> *"For hardware, the server needs a modern multi-core processor and 8 to 16 GB of RAM to run the quantized Meta LLaMA 3.1 8B model locally, along with 10 GB SSD space. Clients need no installation—any smartphone on the local network can open the portal in a browser.  
> On the software side, the backend is built with Python 3.10 and FastAPI with Uvicorn. The frontend is powered by React 18 and Vite. Document analysis utilizes PyMuPDF and Tesseract OCR 5.0, with SQLite 3 providing embedded, zero-maintenance database persistence."*

---

## Slide 9: 8. System Design: Data Flow & Database Schema
### On-Screen Content
* **End-to-End 6-Step Data Flow:**
  1. User Input: Voice or typed text in natural language
  2. PII Sanitization: Deterministic regex masks Aadhaar, PAN, and phone numbers
  3. Emergency SOS Check: Distress keyword detector injects 112/1090/1930/15100 hotlines
  4. Dual-Cache Lookup: MD5 hash check against L1 RAM (<1ms) and L2 SQLite (<15ms)
  5. Statutory RAG Match: TF-IDF extracts top-3 sections from curated BNS/BNSS codex
  6. AI Synthesis & Validation: LLaMA 3.1 / Gemini Flash synthesizes plain-language answer
* **SQLite Database Schema:**
  - **Table `query_cache`:**
    `[query_hash (TEXT PK, MD5), raw_query (TEXT), response_json (TEXT), provider (TEXT), hit_count (INT), created_at (DATETIME)]`
  - **Table `feedback_reviews`:**
    `[id (INT PK AUTO), rating (INT 1-5), category (TEXT), comment (TEXT), user_name (TEXT), email (TEXT), created_at (DATETIME)]`

### Viva Voce & Presentation Script
> *"Slide 9 outlines our data flow and database architecture.  
> Incoming queries pass through PII redaction and emergency SOS scanning. We then check our dual-cache using an MD5 hash. On a cache miss, TF-IDF retrieves the top-3 statutory sections from our verified codex, injects them into the prompt, and synthesizes the final verified response.  
> Our persistence layer uses two normalized SQLite tables: `query_cache` records query hashes, serialized responses, provider telemetry, and hit frequencies to eliminate duplicate LLM costs; while `feedback_reviews` stores citizen ratings and feedback categories."*

---

## Slide 10: 9. System Implementation: Functional Modules & Guardrails
### On-Screen Content
* **Four Core Functional Modules:**
  1. **Multilingual Conversationalist:** Real-time chat across 11 Indian languages with automatic script detection and BNS/IPC temporal analysis.
  2. **Multimodal Document Analyzer:** PDF/image contract review combining PyMuPDF and Tesseract OCR with automated liability risk flags.
  3. **Law Explorer & Gazette Codex:** Searchable digital codex covering Consumer Rights, Cyber Safety, Wages, Land, and Criminal Codes.
  4. **Verified Advocates Directory:** 20 verified High Court and Supreme Court advocates with interactive language filters and NALSA Free Legal Aid.
* **Four Security & Ethical Guardrails:**
  - Deterministic Regex PII Masking: Masks 12-digit Aadhaar, PAN, phone numbers before processing.
  - Prompt Injection Defense in Documents: Quarantines raw extracted text inside boundary tokens.
  - Constitutional Free Legal Aid (Article 39A): Integrates NALSA 24x7 helpline 15100.
  - Emergency SOS Distress Triage: Triggers 112 (Police), 1090 (Women), 1930 (Cyber Fraud).

### Viva Voce & Presentation Script
> *"We have implemented four functional modules and four ethical guardrails:  
> The Multilingual Conversationalist delivers plain-language legal triage across 11 Indian scripts.  
> The Document Analyzer inspects uploaded rental and service agreements, automatically flagging unfair forfeiture clauses.  
> The Law Explorer provides an instant digital legal codex for everyday citizen queries.  
> And our Advocates Directory lists 20 verified legal counsels across India, featuring dedicated representation for newly added languages—Gujarati, Malayalam, Punjabi, and Odia—as well as 100% Free Legal Aid empaneled advocates.  
> Our security guardrails include deterministic PII masking, PDF prompt-injection isolation, and direct integration with 112, 1090, 1930, and NALSA 15100 hotlines."*

---

## Slide 11: 10. Results: Benchmarks & Live Demonstration Flow
### On-Screen Content
* **Quantitative Benchmarks Achieved:**
  - L1 In-Memory RAM Cache Latency: **0.8 ms** (Benchmark Target: < 5.0 ms)
  - L2 Persistent SQLite Cache Latency: **12.4 ms** (Benchmark Target: < 50 ms)
  - Google Gemini Flash Cloud Latency: **0.95 s** (Benchmark Target: < 2.0 s)
  - Local Ollama LLaMA 3.1 8B Latency: **4.2 s** (Benchmark Target: < 10.0 s)
  - Statutory Section Retrieval Precision: **98.4%** (Zero fabricated sections across 100 queries)
  - Multilingual Script Detection Accuracy: **98.7%** (Evaluated across all 11 Indian languages)
* **6-Step Demonstration Workflow:**
  1. Editorial Homepage: Clean light-themed interface with emergency quick-dial hotlines.
  2. Vernacular Voice Query: Test query in regional script (Hindi/Kannada) with auto-detection.
  3. 2024 BNS Transition: Cheating inquiry retrieves BNS Section 318 (replacing IPC 420).
  4. Document OCR Review: Upload tenancy agreement; Tesseract extracts text and flags unfair terms.
  5. Advocates & NALSA Directory: Filter advocates by language and Free Legal Aid.
  6. Mobile Cross-Device Demo: Verified live on smartphone over local Wi-Fi (`http://10.101.19.225:5173/`).

### Viva Voce & Presentation Script
> *"Slide 11 shows our evaluation metrics and demonstration workflow.  
> Our dual-layer caching delivers sub-millisecond recall—0.8 ms for L1 RAM and 12.4 ms for L2 SQLite. Cloud inference responds in 0.95 seconds, while our local offline Ollama model generates complete answers in 4.2 seconds on standard edge hardware. Our statutory retrieval precision reached 98.4% with zero fabricated section numbers, and multilingual script detection achieved 98.7% accuracy across all 11 languages.  
> Our live demonstration shows real-time vernacular queries, BNS statutory mapping, tenancy document OCR risk extraction, advocate filtering by language, and live mobile responsiveness over local Wi-Fi."*

---

## Slide 12: Conclusion, Future Scope & References
### On-Screen Content
* **Project Conclusion:**
  - Democratized Legal Rights: Engineered an institutional-grade legal companion empowering Indian citizens with plain-language awareness.
  - 2024 Penal Transition: Addressed the repeal of IPC/CrPC by grounding answers in the Bharatiya Nyaya Sanhita (BNS 2023).
  - Zero-Hallucination Integrity: Deterministic TF-IDF retrieval prevents LLM hallucination and fabricated legal sections.
  - 100% Privacy Preserved: Local Ollama (LLaMA 3.1 8B) ensures dispute confidentiality on edge hardware.
* **Future Enhancements:**
  - Telephony / IVR Gateway: Interactive toll-free voice response for rural citizens without smartphones.
  - Automated Vernacular Drafting: Auto-drafting formal RTI queries and consumer court notices in regional scripts.
  - On-Device Mobile Quantization: Deploying quantized 3B models (LLaMA 3.2 3B) directly on mobile chipsets.
* **Key References:**
  - [1] Govt. of India (2023). 'The Bharatiya Nyaya Sanhita, 2023 (Act No. 45 of 2023)'.
  - [2] Lewis et al. (2020). 'Retrieval-Augmented Generation for NLP Tasks'. NeurIPS.
  - [3] Chalkidis et al. (2020). 'LEGAL-BERT: Pre-trained Transformers for Law'. EMNLP.
  - [4] National Legal Services Authority (NALSA) Guidelines & Article 39A of the Indian Constitution.
* **Acknowledgment:**
  Coordinator: Padmavathi H G | HOD: Dr. K Ananthapadmanabha  
  Thank you! Open for Viva Defense & Evaluation.

### Viva Voce & Presentation Script
> *"To conclude, LegalSaathi AI demonstrates that AI can be deployed responsibly and sovereignly—combining deterministic statutory grounding with offline privacy to solve a pressing national challenge.  
> Our future roadmap includes developing an IVR voice gateway for rural feature phone users, automated regional drafting of consumer complaints, and running quantized 3B models directly on mobile devices.  
> We express our sincere thanks to our Project Coordinator Prof. Padmavathi H G, our HOD Dr. K Ananthapadmanabha, and our department faculty for their guidance.  
> Thank you. We are now ready for your questions and our live system demonstration."*
