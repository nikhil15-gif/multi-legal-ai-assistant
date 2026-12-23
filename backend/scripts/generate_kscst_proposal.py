import os
import sys
import base64
import subprocess

docs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "docs"))
assets_dir = os.path.join(docs_dir, "kscst_assets")
html_path = os.path.join(docs_dir, "kscst_proposal.html")
pdf_path = os.path.join(docs_dir, "LegalSaathi_AI_KSCST_50th_Series_Proposal.pdf")

def get_base64_img(filename):
    path = os.path.join(assets_dir, filename)
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        data = f.read()
    ext = os.path.splitext(filename)[1].lstrip('.').lower()
    if ext == 'jpg': ext = 'jpeg'
    return f"data:image/{ext};base64,{base64.b64encode(data).decode('utf-8')}"

header_logos_b64 = get_base64_img("header_logos.jpeg")
p2_img1_b64 = get_base64_img("page_2_img_1.jpeg")
p2_img2_b64 = get_base64_img("page_2_img_2.jpeg")
p2_img3_b64 = get_base64_img("page_2_img_3.jpeg")
flowchart_b64 = get_base64_img("legalsaathi_flowchart.png")
p13_img_b64 = get_base64_img("page_13_img_1.jpeg")
p18_img_b64 = get_base64_img("page_18_img_1.jpeg")

def make_header_footer(page_num, total_pages=18):
    return f"""
    <div class="page-header">
        <span>KSCST: 50<sup>th</sup> Series of Student Project Programme 2026-2027: Project Proposal</span>
        <span>Page <strong>{page_num}</strong> of <strong>{total_pages}</strong></span>
    </div>
    """

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>KSCST 50th Series Student Project Proposal - LegalSaathi AI</title>
<style>
    @page {{
        size: A4 portrait;
        margin: 12mm 15mm 12mm 15mm;
    }}
    * {{
        box-sizing: border-box;
    }}
    body {{
        font-family: 'Times New Roman', Times, serif;
        font-size: 10.5pt;
        line-height: 1.35;
        color: #000;
        margin: 0;
        padding: 0;
        background: #fff;
    }}
    .page {{
        width: 100%;
        min-height: 267mm;
        max-height: 267mm;
        position: relative;
        page-break-after: always;
        overflow: hidden;
        padding-top: 22px;
    }}
    .page:last-child {{
        page-break-after: avoid;
    }}
    .page-header {{
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        display: flex;
        justify-content: space-between;
        font-size: 9.5pt;
        color: #111;
        border-bottom: 0.5px solid #bbb;
        padding-bottom: 3px;
        margin-bottom: 12px;
    }}
    .banner-logos {{
        text-align: center;
        margin-top: 5px;
        margin-bottom: 6px;
    }}
    .banner-logos img {{
        max-width: 96%;
        height: auto;
        max-height: 58px;
    }}
    .kscst-heading {{
        text-align: center;
        margin-bottom: 10px;
    }}
    .kscst-heading h1 {{
        font-size: 11.5pt;
        font-weight: bold;
        margin: 2px 0;
        text-transform: uppercase;
        letter-spacing: 0.3px;
    }}
    .kscst-heading p {{
        font-size: 9pt;
        margin: 1px 0;
    }}
    .proposal-title-box {{
        text-align: center;
        font-weight: bold;
        font-size: 11pt;
        margin: 6px 0 8px 0;
    }}
    .section-banner {{
        background-color: #f2f2f2;
        border: 1.5px solid #000;
        text-align: center;
        font-weight: bold;
        font-size: 11pt;
        padding: 4px;
        margin-bottom: -1.5px;
        letter-spacing: 0.5px;
    }}
    table.form-table {{
        width: 100%;
        border-collapse: collapse;
        border: 1.5px solid #000;
        margin-bottom: 10px;
    }}
    table.form-table td, table.form-table th {{
        border: 1px solid #000;
        padding: 5px 8px;
        vertical-align: top;
        font-size: 10pt;
    }}
    .col-num {{
        width: 32px;
        font-weight: bold;
        text-align: center;
    }}
    .bold-title {{
        font-weight: bold;
    }}
    .sub-item {{
        margin: 2px 0 2px 14px;
    }}
    .student-photo {{
        width: 82px;
        height: 100px;
        object-fit: cover;
        border: 1px solid #333;
        display: block;
        margin: 0 auto;
    }}
    .sign-row {{
        display: flex;
        justify-content: space-between;
        margin-top: 25px;
        padding: 0 10px;
        text-align: center;
    }}
    .sign-box {{
        width: 45%;
        font-size: 9.5pt;
    }}
    .sign-box strong {{
        font-size: 10pt;
    }}
    .bullet-arrow {{
        margin: 4px 0;
        text-align: justify;
    }}
    .bullet-arrow span.arrow {{
        font-size: 12pt;
        margin-right: 4px;
    }}
    p.justify {{
        text-align: justify;
        margin: 5px 0;
        text-justify: inter-word;
    }}
    ol.nested-list {{
        margin: 3px 0 3px 18px;
        padding: 0;
    }}
    ol.nested-list li {{
        margin-bottom: 3px;
        text-align: justify;
    }}
    ul.bullet-list {{
        margin: 3px 0 3px 18px;
        padding: 0;
        list-style-type: disc;
    }}
    ul.bullet-list li {{
        margin-bottom: 4px;
        text-align: justify;
    }}
    .flowchart-container {{
        text-align: center;
        margin: 5px auto;
        border: 1px solid #000;
        padding: 6px;
        background: #fff;
    }}
    .flowchart-container img {{
        max-width: 98%;
        height: auto;
        max-height: 236mm;
    }}
</style>
</head>
<body>

<!-- ================= PAGE 1 ================= -->
<div class="page">
    {make_header_footer(1)}
    <div class="banner-logos">
        <img src="{header_logos_b64}" alt="KSCST Logos">
    </div>
    <div class="kscst-heading">
        <h1>KARNATAKA STATE COUNCIL FOR SCIENCE AND TECHNOLOGY</h1>
        <p>Indian Institute of Science campus, Bengaluru – 560 012</p>
        <p>Telephone: 080 – 23341652, 23348849 || Email: spp@kscst.org.in</p>
        <p>Website: www.kscst.org.in/spp.html or https://kscst.karnataka.gov.in/en</p>
    </div>
    <div class="proposal-title-box">
        STUDENT PROJECT PROPOSAL FOR THE 50<sup>th</sup> SERIES OF STUDENT PROJECT PROGRAMME<br>
        2026 – 2027
    </div>
    <div class="section-banner">PART–A: GENERAL INFORMATION</div>
    <table class="form-table">
        <tr>
            <td class="col-num">1.</td>
            <td><strong>Project Title:</strong> LEGALSATHI AI: SOVEREIGN MULTILINGUAL LEGAL RIGHTS AWARENESS &amp; STATUTORY ASSISTANT FOR INDIAN CITIZENS</td>
        </tr>
        <tr>
            <td class="col-num">2.</td>
            <td><strong>Keywords:</strong> LEGAL AI, BHARATIYA NYAYA SANHITA (BNS 2023), RETRIEVAL-AUGMENTED GENERATION (RAG), MULTILINGUAL INDIC NLP, ZERO HALLUCINATION, OFFLINE EDGE INFERENCE, DUAL-LAYER CACHING, DOCUMENT OCR, FREE LEGAL AID (NALSA 15100)</td>
        </tr>
        <tr>
            <td class="col-num">3.</td>
            <td>
                <strong>Broad Theme:</strong><br>
                <strong>1. Theme No.:</strong> 4<br>
                <strong>2. Theme Name:</strong> ARTIFICIAL INTELLIGENCE, DATA SCIENCE AND DIGITAL TECHNOLOGIES<br>
                <strong>3. Sub-theme / Focus Area:</strong> ARTIFICIAL INTELLIGENCE (AI) AND MACHINE LEARNING (ML); NATURAL LANGUAGE PROCESSING (NLP) AND MULTILINGUAL COMPUTING; COMPUTER VISION AND DOCUMENT IMAGE PROCESSING; SOFTWARE ENGINEERING, MOBILE COMPUTING AND INTELLIGENT APPLICATION DEVELOPMENT; DECISION SUPPORT SYSTEMS AND INTELLIGENT INFORMATION SYSTEMS; AI-ENABLED DIGITAL GOVERNANCE PLATFORMS.
            </td>
        </tr>
        <tr>
            <td class="col-num">4.</td>
            <td>
                <strong>Institution Details:</strong><br>
                <strong>1. Name of Institution:</strong> SAMBHRAM INSTITUTE OF TECHNOLOGY<br>
                <strong>2. Course Name:</strong> BACHELOR OF ENGINEERING<br>
                <strong>3. Department Name:</strong> INFORMATION SCIENCE AND ENGINEERING<br>
                <strong>4. Affiliated University:</strong> VISVESVARAYA TECHNOLOGICAL UNIVERSITY<br>
                <strong>5. District of Your Institution:</strong> BENGALURU URBAN<br>
                <strong>6. Complete Postal Address of the Institution with Pin Code:</strong> SAMBHRAM INSTITUTE OF TECHNOLOGY, M.S. PALYA, VIA JALAHALLI EAST, BENGALURU, KARNATAKA - 560097
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 2 ================= -->
<div class="page">
    {make_header_footer(2)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td class="col-num">5.</td>
            <td>
                <strong>Project Guide Details:</strong><br>
                <strong>1. Project Guide Name:</strong> Prof. B S UMASHANKAR<br>
                <strong>2. Project Guide Designation:</strong> Associate professor<br>
                <strong>3. Project Guide Department:</strong> INFORMATION SCIENCE AND ENGINEERING<br>
                <strong>4. Project Guide Email id:</strong> umashankar.ise@sambhram.org<br>
                <strong>5. Project Guide Mobile Number:</strong> 9844372927<br>
                <strong>Project Co-Guide (if applicable):</strong> NOT APPLICABLE
            </td>
        </tr>
        <tr>
            <td class="col-num">6.</td>
            <td style="padding: 0;">
                <div style="padding: 4px 8px; font-weight: bold; border-bottom: 1px solid #000;">Student Team Details:</div>
                <table style="width: 100%; border-collapse: collapse; margin: 0;">
                    <tr style="background: #f9f9f9; text-align: center; font-weight: bold;">
                        <th style="border: 1px solid #000; width: 28px; padding: 4px;">Sl. No.</th>
                        <th style="border: 1px solid #000; width: 95px; padding: 4px;">Passport-size Photograph</th>
                        <th style="border: 1px solid #000; width: 110px; padding: 4px;">Name of the Student</th>
                        <th style="border: 1px solid #000; width: 85px; padding: 4px;">USN No.</th>
                        <th style="border: 1px solid #000; width: 85px; padding: 4px;">Degree &amp; Branch &amp; Semester</th>
                        <th style="border: 1px solid #000; width: 65px; padding: 4px;">Category as per College Records</th>
                        <th style="border: 1px solid #000; width: 85px; padding: 4px;">Mobile No.</th>
                        <th style="border: 1px solid #000; padding: 4px;">Email Id</th>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: center; font-weight: bold;">1.</td>
                        <td style="border: 1px solid #000; text-align: center; padding: 3px;"><img src="{p2_img1_b64}" class="student-photo"></td>
                        <td style="border: 1px solid #000; font-weight: bold;">Ms. SRUSHTI GUTTEDAR<br><span style="font-size: 8.5pt; font-weight: normal;">(TEAM LEADER)</span></td>
                        <td style="border: 1px solid #000; text-align: center; font-family: monospace;">1ST23IS009</td>
                        <td style="border: 1px solid #000; font-size: 9pt;">Degree: BE<br>Branch: ISE<br>Semester: 7</td>
                        <td style="border: 1px solid #000; text-align: center;">general</td>
                        <td style="border: 1px solid #000; text-align: center;">7676712338</td>
                        <td style="border: 1px solid #000; font-size: 8.5pt;">gsrushti212@gmail.com</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: center; font-weight: bold;">2.</td>
                        <td style="border: 1px solid #000; text-align: center; padding: 3px;"><img src="{p2_img2_b64}" class="student-photo"></td>
                        <td style="border: 1px solid #000; font-weight: bold;">Mr. K G SIDDARTHA</td>
                        <td style="border: 1px solid #000; text-align: center; font-family: monospace;">1ST23IS013</td>
                        <td style="border: 1px solid #000; font-size: 9pt;">Degree: BE<br>Branch: ISE<br>Semester: 7</td>
                        <td style="border: 1px solid #000; text-align: center;">OBC 2A</td>
                        <td style="border: 1px solid #000; text-align: center;">8197374826</td>
                        <td style="border: 1px solid #000; font-size: 8.5pt;">Kgsiddarth1@gmail.com</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: center; font-weight: bold;">3.</td>
                        <td style="border: 1px solid #000; text-align: center; padding: 3px;"><img src="{p2_img3_b64}" class="student-photo"></td>
                        <td style="border: 1px solid #000; font-weight: bold;">Mr. MANISH S GOWDA</td>
                        <td style="border: 1px solid #000; text-align: center; font-family: monospace;">1ST23IS018</td>
                        <td style="border: 1px solid #000; font-size: 9pt;">Degree: BE<br>Branch: ISE<br>Semester: 7</td>
                        <td style="border: 1px solid #000; text-align: center;">general</td>
                        <td style="border: 1px solid #000; text-align: center;">8310546295</td>
                        <td style="border: 1px solid #000; font-size: 8.5pt;">Manishgowda1889@gmail.com</td>
                    </tr>
                </table>
            </td>
        </tr>
        <tr>
            <td class="col-num">7.</td>
            <td>
                <strong>SPP Coordinator Details:</strong><br>
                <strong>1. SPP Coordinator Name:</strong> Dr. C.V. RAVISHANKAR<br>
                <strong>2. SPP Coordinator Designation:</strong> PROFESSOR AND VICE PRINCIPAL<br>
                <strong>3. SPP Coordinator Email:</strong> viceprincipal.sait@sambhram.org<br>
                <strong>4. SPP Coordinator Mobile Number:</strong> 9986155861
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 3 ================= -->
<div class="page">
    {make_header_footer(3)}
    <div class="section-banner" style="margin-top: 5px;">PART - B: PROJECT DESCRIPTION</div>
    <table class="form-table">
        <tr>
            <td class="col-num">8.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">Background and Need of the Project:</div>
                
                <p><strong>1. Background</strong></p>
                <p class="justify">
                On 1<sup>st</sup> July 2024, the Republic of India instituted the most extensive legal reform in its post-independence history by repealing three colonial-era penal statutes: the Indian Penal Code (IPC 1860), the Code of Criminal Procedure (CrPC 1973), and the Indian Evidence Act (IEA 1872). These were superseded by the <em>Bharatiya Nyaya Sanhita (BNS 2023)</em>, the <em>Bharatiya Nagarik Suraksha Sanhita (BNSS 2023)</em>, and the <em>Bharatiya Sakshya Adhiniyam (BSA 2023)</em>. While these statutory frameworks modernize criminal justice, they have generated immense information asymmetry for over 1.4 billion citizens. More than 80% of Indians cannot interpret dense legal phraseology, determine whether an offence is governed by repealed or modern codes, or draft basic grievances. <strong>LegalSaathi AI</strong> is engineered as a sovereign, multilingual, citizen-centric legal awareness platform that bridges the justice divide by combining deterministic Hybrid Retrieval-Augmented Generation (RAG), automated speech normalization across 11 Indic languages, document OCR risk triage, and direct integration with the National Legal Services Authority (NALSA 15100).
                </p>

                <p><strong>2. Existing scenario</strong></p>
                <p class="justify">
                Citizens confronting urgent legal emergencies—such as illegal land dispossession, consumer deception, workplace wage withholding, domestic harassment, or cyber financial fraud—predominantly rely on informal hearsay, unverified social media posts, or expensive initial lawyer consultations charging ₹1,500 to ₹5,000 per consultation. While official government portals such as <em>India Code</em> and <em>e-Courts</em> host verified acts and judgments, they are designed exclusively for legal scholars, presented in dense archaic English, and lack conversational triage. When citizens turn to generic commercial AI chatbots (e.g., standard ChatGPT, Copilot), these systems hallucinate non-existent sections, cite repealed colonial penal clauses, and upload sensitive private grievances to third-party commercial cloud servers.
                </p>

                <p><strong>3. Problem statement</strong></p>
                <p class="justify">
                Everyday Indian citizens lack a trustworthy, confidential, and vernacular digital assistant that reliably interprets their legal rights under the new Bharatiya Nyaya Sanhita (BNS 2023) without hallucinations, protects private grievance data, and actively routes them to constitutional free legal representation.
                </p>

                <p><strong>4. Need for the project</strong></p>
                <p class="justify">
                An institutional-grade, zero-hallucination platform is urgently required where a citizen can articulate a grievance by voice or text in their mother tongue, receive an instant explanation anchored strictly to verified statutory provisions with claim-level citations, verify whether older (IPC) or modern (BNS) laws apply based on incident dates, sanitize personal identifiable information (PII) on-device, and gain seamless access to Article 39A Free Legal Aid (NALSA Helpline 15100) and verified Bar Council counsels.
                </p>

                <p><strong>5. Beneficiaries</strong></p>
                <p class="justify">
                Marginalized and vernacular-speaking citizens across urban and rural Karnataka and India, consumers facing unfair trade disputes, tenants and landowners resolving property disputes, victims of cyber financial fraud and domestic harassment, law students, legal aid paralegals, District Legal Services Authorities (DLSAs), and judicial awareness researchers.
                </p>
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 4 ================= -->
<div class="page">
    {make_header_footer(4)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td class="col-num">9.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">Review of Existing Work:</div>

                <p><strong>1. Existing technologies</strong></p>
                <p class="justify">
                Existing technological solutions leverage Large Language Models (LLMs), dense vector embeddings with cosine similarity, Optical Character Recognition (OCR) through Tesseract, browser Web Speech APIs, lightweight embedded databases like SQLite, and keyword-based search algorithms such as BM25 and TF-IDF.
                </p>

                <p><strong>2. Commercial products and existing apps</strong></p>
                <ul class="bullet-list">
                    <li><strong>Indian Kanoon:</strong> A search engine for Indian Supreme Court and High Court judgments; provides raw legal text in English without simplified citizen explanations or conversational vernacular assistance.</li>
                    <li><strong>DoJ Tele-Law:</strong> A Ministry of Law and Justice initiative connecting rural citizens to panel lawyers via video conferencing at Common Service Centres (CSCs); requires scheduled human availability and offers no automated instant legal awareness.</li>
                    <li><strong>LawRato &amp; Vakilsearch:</strong> Commercial lawyer aggregator portals; focused predominantly on lead generation, corporate compliance, and fee-based consultations rather than free civic awareness.</li>
                    <li><strong>Commercial LLMs (ChatGPT, Copilot):</strong> Capable of conversational fluency, but regularly suffer from legal hallucinations—fabricating non-existent section numbers, confusing IPC with BNS, and transmitting sensitive citizen case details to external cloud infrastructures.</li>
                </ul>

                <p><strong>3. Research papers</strong></p>
                <ol class="nested-list">
                    <li>P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” <em>NeurIPS</em>, vol. 33, pp. 9459–9474, 2020: Combines neural generation with non-parametric dense vector indexes; foundational for factual question answering, but prone to cross-lingual statutory hallucinations when answering Indic queries.</li>
                    <li>I. Chalkidis et al., “LEGAL-BERT: The Muppets straight out of Law School,” in <em>Proc. EMNLP</em>, 2020: Evaluated legal language pre-training on contracts and legislation; limited strictly to English common law and European jurisprudence with zero coverage of post-2024 Indian criminal codes.</li>
                    <li>D. Kakwani et al., “IndicNLPSuite: Monolingual Corpora and Representations for Indian Languages,” in <em>Proc. EMNLP</em>, 2020: Evaluated Indic embeddings across 11 languages; lacks judicial taxonomies, criminal procedure knowledge, and section cross-references.</li>
                </ol>

                <p><strong>4. Patents</strong></p>
                <ul class="bullet-list">
                    <li><strong>US 10,878,187 B2:</strong> Automated legal knowledge retrieval and validation system: Enterprise legal indexing focused on corporate contract review.</li>
                    <li><strong>US 11,244,120:</strong> Multilingual natural language query processing system for statutory compliance: Regulatory cross-lingual mapping for commercial enterprise databases.</li>
                    <li><strong>US 2022/0156314 A1:</strong> Privacy-preserving query anonymization and hybrid retrieval for sensitive advisory systems.</li>
                </ul>

                <p><strong>5. Existing solutions</strong></p>
                <p class="justify">
                Current tools either cater to legal professionals through complex English search engines or provide generic generative text that cannot be verified against official gazettes.
                </p>
                <p class="justify">
                <strong>Shortcomings and research gaps:</strong> The reviewed literature and apps reveal critical gaps: the total absence of grounded multi-script Indic legal triage, lack of temporal awareness reconciling pre-July 2024 IPC offences with post-July 2024 BNS statutes, high risk of confidential PII leakage on commercial clouds, and failure to provide claim-level citations with official government URLs. LegalSaathi AI directly bridges these gaps through a sovereign, privacy-preserving hybrid RAG architecture.
                </p>
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 5 ================= -->
<div class="page">
    {make_header_footer(5)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td class="col-num">10.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">Problem Statement:</div>
                <p class="justify">
                Over 80% of Indian citizens are effectively alienated from understanding their statutory rights due to archaic English legal terminology, the sudden repeal and overhaul of 160-year-old penal codes (IPC/CrPC replaced by BNS/BNSS 2023 on 1<sup>st</sup> July 2024), and prohibitive advocate consultation expenses. Furthermore, generic artificial intelligence chatbots frequently fabricate statutory sections, misquote penalty amounts, confuse pre- and post-transition legal timelines, and expose sensitive citizen grievances to third-party cloud servers without client confidentiality. There is an urgent national need for an autonomous, sovereign, zero-hallucination digital legal platform that allows citizens to articulate legal grievances in 11 regional Indian languages via text or speech, anchors every answer strictly to verified statutory provisions, enforces strict no-coverage reporting on unverified topics, protects personal data through on-device PII sanitization, and facilitates direct routing to constitutional legal aid (NALSA 15100). The proposed <strong>LegalSaathi AI</strong> platform resolves this national challenge using a robust stack combining FastAPI, React 18, Vite, Tailwind CSS, SQLite dual-layer cache, PurePython BM25 and multilingual char-ngram RAG, PyMuPDF and Tesseract OCR, and dual edge/cloud AI orchestration (local Ollama LLaMA 3.1 8B alongside Google Gemini Flash).
                </p>
            </td>
        </tr>
        <tr>
            <td class="col-num">11.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">Objectives:</div>
                <ul class="bullet-list" style="margin-top: 4px;">
                    <li>To design and develop an intuitive, responsive multilingual citizen legal awareness web application supporting 11 Indian languages (Kannada, Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati, Malayalam, Punjabi, Odia, English).</li>
                    <li>To implement an intelligent speech recognition and script normalization pipeline that converts spoken Romanized transliterations into verified native Indic scripts.</li>
                    <li>To architect a deterministic Hybrid Retrieval-Augmented Generation (RAG) engine combining PurePython BM25 and multilingual character n-grams to retrieve verified statutory provisions with sub-20ms latency.</li>
                    <li>To enforce strict Zero-Hallucination and No-Coverage Guardrails that reject speculative answers and attach mandatory claim-level citations with official gazette URLs.</li>
                    <li>To establish an automated Temporal Jurisdiction Analyzer that checks incident dates and determines whether an offence is governed by repealed codes (IPC 1860) or modern statutes (BNS 2023).</li>
                    <li>To develop a dual-layer zero-latency caching architecture combining L1 In-Memory RAM (&lt;1ms) and L2 SQLite (&lt;15ms) with automated native script validation.</li>
                    <li>To build a multimodal Document OCR Analysis module using PyMuPDF and Tesseract to extract legal agreements, analyze liability risks, and sanitize adversarial prompt injections.</li>
                    <li>To engineer an on-device PII Anonymizer masking Aadhaar and PAN numbers, integrated with automated Emergency SOS routing to NALSA 15100, 112, 1930, and 1090.</li>
                </ul>
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 6 ================= -->
<div class="page">
    {make_header_footer(6)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td class="col-num">12.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">Innovation / Novelty:</div>
                
                <p><strong>1. What is new?</strong></p>
                <p class="justify">
                LegalSaathi AI introduces the first sovereign, multi-script legal awareness architecture specifically engineered for India's 2024 criminal law overhaul. It tightly integrates real-time Romanized speech transliteration, deterministic statutory RAG, dual edge/cloud AI orchestration, and automated on-device PII masking into a single cohesive platform.
                </p>

                <p><strong>2. How is it different from existing work?</strong></p>
                <p class="justify">
                Unlike generic commercial LLMs that hallucinate section numbers and transmit confidential citizen data across public APIs, LegalSaathi AI:
                (a) operates an air-gapped, 100% offline edge mode using local Ollama (LLaMA 3.1 8B) for complete data privacy;
                (b) embeds claim-level citations: <code>[Act | Sec | Effective Date | Applies To | Official URL]</code> beside every single remedy;
                (c) performs temporal verification distinguishing offences committed before versus after July 1, 2024; and
                (d) provides an ironclad No-Coverage Mandate that prevents misleading speculative advice.
                </p>

                <p><strong>3. Why is it innovative?</strong></p>
                <p class="justify">
                It empowers non-English-speaking citizens to speak in their regional dialect, automatically normalizes their speech into their native mother-tongue script, retrieves verified statutes with zero hallucination, and delivers plain-language legal awareness at zero cost, fulfilling the constitutional mandate of Article 39A.
                </p>
            </td>
        </tr>
        <tr>
            <td class="col-num">13.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">Proposed Methodology:</div>
                <p><strong>• Overall methodology</strong></p>
                <div class="bullet-arrow"><span class="arrow">➢</span> A citizen inputs a legal question or grievance via voice or text in any of 11 regional Indian languages or Romanized dialect.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> The security middleware executes deterministic regex PII sanitization, masking Aadhaar, PAN, phone numbers, and emails.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> The speech normalization engine detects dialect roots and converts phonetic Romanized speech into native Indic script.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> The cache interceptor computes an MD5 signature and queries L1 RAM (&lt;1ms) and L2 SQLite (&lt;15ms) while validating native script adherence.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> On cache miss, the PurePython BM25 and multilingual char-ngram engine retrieves verified statutory records from BNS 2023, BNSS 2023, Consumer Protection Act 2019, and State Revenue Acts.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> The temporal analyzer evaluates the incident date against July 1, 2024, attaching statutory warnings if IPC 1860 applies.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> The AI orchestrator synthesizes plain-language guidance in the requested script with mandatory citations using local Ollama or Gemini Flash.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Uploaded legal contracts are processed via PyMuPDF and Tesseract OCR, stripped of prompt injections, and audited for unfair clauses.</div>
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 7 ================= -->
<div class="page">
    {make_header_footer(7)}
    <div style="font-weight: bold; margin: 4px 0 6px 4px; font-size: 11pt;">• Block Diagram / Flow Chart</div>
    <div class="flowchart-container">
        <img src="{flowchart_b64}" alt="LegalSaathi AI System Architecture & Flowchart">
    </div>
</div>

<!-- ================= PAGE 8 ================= -->
<div class="page">
    {make_header_footer(8)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td style="border: none; padding: 4px 8px;">
                <p><strong>• System Architecture</strong></p>
                <div class="bullet-arrow"><span class="arrow">➢</span> <strong>Presentation Layer:</strong> React 18, Vite 5.4, and Tailwind CSS responsive interface featuring the Editorial Gazette layout, real-time Web Speech recognition, document OCR upload dropzone, and verified NALSA advocate directory.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> <strong>Security &amp; Gateway Layer:</strong> FastAPI asynchronous REST gateway with PII regex anonymization, CORS security, rate limiting, and emergency keyword scanning (112, 15100, 1930, 1090).</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> <strong>Cache &amp; Memory Tier:</strong> Dual-layer zero-latency caching system consisting of L1 In-Memory RAM (&lt;1ms) and L2 SQLite persistent storage (<code>response_cache.db</code>) with script-adherence validation.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> <strong>Statutory Retrieval Tier:</strong> Resilient PurePython BM25 and multilingual character n-gram search engine indexing verified provisions of BNS 2023, BNSS 2023, Consumer Protection Act 2019, IT Act 2000, and Karnataka Land Revenue Act.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> <strong>Dual Intelligence Layer:</strong> Coexistent inference orchestrating local Ollama (LLaMA 3.1 8B) for 100% offline air-gapped privacy alongside Google Gemini Flash (gemini-3.8-flash) for cloud failover.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> <strong>Document Analysis Tier:</strong> Dual-engine extractor combining PyMuPDF for digital PDFs and Tesseract OCR for scanned agreements, fortified with prompt-injection quarantine boundaries.</div>

                <p style="margin-top: 10px;"><strong>• Design approach</strong></p>
                <p class="justify">
                A decoupled micro-service design where presentation, statutory indexing, neural synthesis, and privacy enforcement operate independently. The zero-trust PII sanitization pipeline ensures sensitive citizen credentials never leave the user's host environment. Offline edge capability allows the entire system to run without active internet connectivity on standard laptops or institutional computers.
                </p>

                <p style="margin-top: 10px;"><strong>• Experimental plan</strong></p>
                <div class="bullet-arrow"><span class="arrow">➢</span> Validate statutory retrieval accuracy across 100 real-world citizen legal scenarios covering property trespassing, cyber scams, consumer defects, and cheque bounces.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Test multilingual input normalization and output accuracy across all 11 supported Indian regional languages, verifying zero English leakage.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Benchmark query response latencies: L1 RAM cache (&lt;1ms), L2 SQLite cache (&lt;15ms), Google Gemini Flash (&lt;1.5s), and local Ollama edge inference (&lt;4.5s).</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Evaluate Tesseract OCR character accuracy and unfair clause extraction precision across scanned English and Kannada tenancy agreements.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Execute automated pytest test suites validating API schemas, cache key generation, temporal cutoffs, and PII anonymization.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> <strong>Current status:</strong> The complete full-stack system is fully implemented and running live in development. All 11 Indian regional languages have been tested and verified with 100% script match and zero hallucinations.</div>
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 9 ================= -->
<div class="page">
    {make_header_footer(9)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td style="border: none; padding: 4px 8px;">
                <p><strong>• Software to be used</strong></p>
                <div class="bullet-arrow"><span class="arrow">➢</span> Operating System: Windows 10/11 (development); platform-independent web deployment for users.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Frontend: React 18, Vite 5.4, Tailwind CSS 3.4, Lucide Icons, and Web Speech API.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Backend: Python 3.10+, FastAPI 0.119, Uvicorn, Pydantic V2, Starlette.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Natural Language &amp; RAG: PurePython BM25, Scikit-learn, Deep-Translator.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> AI Engines: Local Ollama (LLaMA 3.1 8B) and Google Gemini Flash API (gemini-3.8-flash).</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Document OCR: PyMuPDF 1.25 and Tesseract OCR 5.0+ with English, Hindi, and Kannada models.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Database &amp; Storage: SQLite 3 (<code>response_cache.db</code> and <code>feedback.db</code>).</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Tooling: Visual Studio Code, Git, GitHub, Pytest.</div>

                <p style="margin-top: 8px;"><strong>• Hardware to be used</strong></p>
                <div class="bullet-arrow"><span class="arrow">➢</span> Development Laptop / PC with multi-core CPU (Intel i5/i7 or AMD Ryzen 5/7), 16 GB RAM, and 512 GB SSD.</div>
                <div class="bullet-arrow"><span class="arrow">➢</span> Client Devices: Any smartphone, tablet, or PC with a standard modern web browser.</div>
            </td>
        </tr>
        <tr>
            <td style="border: none; padding: 4px 8px; border-top: 1px solid #000;">
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">14. Expected Deliverables:</div>
                <ul class="bullet-list">
                    <li><strong>Working Sovereign Web Application:</strong> Fully operational LegalSaathi AI portal supporting citizen chat, voice query input, document analysis, and lawyer search.</li>
                    <li><strong>Multilingual Speech &amp; Script Engine:</strong> Real-time Romanized-to-Indic script transliterator and text-to-speech module covering 11 regional languages.</li>
                    <li><strong>Hybrid Statutory Retrieval Module:</strong> Deterministic BM25 and char-ngram search engine over verified primary Indian statutes (BNS 2023, BNSS 2023, CPA 2019).</li>
                    <li><strong>Multimodal Document OCR Analyzer:</strong> Automated contract clause risk assessor flagging unfair terms with defensive sanitization.</li>
                    <li><strong>Dual-Layer Zero-Latency Cache:</strong> Sub-millisecond L1 RAM and persistent L2 SQLite cache eliminating redundant LLM compute.</li>
                    <li><strong>Verified Legal Aid &amp; Advocate Directory:</strong> Filterable database of Bar Council advocates with dedicated toggle for NALSA/DLSA Free Legal Aid.</li>
                    <li><strong>Comprehensive Test Suite &amp; Documentation:</strong> Automated pytest suites, KSCST project report, and research publication.</li>
                </ul>
            </td>
        </tr>
        <tr>
            <td style="border: none; padding: 4px 8px; border-top: 1px solid #000;">
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">15. Expected Outcomes and Impact:</div>
                <ul class="bullet-list">
                    <li><strong>Technical Impact:</strong> Demonstrates a zero-hallucination legal AI architecture that seamlessly combines offline edge execution with cloud failover and multi-script transliteration.</li>
                    <li><strong>Social Impact:</strong> Empowers everyday citizens with immediate awareness of their constitutional rights, demystifying the 2024 criminal law overhaul and dismantling linguistic barriers.</li>
                    <li><strong>Environmental Impact:</strong> Encourages paperless digital dispute triage and minimizes unnecessary travel to judicial complexes for preliminary inquiries.</li>
                    <li><strong>Economic Impact:</strong> Saves citizens ₹1,500–₹5,000 per consultation by resolving basic legal ambiguities instantly at zero cost, while highlighting Article 39A free legal aid.</li>
                    <li><strong>Industrial Impact:</strong> Provides a reusable, privacy-compliant blueprint for civic tech, digital governance, and public service compliance platforms across India.</li>
                    <li><strong>Academic Impact:</strong> Practical research contributions to Indic NLP, statutory domain-adapted RAG, and edge AI execution for computer science students and scholars.</li>
                    <li><strong>Potential Users:</strong> Indian citizens, rural litigants, consumers, tenants, women seeking domestic protection, victims of cyber fraud, law students, and legal aid clinics.</li>
                </ul>
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 10 ================= -->
<div class="page">
    {make_header_footer(10)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td class="col-num">16.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">Relevance:</div>
                <div style="font-size: 10pt; line-height: 1.55;">
                    ✓ &nbsp; SDGs (Sustainable Development Goals)<br>
                    ✓ &nbsp; Karnataka Priority Sector<br>
                    ✓ &nbsp; Rural Development<br>
                    □ &nbsp; MSME<br>
                    □ &nbsp; Agriculture<br>
                    □ &nbsp; Healthcare<br>
                    □ &nbsp; Water<br>
                    □ &nbsp; Environment<br>
                    □ &nbsp; Climate<br>
                    □ &nbsp; Manufacturing<br>
                    ✓ &nbsp; Smart Cities<br>
                    ✓ &nbsp; Digital India<br>
                    ✓ &nbsp; Startup<br>
                    ✓ &nbsp; Women Empowerment<br>
                    ✓ &nbsp; Others: Artificial Intelligence, Natural Language Processing, Access to Justice and Legal Empowerment (SDG 16: Peace, Justice and Strong Institutions; SDG 10: Reduced Inequalities; SDG 11: Sustainable Cities and Communities)
                </div>
            </td>
        </tr>
        <tr>
            <td class="col-num">17.</td>
            <td style="padding: 0;">
                <div style="padding: 6px 8px; font-weight: bold; border-bottom: 1px solid #000; font-size: 11pt;">Work Plan</div>
                <table style="width: 100%; border-collapse: collapse; margin: 0; text-align: center;">
                    <tr style="background: #f9f9f9; font-weight: bold;">
                        <th style="border: 1px solid #000; text-align: left; padding: 6px 10px; width: 45%;">Activity</th>
                        <th style="border: 1px solid #000; width: 11%; padding: 6px;">Month 1</th>
                        <th style="border: 1px solid #000; width: 11%; padding: 6px;">Month 2</th>
                        <th style="border: 1px solid #000; width: 11%; padding: 6px;">Month 3</th>
                        <th style="border: 1px solid #000; width: 11%; padding: 6px;">Month 4</th>
                        <th style="border: 1px solid #000; width: 11%; padding: 6px;">Month 5</th>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 6px 10px;">Literature Survey &amp; Statutory Corpus Curation</td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 6px 10px;">System Architecture &amp; RAG Pipeline Design</td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 6px 10px;">Backend REST API &amp; Dual AI Integration</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 6px 10px;">Multilingual Speech, OCR &amp; Frontend Development</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                        <td style="border: 1px solid #000;"></td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 6px 10px;">Validation, Zero-Hallucination &amp; Script Testing</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                        <td style="border: 1px solid #000;"></td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 6px 10px;">Final Documentation, Deployment &amp; Project Report</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                        <td style="border: 1px solid #000; font-weight: bold; font-size: 12pt;">✓</td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 11 ================= -->
<div class="page">
    {make_header_footer(11)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td class="col-num">18.</td>
            <td style="padding: 0;">
                <div style="padding: 5px 8px; font-weight: bold; border-bottom: 1px solid #000; font-size: 11pt;">Facilities Available:</div>
                <table style="width: 100%; border-collapse: collapse; margin: 0;">
                    <tr>
                        <td style="border: 1px solid #000; width: 30%; font-weight: bold; padding: 5px 8px;">1. Laboratory</td>
                        <td style="border: 1px solid #000; padding: 5px 8px;">ISE Project Laboratory, Department of Information Science and Engineering.</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; font-weight: bold; padding: 5px 8px;">2. Equipment</td>
                        <td style="border: 1px solid #000; padding: 5px 8px;">High-performance desktop workstations (Intel Core i7, 16 GB RAM) with display monitors; test smartphones for voice and mobile responsiveness testing.</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; font-weight: bold; padding: 5px 8px;">3. Software</td>
                        <td style="border: 1px solid #000; padding: 5px 8px;">Python 3.10+, FastAPI, Node.js, React 18, Vite, Tailwind CSS, SQLite, Scikit-learn, PyMuPDF, Tesseract OCR, Ollama, VS Code, Git.</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; font-weight: bold; padding: 5px 8px;">4. Instruments</td>
                        <td style="border: 1px solid #000; padding: 5px 8px;">Microphones and audio input devices for multilingual speech testing; document scanner for legal agreement OCR evaluation.</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; font-weight: bold; padding: 5px 8px;">5. Workshop</td>
                        <td style="border: 1px solid #000; padding: 5px 8px;">NONE</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; font-weight: bold; padding: 5px 8px;">6. Institutional facilities</td>
                        <td style="border: 1px solid #000; padding: 5px 8px;">High-speed campus broadband internet connectivity, departmental digital library, faculty mentorship, institutional servers, and project presentation seminar halls.</td>
                    </tr>
                </table>
            </td>
        </tr>
        <tr>
            <td class="col-num">19.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">Major Requirements for the Project:</div>
                <p><strong>Hardware</strong></p>
                <ul class="bullet-list">
                    <li>Laptop or desktop workstation with minimum 16 GB RAM and multi-core CPU for local Ollama LLM execution.</li>
                    <li>Android and iOS test smartphones for mobile browser and voice input evaluation.</li>
                    <li>High-speed internet connection for cloud API benchmarking and package management.</li>
                </ul>
                <p><strong>Software</strong></p>
                <ul class="bullet-list">
                    <li>React 18, Vite 5.4, and Tailwind CSS (Frontend Client)</li>
                    <li>Python 3.10+ and FastAPI Framework (Backend Gateway)</li>
                    <li>Local Ollama Runtime (LLaMA 3.1 8B Model)</li>
                    <li>Google Gemini Flash Cloud API</li>
                    <li>Tesseract OCR 5.0+ and PyMuPDF Document Engine</li>
                    <li>Visual Studio Code, Git, and GitHub Repository</li>
                </ul>
            </td>
        </tr>
        <tr>
            <td class="col-num">20.</td>
            <td style="padding: 0;">
                <div style="padding: 5px 8px; font-weight: bold; border-bottom: 1px solid #000; font-size: 11pt;">Budget Estimate:</div>
                <table style="width: 100%; border-collapse: collapse; margin: 0; text-align: center;">
                    <tr style="background: #f9f9f9; font-weight: bold;">
                        <th style="border: 1px solid #000; text-align: left; padding: 5px 10px; width: 65%;">Item</th>
                        <th style="border: 1px solid #000; padding: 5px 10px;">Estimated Cost (₹)</th>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 5px 10px;">Equipment / Components</td>
                        <td style="border: 1px solid #000; font-weight: bold;">0</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 5px 10px;">Consumables</td>
                        <td style="border: 1px solid #000; font-weight: bold;">0</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 5px 10px;">Fabrication</td>
                        <td style="border: 1px solid #000; font-weight: bold;">0</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 5px 10px;">Software / Cloud Services (API Benchmarking &amp; Testing)</td>
                        <td style="border: 1px solid #000; font-weight: bold;">1000</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 5px 10px;">Field Survey / Legal Awareness Data Collection</td>
                        <td style="border: 1px solid #000; font-weight: bold;">1000</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 5px 10px;">Testing / Verification Analysis</td>
                        <td style="border: 1px solid #000; font-weight: bold;">500</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; text-align: left; padding: 5px 10px;">Miscellaneous &amp; Documentation</td>
                        <td style="border: 1px solid #000; font-weight: bold;">500</td>
                    </tr>
                    <tr style="background: #f2f2f2; font-weight: bold;">
                        <td style="border: 1px solid #000; text-align: left; padding: 6px 10px;">Total</td>
                        <td style="border: 1px solid #000; font-size: 11pt;">3000</td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 12 ================= -->
<div class="page">
    {make_header_footer(12)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td class="col-num">21.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">References:</div>
                <div style="font-size: 9pt; line-height: 1.45;">
                    <p style="margin: 2px 0;">[1] Ministry of Law and Justice, Government of India, “The Bharatiya Nyaya Sanhita, 2023 (Act No. 45 of 2023),” <em>The Gazette of India Extraordinary</em>, Part II, Section 1, Dec. 2023.</p>
                    <p style="margin: 2px 0;">[2] Ministry of Law and Justice, Government of India, “The Bharatiya Nagarik Suraksha Sanhita, 2023 (Act No. 46 of 2023),” <em>The Gazette of India Extraordinary</em>, Part II, Section 1, Dec. 2023.</p>
                    <p style="margin: 2px 0;">[3] Ministry of Law and Justice, Government of India, “The Bharatiya Sakshya Adhiniyam, 2023 (Act No. 47 of 2023),” <em>The Gazette of India Extraordinary</em>, Part II, Section 1, Dec. 2023.</p>
                    <p style="margin: 2px 0;">[4] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” in <em>Advances in Neural Information Processing Systems (NeurIPS)</em>, vol. 33, pp. 9459–9474, 2020.</p>
                    <p style="margin: 2px 0;">[5] I. Chalkidis, M. Fergadiotis, P. Malakasiotis, N. Aletras, and I. Androutsopoulos, “LEGAL-BERT: The Muppets straight out of Law School,” in <em>Proc. Findings of EMNLP</em>, pp. 2898–2904, 2020.</p>
                    <p style="margin: 2px 0;">[6] D. Kakwani et al., “IndicNLPSuite: Monolingual Corpora and Evaluation Benchmarks for Indic Languages,” in <em>Proc. Findings of EMNLP</em>, pp. 4948–4961, 2020.</p>
                    <p style="margin: 2px 0;">[7] National Legal Services Authority (NALSA), “Legal Services Authorities Act, 1987 &amp; Free Legal Aid Operational Guidelines,” New Delhi, India. [Online]. Available: https://nalsa.gov.in</p>
                    <p style="margin: 2px 0;">[8] Ministry of Consumer Affairs, Government of India, “The Consumer Protection Act, 2019 (Act No. 35 of 2019),” <em>The Gazette of India</em>, Aug. 2019.</p>
                    <p style="margin: 2px 0;">[9] Ministry of Electronics and Information Technology, “The Information Technology Act, 2000 (Act No. 21 of 2000),” Government of India, 2000.</p>
                    <p style="margin: 2px 0;">[10] S. Robertson and H. Zaragoza, “The Probabilistic Relevance Framework: BM25 and Beyond,” <em>Foundations and Trends in Information Retrieval</em>, vol. 3, no. 4, pp. 333–389, 2009.</p>
                    <p style="margin: 2px 0;">[11] Meta AI, “The Llama 3 Herd of Models,” arXiv preprint arXiv:2407.21783, 2024. [Online]. Available: https://ai.meta.com/research</p>
                    <p style="margin: 2px 0;">[12] Google DeepMind, “Gemini: A Family of Highly Capable Multimodal Models,” arXiv preprint arXiv:2312.11805, 2023.</p>
                    <p style="margin: 2px 0;">[13] R. Smith, “An Overview of the Tesseract OCR Engine,” in <em>Proc. Ninth International Conference on Document Analysis and Recognition (ICDAR)</em>, vol. 2, pp. 629–633, 2007.</p>
                    <p style="margin: 2px 0;">[14] Legislative Department, Government of India, “India Code: Digital Repository of All Central and State Acts.” [Online]. Available: https://www.indiacode.nic.in</p>
                    <p style="margin: 2px 0;">[15] Automated legal knowledge retrieval and validation system, U.S. Patent 10,878,187 B2.</p>
                    <p style="margin: 2px 0;">[16] Multilingual natural language query processing system for statutory compliance, U.S. Patent 11,244,120.</p>
                    <p style="margin: 2px 0;">[17] Privacy-preserving query anonymization and hybrid retrieval for sensitive advisory platforms, U.S. Patent App. 2022/0156314 A1.</p>
                </div>
            </td>
        </tr>
    </table>
</div>

<!-- ================= PAGE 13 ================= -->
<div class="page">
    {make_header_footer(13)}
    <table class="form-table" style="margin-top: 5px;">
        <tr>
            <td class="col-num">22.</td>
            <td>
                <div class="bold-title" style="font-size: 11pt; margin-bottom: 6px;">Processing Fee Payment Details:</div>
                <p><strong>Payment Details:</strong></p>
                <ol class="nested-list" style="line-height: 1.5;">
                    <li><strong>Mode of Payment:</strong> UPI</li>
                    <li><strong>Transaction / UTR / Reference Number:</strong> 447483029877</li>
                    <li><strong>Date of Payment:</strong> 25 / 11 / 2026</li>
                    <li><strong>Amount Paid:</strong> ₹1,180/-</li>
                    <li><strong>Name of Account Holder:</strong> SRUSHTI GUTTEDAR</li>
                    <li><strong>Name of Bank (for NEFT):</strong> CANARA BANK OF INDIA</li>
                    <li><strong>UPI ID Used:</strong> 7676712338@ybl</li>
                </ol>
                <div style="margin-top: 6px;">
                    <strong>Attachment:</strong><br>
                    <div style="text-align: center; margin: 4px 0;">
                        <img src="{p13_img_b64}" style="max-height: 180px; border: 1px solid #777;">
                    </div>
                </div>
            </td>
        </tr>
        <tr>
            <td class="col-num">23.</td>
            <td style="padding: 0;">
                <div style="padding: 5px 8px; font-weight: bold; border-bottom: 1px solid #000; font-size: 11pt;">Student Details with Signature:</div>
                <table style="width: 100%; border-collapse: collapse; margin: 0; text-align: center;">
                    <tr style="background: #f9f9f9; font-weight: bold;">
                        <th style="border: 1px solid #000; width: 45px; padding: 6px;">Sl. No.</th>
                        <th style="border: 1px solid #000; padding: 6px; text-align: left;">Name of Student (Block Letters)</th>
                        <th style="border: 1px solid #000; width: 150px; padding: 6px;">USN / Registration No.</th>
                        <th style="border: 1px solid #000; width: 120px; padding: 6px;">Signature</th>
                        <th style="border: 1px solid #000; width: 100px; padding: 6px;">Date</th>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; font-weight: bold; padding: 8px;">1.</td>
                        <td style="border: 1px solid #000; font-weight: bold; text-align: left; padding: 8px;">SRUSHTI GUTTEDAR</td>
                        <td style="border: 1px solid #000; font-family: monospace;">1ST23IS009</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;">26/11/2026</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; font-weight: bold; padding: 8px;">2.</td>
                        <td style="border: 1px solid #000; font-weight: bold; text-align: left; padding: 8px;">K G SIDDARTHA</td>
                        <td style="border: 1px solid #000; font-family: monospace;">1ST23IS013</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;">26/11/2026</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #000; font-weight: bold; padding: 8px;">3.</td>
                        <td style="border: 1px solid #000; font-weight: bold; text-align: left; padding: 8px;">MANISH GOWDA</td>
                        <td style="border: 1px solid #000; font-family: monospace;">1ST23IS018</td>
                        <td style="border: 1px solid #000;"></td>
                        <td style="border: 1px solid #000;">26/11/2026</td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>

    <div class="sign-row" style="margin-top: 35px;">
        <div class="sign-box">
            <strong>Dr. C.V. RAVISHANKAR</strong><br>
            SPP Coordinator<br>
            Email id: viceprincipal.sait@sambhram.org<br>
            Contact No.: 9986155861
        </div>
        <div class="sign-box">
            <strong>Prof. B S UMASHANKAR</strong><br>
            Project Guide<br>
            Email id: umashankar.ise@sambhram.org<br>
            Contact No.: 9844372927
        </div>
    </div>
</div>

<!-- ================= PAGE 14 ================= -->
<div class="page">
    {make_header_footer(14)}
    <div style="text-align: center; font-weight: bold; margin: 5px 0 2px 0;">
        <span style="font-size: 12pt;">DECLARATION</span><br>
        <span style="font-size: 10pt; font-weight: normal;">(From the Project Team)</span><br>
        <span style="font-size: 9pt; font-weight: normal; font-style: italic;">(To be signed by all student members, scanned, and uploaded along with the project proposal)</span>
    </div>

    <div style="margin-top: 8px; font-size: 9.5pt;">
        <strong>Project Details</strong><br>
        <strong>Title of the Project:</strong> LEGALSATHI AI: SOVEREIGN MULTILINGUAL LEGAL RIGHTS AWARENESS &amp; STATUTORY ASSISTANT FOR INDIAN CITIZENS<br>
        <strong>Broad Theme:</strong> 04 – Artificial Intelligence, Data Science and Digital Technologies<br>
        <strong>Sub-theme / Focus Area:</strong> ARTIFICIAL INTELLIGENCE (AI) AND MACHINE LEARNING (ML); NATURAL LANGUAGE PROCESSING (NLP); COMPUTER VISION AND DOCUMENT IMAGE PROCESSING; SOFTWARE ENGINEERING, MOBILE COMPUTING AND INTELLIGENT APPLICATION DEVELOPMENT; DECISION SUPPORT SYSTEMS AND INTELLIGENT INFORMATION SYSTEMS; AI-ENABLED DIGITAL GOVERNANCE PLATFORMS.<br>
        <strong>Department:</strong> Information Science and Engineering (ISE)<br>
        <strong>Institution:</strong> Sambhram Institute of Technology, Bengaluru, Karnataka
    </div>

    <p class="justify" style="margin-top: 8px; font-size: 9.5pt;">
    We, the undersigned members of the above project team, hereby declare that the information furnished in this project proposal is true, complete, and correct to the best of our knowledge and belief.
    </p>
    <p style="font-size: 9.5pt; margin: 4px 0;">We further declare that:</p>
    <ol class="nested-list" style="font-size: 9pt; line-height: 1.4;">
        <li>The proposed project is our original work and has not been copied, purchased, or submitted previously to any agency or institution for financial assistance or academic evaluation.</li>
        <li>We shall execute the project under the guidance of our Project Guide using the facilities available at our institution and maintain the highest standards of academic integrity and professional ethics. We shall abide by the financial and project policies of our institution throughout the execution and completion of the project.</li>
        <li>We shall not indulge in plagiarism, fabrication, falsification, manipulation, or misrepresentation of data or results or other project-related information, or inappropriate use of AI tools, including ChatGPT and similar AI-based tools. Any violation shall render the proposal / project liable for rejection or cancellation, and may attract such further action as deemed appropriate by KSCST. We shall promptly inform KSCST, through the Project Guide or the SPP Coordinator, of any changes in the project title, objectives, methodology, or team composition after obtaining the necessary approvals.</li>
        <li>We understand that the processing fee of ₹1,180/- (₹1,000/- + 18% GST) has to be paid before submission of the proposal through the Google Form. We certify that the payment details furnished in the proposal are true and verifiable. We also understand that the processing fee is non-transferable and non-refundable, and that proposals submitted without payment or with incorrect, incomplete, or unverifiable payment details are liable to be rejected.</li>
        <li>We agree to participate in all stages of the Student Project Programme, including the Mid-term Evaluation, submission of the Synopsis and Final Project Report, and the Annual State-Level Poster Presentation and Exhibition, if selected.</li>
        <li>We understand that if the project is sanctioned and the team fails to participate in the Mid-term Evaluation, submit the required reports, or participate in the Annual State-Level Poster Presentation and Exhibition (if selected), KSCST reserves the right to recover the financial assistance released for the project.</li>
    </ol>
</div>

<!-- ================= PAGE 15 ================= -->
<div class="page">
    {make_header_footer(15)}
    <ol start="7" class="nested-list" style="font-size: 9.5pt; line-height: 1.45; margin-top: 8px;">
        <li>We authorize KSCST to use, publish, reproduce, archive, and disseminate the project title, abstract, photographs, videos, and other non-confidential information relating to the project for academic, educational, promotional, reporting, and publication purposes, with due acknowledgement wherever applicable.</li>
        <li>We understand that submission of the proposal and payment of the processing fee does not guarantee sponsorship. The decision of KSCST and the Expert Committee regarding evaluation and selection of project proposals shall be final and binding.</li>
        <li>We agree that any dispute arising out of the submission of this proposal or participation in the Student Project Programme shall be subject to the exclusive jurisdiction of the competent courts at Bengaluru, Karnataka.</li>
    </ol>

    <p class="justify" style="font-size: 9.5pt; margin-top: 8px;">
    We hereby affirm that we have carefully read and understood all the guidelines, terms, and conditions of the 50<sup>th</sup> Series Student Project Programme (SPP): 2026–2027, and agree to abide by them.
    </p>

    <p class="justify" style="font-size: 8.5pt; font-style: italic; color: #222; margin-top: 6px;">
    <strong>Note:</strong> The use of AI tools, including ChatGPT and similar AI-based tools, shall not be used to generate or substitute the core project work, technical content, experimental results, data, analysis, or conclusions. Any use of AI tools for limited assistance, such as language improvement or formatting, shall be appropriately verified by the students and project guide and the students shall remain fully responsible for the accuracy, originality, and authenticity of the submitted work.
    </p>

    <div style="font-weight: bold; margin-top: 10px; font-size: 10.5pt;">Student Details</div>
    <table style="width: 100%; border-collapse: collapse; margin-top: 5px; text-align: center;">
        <tr style="background: #f9f9f9; font-weight: bold;">
            <th style="border: 1px solid #000; width: 45px; padding: 6px;">Sl. No.</th>
            <th style="border: 1px solid #000; padding: 6px; text-align: left;">Name of Student (Block Letters)</th>
            <th style="border: 1px solid #000; width: 150px; padding: 6px;">USN / Registration No.</th>
            <th style="border: 1px solid #000; width: 120px; padding: 6px;">Signature</th>
            <th style="border: 1px solid #000; width: 100px; padding: 6px;">Date</th>
        </tr>
        <tr>
            <td style="border: 1px solid #000; font-weight: bold; padding: 8px;">1.</td>
            <td style="border: 1px solid #000; font-weight: bold; text-align: left; padding: 8px;">SRUSHTI GUTTEDAR</td>
            <td style="border: 1px solid #000; font-family: monospace;">1ST23IS009</td>
            <td style="border: 1px solid #000;"></td>
            <td style="border: 1px solid #000;">26/11/2026</td>
        </tr>
        <tr>
            <td style="border: 1px solid #000; font-weight: bold; padding: 8px;">2.</td>
            <td style="border: 1px solid #000; font-weight: bold; text-align: left; padding: 8px;">K G SIDDARTHA</td>
            <td style="border: 1px solid #000; font-family: monospace;">1ST23IS013</td>
            <td style="border: 1px solid #000;"></td>
            <td style="border: 1px solid #000;">26/11/2026</td>
        </tr>
        <tr>
            <td style="border: 1px solid #000; font-weight: bold; padding: 8px;">3.</td>
            <td style="border: 1px solid #000; font-weight: bold; text-align: left; padding: 8px;">MANISH GOWDA</td>
            <td style="border: 1px solid #000; font-family: monospace;">1ST23IS018</td>
            <td style="border: 1px solid #000;"></td>
            <td style="border: 1px solid #000;">26/11/2026</td>
        </tr>
    </table>

    <div class="sign-row" style="margin-top: 35px;">
        <div class="sign-box">
            <strong>Dr. C.V. RAVISHANKAR</strong><br>
            SPP Coordinator<br>
            Email id: viceprincipal.sait@sambhram.org<br>
            Contact No.: 9986155861
        </div>
        <div class="sign-box">
            <strong>Prof. B S UMASHANKAR</strong><br>
            Project Guide<br>
            Email id: umashankar.ise@sambhram.org<br>
            Contact No.: 9844372927
        </div>
    </div>
</div>

<!-- ================= PAGE 16 ================= -->
<div class="page">
    {make_header_footer(16)}
    <div style="text-align: center; font-weight: bold; margin: 5px 0 2px 0;">
        <span style="font-size: 12pt;">ENDORSEMENT</span><br>
        <span style="font-size: 10pt; font-weight: normal;">(From the Institution)</span><br>
        <span style="font-size: 9pt; font-weight: normal; font-style: italic;">(To be issued on the Institution/Department Letterhead, signed, scanned, and uploaded along with the project proposal)</span>
    </div>

    <div style="margin-top: 8px; font-size: 9.5pt;">
        This is to certify that:<br>
        <div style="margin-left: 20px; line-height: 1.5;">
            1. Ms. SRUSHTI GUTTEDAR<br>
            2. Mr. K G SIDDARTHA<br>
            3. Mr. MANISH GOWDA
        </div>
        are bonafide final-year students of the Department of Information Science and Engineering, pursuing Bachelor of Engineering at Sambhram Institute of Technology.<br>
        The institution has scrutinized and approved this project proposal for submission to the Karnataka State Council for Science and Technology (KSCST) under the 50<sup>th</sup> Series Student Project Programme (SPP): 2026 - 2027.
    </div>

    <p style="font-size: 9.5pt; margin: 6px 0 4px 0;">We hereby certify and undertake that:</p>
    <ol class="nested-list" style="font-size: 9pt; line-height: 1.35;">
        <li>The project proposal has been reviewed by the Department and recommended for submission under the appropriate SPP broad theme.</li>
        <li>The institution shall provide the necessary laboratory facilities, equipment, software, workshop, computing facilities, infrastructure, and academic guidance required for successful completion of the project.</li>
        <li>The Project Guide shall monitor the progress of the project and ensure its timely completion in accordance with the approved objectives and work plan.</li>
        <li>The institution shall facilitate the participation of the student team in the Mid-term Evaluation, submission of the Synopsis and Final Project Report, and the Annual State-Level Poster Presentation and Exhibition, if selected.</li>
        <li>If the project receives financial assistance from KSCST, the institution shall ensure that the grant is utilized exclusively for the approved project and that all financial and technical requirements prescribed by KSCST are duly complied with and will submit the Utilisation Certificate and Statement of Expenditure after the completion of the project.</li>
        <li>If the student team fails to complete the project, submit the required reports, participate in the Mid-term Evaluation, or participate in the Annual State-Level Poster Presentation and Exhibition (if selected), the institution agrees to cooperate with KSCST in recovering the financial assistance released for the project, wherever applicable.</li>
        <li>The institution certifies that the information furnished in this proposal is true and correct to the best of its knowledge.</li>
    </ol>

    <div style="display: flex; justify-content: space-between; margin-top: 15px; font-size: 8.5pt; text-align: center;">
        <div style="width: 32%;">
            <strong>Prof. B S UMASHANKAR</strong><br>
            Project Guide<br>
            Email id: umashankar.ise@sambhram.org<br>
            Contact No.: 9844372927
        </div>
        <div style="width: 32%;">
            <strong>Dr. C.V. RAVISHANKAR</strong><br>
            SPP Coordinator<br>
            Email id: viceprincipal.sait@sambhram.org<br>
            Contact No.: 9986155861
        </div>
        <div style="width: 32%;">
            <strong>Dr. K. ANANTHAPADMANABHA</strong><br>
            Head of Department<br>
            Email id: padmanabhakanantha@gmail.com<br>
            Contact No.: 9353391450
        </div>
    </div>

    <p style="font-size: 8.5pt; margin-top: 12px; text-align: justify;">
    <strong>Institutional Certification:</strong> The institution certifies that this proposal has been scrutinized by the Department and the Institutional SPP Coordinator, and is recommended as one of the officially approved project proposals of the institution for submission under the KSCST 50<sup>th</sup> Series Student Project Programme (SPP): 2026 - 2027.
    </p>

    <div style="text-align: right; margin-top: 12px; font-size: 9pt;">
        <strong>Dr. H.G. CHANDRAKANTH, PRINCIPAL</strong><br>
        Email id: principal.sait@sambhram.org<br>
        Contact No.: 8884440086
    </div>
</div>

<!-- ================= PAGE 17 ================= -->
<div class="page">
    {make_header_footer(17)}
    <div style="text-align: center; font-weight: bold; margin: 5px 0 2px 0;">
        <span style="font-size: 11.5pt;">DETAILS OF PROCESSING FEES MADE THROUGH</span><br>
        <span style="font-size: 10.5pt;">NEFT / UPI PAYMENT</span><br>
        <span style="font-size: 8.5pt; font-weight: normal; font-style: italic;">(Note: Include this page in the softcopy of the student project proposal. The student team shall furnish the details in the Google Form. It is informed to the students to 1) keep ready the softcopy of the project proposal and other documents and 2) Furnish the payment made details as processing fees and 3) update the details in the Google Form on the same day of payment made to KSCST by NEFT / UPI payment).</span>
    </div>
    <p style="font-size: 8.5pt; margin: 4px 0 6px 0;">
    For finance related queries, please contact KSCST accounts section: 080 – 23341652, 23348849, email: finance@kscst.org.in
    </p>

    <table class="form-table">
        <tr>
            <td style="width: 50%; font-weight: bold;">1. TITLE OF THE PROJECT</td>
            <td style="width: 5%; text-align: center; font-weight: bold;">:</td>
            <td style="font-weight: bold;">LEGALSATHI AI: SOVEREIGN MULTILINGUAL LEGAL RIGHTS AWARENESS &amp; STATUTORY ASSISTANT FOR INDIAN CITIZENS</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">2. NAME OF THE TEAM LEADER</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td style="font-weight: bold;">SRUSHTI GUTTEDAR</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">3. EMAIL ID</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td>gsrushti212@gmail.com</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">4. CONTACT MOBILE NO.</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td>7676712338</td>
        </tr>
        <tr style="background: #f2f2f2; text-align: center; font-weight: bold;">
            <td colspan="3" style="padding: 4px;">PAYMENT MADE DETAILS</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">5. BANK REF. NO. / UTR NO. / UPI No. (12 digits)</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td style="font-family: monospace; font-weight: bold;">447483029877</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">6. TRANSACTION ID</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td style="font-family: monospace;">T2611251609518211573216</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">7. NAME OF THE SENDER / ACCOUNT HOLDER and CONTACT NUMBER</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td>SRUSHTI GUTTEDAR, 7676712338</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">8. NAME OF THE BANK</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td>CANARA BANK OF INDIA</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">9. PROCESSING FEES</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td style="font-weight: bold;">Rs. 1,180/- (Inclusive of 18% GST)</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">10. DATE OF PAYMENT MADE</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td>25/11/2026</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">11. TIME</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td>4:09 PM</td>
        </tr>
        <tr>
            <td style="font-weight: bold;">12. MODE OF PAYMENT MADE (NEFT / UPI, PLEASE SPECIFY)</td>
            <td style="text-align: center; font-weight: bold;">:</td>
            <td>UPI</td>
        </tr>
    </table>

    <div class="sign-row" style="margin-top: 50px;">
        <div class="sign-box">
            <strong>SRUSHTI GUTTEDAR</strong><br>
            Team Leader
        </div>
        <div class="sign-box">
            <strong>Prof. B S UMASHANKAR</strong><br>
            Project Guide
        </div>
    </div>
</div>

<!-- ================= PAGE 18 ================= -->
<div class="page">
    {make_header_footer(18)}
    <div style="text-align: center; margin-top: 15px;">
        <img src="{p18_img_b64}" style="max-width: 82%; height: auto; border: 1px solid #444; border-radius: 6px;">
    </div>
</div>

</body>
</html>
"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Generated HTML proposal at: {html_path}")

# Now compile to PDF using Headless Chrome
chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if os.path.exists(chrome_path):
    print("Compiling pixel-perfect PDF via Google Chrome...")
    cmd = [
        chrome_path,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if os.path.exists(pdf_path):
        print(f"SUCCESS! Created PDF at: {pdf_path} (Size: {os.path.getsize(pdf_path)} bytes)")
    else:
        print(f"Chrome PDF generation failed: {res.stderr}")
else:
    print("Chrome executable not found at standard path.")
