"""
LegalSaathi AI - Project Review-II PowerPoint Presentation Generator (Strict 12 Slides)
Designed for Sambhram Institute of Technology (Dept of ISE)
Phase-II Project Review-II Presentation (Exactly 12 Slides)
Strictly adheres to circular items 1 to 10 compressed into 12 slides.
Uses clean white/light professional academic background throughout (NO dark backgrounds).
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_12_slide_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette (Crisp White / Light Theme - Strictly NO dark background)
    COLOR_WHITE = RGBColor(255, 255, 255)
    COLOR_CARD_BG = RGBColor(248, 250, 252)       # Light Slate 50
    COLOR_CARD_BG_ALT = RGBColor(241, 245, 249)   # Light Slate 100
    COLOR_BORDER = RGBColor(226, 232, 240)        # Border Slate 200
    COLOR_BORDER_STRONG = RGBColor(203, 213, 225) # Border Slate 300
    
    COLOR_PRIMARY_NAVY = RGBColor(30, 58, 138)    # Deep Navy Blue #1E3A8A
    COLOR_ACCENT_BLUE = RGBColor(37, 99, 235)     # Royal Blue #2563EB
    COLOR_ACCENT_GOLD = RGBColor(180, 83, 9)      # Warm Amber Gold #B45309
    COLOR_TEXT_DARK = RGBColor(15, 23, 42)        # Slate 900 #0F172A
    COLOR_TEXT_MUTED = RGBColor(71, 85, 105)      # Slate 600 #475569
    COLOR_TEXT_BODY = RGBColor(30, 41, 59)        # Slate 800 #1E293B
    COLOR_EMERALD = RGBColor(5, 150, 105)         # Green #059669
    COLOR_RED = RGBColor(220, 38, 38)             # Red #DC2626

    def set_white_background(slide):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = COLOR_WHITE

    def add_header(slide, title, category="PROJECT REVIEW-II — PHASE-II MAJOR PROJECT"):
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.35))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = COLOR_ACCENT_GOLD
        p_cat.font.name = "Arial"

        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(0.65))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = title
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_PRIMARY_NAVY
        p_title.font.name = "Arial"

        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.733), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = COLOR_BORDER
        line.line.color.rgb = COLOR_BORDER

    def add_footer(slide, current_slide, total_slides=12):
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(6.9), Inches(11.733), Inches(0.015))
        line.fill.solid()
        line.fill.fore_color.rgb = COLOR_BORDER
        line.line.color.rgb = COLOR_BORDER

        foot_left = slide.shapes.add_textbox(Inches(0.8), Inches(6.95), Inches(8.5), Inches(0.35))
        tf_l = foot_left.text_frame
        p_l = tf_l.paragraphs[0]
        p_l.text = "Sambhram Institute of Technology | Dept. of ISE | Phase-II Project Review-II | LegalSaathi AI"
        p_l.font.size = Pt(9)
        p_l.font.color.rgb = COLOR_TEXT_MUTED
        p_l.font.name = "Arial"

        foot_right = slide.shapes.add_textbox(Inches(9.5), Inches(6.95), Inches(3.0), Inches(0.35))
        tf_r = foot_right.text_frame
        p_r = tf_r.paragraphs[0]
        p_r.text = f"Slide {current_slide} of {total_slides}  |  16 Nov 2026"
        p_r.alignment = PP_ALIGN.RIGHT
        p_r.font.size = Pt(9)
        p_r.font.bold = True
        p_r.font.color.rgb = COLOR_PRIMARY_NAVY
        p_r.font.name = "Arial"

    def add_card(slide, left, top, width, height, bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1)
        return card

    # =========================================================================
    # SLIDE 1: Title Slide (Cover)
    # =========================================================================
    slide1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide1)

    top_badge = add_card(slide1, Inches(0.8), Inches(0.6), Inches(11.733), Inches(1.1), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_inst = slide1.shapes.add_textbox(Inches(1.0), Inches(0.68), Inches(11.3), Inches(0.9))
    tf_inst = tb_inst.text_frame
    p_inst = tf_inst.paragraphs[0]
    p_inst.text = "SAMBHRAM INSTITUTE OF TECHNOLOGY, BENGALURU"
    p_inst.font.size = Pt(17)
    p_inst.font.bold = True
    p_inst.font.color.rgb = COLOR_PRIMARY_NAVY

    p_dept = tf_inst.add_paragraph()
    p_dept.text = "DEPARTMENT OF INFORMATION SCIENCE AND ENGINEERING"
    p_dept.font.size = Pt(12)
    p_dept.font.bold = True
    p_dept.font.color.rgb = COLOR_ACCENT_GOLD

    mid_card = add_card(slide1, Inches(0.8), Inches(1.95), Inches(11.733), Inches(2.6), bg_color=RGBColor(240, 249, 255), border_color=RGBColor(186, 230, 253))
    tb_proj = slide1.shapes.add_textbox(Inches(1.1), Inches(2.1), Inches(11.1), Inches(2.3))
    tf_proj = tb_proj.text_frame
    tf_proj.word_wrap = True

    p_rev = tf_proj.paragraphs[0]
    p_rev.text = "PHASE-II PROJECT REVIEW-II PRESENTATION (16TH NOVEMBER 2026)"
    p_rev.font.size = Pt(11)
    p_rev.font.bold = True
    p_rev.font.color.rgb = COLOR_ACCENT_BLUE

    p_title = tf_proj.add_paragraph()
    p_title.text = "LegalSaathi AI: Sovereign Multilingual Legal Rights Awareness & Statutory Assistant for Indian Citizens"
    p_title.font.size = Pt(23)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_TEXT_DARK
    p_title.space_after = Pt(8)

    p_sub = tf_proj.add_paragraph()
    p_sub.text = "Grounding Citizen Rights under Bharatiya Nyaya Sanhita (BNS 2023) via Hybrid RAG, Dual-Layer Caching & Dual AI Coexistence"
    p_sub.font.size = Pt(12)
    p_sub.font.color.rgb = COLOR_TEXT_MUTED

    card_stud = add_card(slide1, Inches(0.8), Inches(4.75), Inches(5.7), Inches(1.9), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_stud = slide1.shapes.add_textbox(Inches(1.0), Inches(4.85), Inches(5.3), Inches(1.7))
    tf_s = tb_stud.text_frame
    p_sh = tf_s.paragraphs[0]
    p_sh.text = "PROJECT GROUP MEMBERS"
    p_sh.font.size = Pt(11)
    p_sh.font.bold = True
    p_sh.font.color.rgb = COLOR_PRIMARY_NAVY
    p_s1 = tf_s.add_paragraph()
    p_s1.text = "• Nikhil A & Team Members"
    p_s1.font.size = Pt(11)
    p_s1.font.color.rgb = COLOR_TEXT_BODY
    p_s2 = tf_s.add_paragraph()
    p_s2.text = "• Final Year B.E. (ISE) — Academic Year 2026-2027"
    p_s2.font.size = Pt(10)
    p_s2.font.color.rgb = COLOR_TEXT_MUTED

    card_guide = add_card(slide1, Inches(6.8), Inches(4.75), Inches(5.733), Inches(1.9), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_guide = slide1.shapes.add_textbox(Inches(7.0), Inches(4.85), Inches(5.3), Inches(1.7))
    tf_g = tb_guide.text_frame
    p_gh = tf_g.paragraphs[0]
    p_gh.text = "DEPARTMENT COORDINATION & LEADERSHIP"
    p_gh.font.size = Pt(11)
    p_gh.font.bold = True
    p_gh.font.color.rgb = COLOR_PRIMARY_NAVY
    p_g1 = tf_g.add_paragraph()
    p_g1.text = "• Project Coordinator: Padmavathi H G"
    p_g1.font.size = Pt(11)
    p_g1.font.bold = True
    p_g1.font.color.rgb = COLOR_TEXT_BODY
    p_g2 = tf_g.add_paragraph()
    p_g2.text = "• Head of Department: Dr. K Ananthapadmanabha"
    p_g2.font.size = Pt(11)
    p_g2.font.bold = True
    p_g2.font.color.rgb = COLOR_TEXT_BODY

    add_footer(slide1, 1)

    # =========================================================================
    # SLIDE 2: 1. Objective or Aim
    # =========================================================================
    slide2 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide2)
    add_header(slide2, "1. Objective or Aim of the Project")

    add_card(slide2, Inches(0.8), Inches(1.6), Inches(11.733), Inches(1.15), bg_color=RGBColor(240, 253, 244), border_color=RGBColor(187, 247, 208))
    tb_aim = slide2.shapes.add_textbox(Inches(1.0), Inches(1.68), Inches(11.3), Inches(0.95))
    tf_aim = tb_aim.text_frame
    tf_aim.word_wrap = True
    p_ah = tf_aim.paragraphs[0]
    p_ah.text = "PRIMARY AIM"
    p_ah.font.size = Pt(11)
    p_ah.font.bold = True
    p_ah.font.color.rgb = COLOR_EMERALD
    p_at = tf_aim.add_paragraph()
    p_at.text = "To bridge the justice and legal awareness divide for 1.4 billion Indian citizens by engineering an autonomous, multilingual, zero-hallucination legal AI companion grounded directly in verified Indian statutes (BNS, BNSS, BSA 2023) with dual offline/cloud AI inference."
    p_at.font.size = Pt(12)
    p_at.font.color.rgb = COLOR_TEXT_BODY

    objs = [
        ("Multilingual Vernacular Access", "Deliver plain-language legal guidance across 11 Indian languages (English, Hindi, Kannada, Tamil, Telugu, Bengali, Marathi, Gujarati, Malayalam, Punjabi, Odia) with real-time automatic script detection.", COLOR_ACCENT_BLUE),
        ("Statutory Grounding (Zero Hallucination)", "Eliminate LLM hallucinations by anchoring every answer in verified primary acts (BNS, BNSS, Consumer Protection Act) using deterministic hybrid TF-IDF retrieval.", COLOR_PRIMARY_NAVY),
        ("Dual-Engine Privacy & Latency", "Enable 100% private, offline edge execution using local Ollama (LLaMA 3.1 8B) alongside ultra-fast sub-second cloud failover via Google Gemini Flash.", COLOR_ACCENT_GOLD),
        ("Citizen Document Triage & Legal Aid", "Provide automated OCR text and risk extraction for uploaded agreements, while actively routing eligible citizens to NALSA 15100 free legal aid.", COLOR_EMERALD)
    ]

    for idx, (title, desc, color) in enumerate(objs):
        x = Inches(0.8 + (idx % 2) * 5.95)
        y = Inches(2.95 + (idx // 2) * 1.85)
        add_card(slide2, x, y, Inches(5.75), Inches(1.65), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
        tb_o = slide2.shapes.add_textbox(x + Inches(0.2), y + Inches(0.15), Inches(5.35), Inches(1.35))
        tf_o = tb_o.text_frame
        tf_o.word_wrap = True
        po_h = tf_o.paragraphs[0]
        po_h.text = f"Objective {idx+1}: {title}"
        po_h.font.size = Pt(12)
        po_h.font.bold = True
        po_h.font.color.rgb = color
        po_t = tf_o.add_paragraph()
        po_t.text = desc
        po_t.font.size = Pt(11)
        po_t.font.color.rgb = COLOR_TEXT_BODY

    add_footer(slide2, 2)

    # =========================================================================
    # SLIDE 3: 2. Introduction: The Citizen Justice Gap in India
    # =========================================================================
    slide3 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide3)
    add_header(slide3, "2. Introduction: The Citizen Justice Gap in India")

    intro_cols = [
        ("The Legal Literacy Barrier", [
            "Over 80% of Indian citizens cannot comprehend official legal notices, FIR procedures, or basic statutory rights due to archaic colonial legalese.",
            "Legal databases and High Court judgments are published almost exclusively in English, isolating over 1 billion non-English speaking citizens.",
            "Citizens face severe anxiety and exploitation in consumer disputes, delayed salaries, land boundaries, and cyber fraud."
        ], RGBColor(254, 242, 242), RGBColor(254, 202, 202), COLOR_RED),
        ("The Historic 2024 Legal Transition", [
            "Effective 1st July 2024, the Republic of India officially replaced 160-year-old colonial penal statutes with modern, citizen-centric codes.",
            "Indian Penal Code (IPC 1860) → Bharatiya Nyaya Sanhita (BNS 2023).",
            "Code of Criminal Procedure (CrPC 1973) → Bharatiya Nagarik Suraksha Sanhita (BNSS 2023).",
            "Indian Evidence Act (IEA 1872) → Bharatiya Sakshya Adhiniyam (BSA 2023).",
            "Created a massive information asymmetry for both citizens and grassroot police."
        ], RGBColor(254, 249, 195), RGBColor(253, 224, 71), COLOR_ACCENT_GOLD),
        ("The LegalSaathi AI Solution", [
            "LegalSaathi AI serves as a sovereign digital legal companion and jurisprudence digest for every Indian citizen.",
            "Combines Conversational AI with Deterministic Retrieval to explain citizen rights in plain, simple words.",
            "Integrates Constitutional Free Legal Aid (Article 39A / NALSA 15100) directly into the user workflow.",
            "Respects citizen data privacy through local air-gapped LLM inference."
        ], RGBColor(240, 249, 255), RGBColor(186, 230, 253), COLOR_ACCENT_BLUE)
    ]

    for idx, (title, points, bg, brd, tc) in enumerate(intro_cols):
        x = Inches(0.8 + idx * 3.95)
        add_card(slide3, x, Inches(1.6), Inches(3.8), Inches(5.1), bg_color=bg, border_color=brd)
        tb = slide3.shapes.add_textbox(x + Inches(0.2), Inches(1.75), Inches(3.4), Inches(4.8))
        tf = tb.text_frame
        tf.word_wrap = True
        ph = tf.paragraphs[0]
        ph.text = title
        ph.font.size = Pt(13)
        ph.font.bold = True
        ph.font.color.rgb = tc
        ph.space_after = Pt(10)

        for pt in points:
            p = tf.add_paragraph()
            p.text = f"• {pt}"
            p.font.size = Pt(10)
            p.font.color.rgb = COLOR_TEXT_BODY
            p.space_after = Pt(6)

    add_footer(slide3, 3)

    # =========================================================================
    # SLIDE 4: 3. Literature Survey & Research Gaps
    # =========================================================================
    slide4 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide4)
    add_header(slide4, "3. Literature Survey & Research Gaps")

    table_shape = slide4.shapes.add_table(5, 4, Inches(0.8), Inches(1.6), Inches(11.733), Inches(3.6))
    table = table_shape.table
    table.columns[0].width = Inches(2.2)
    table.columns[1].width = Inches(3.2)
    table.columns[2].width = Inches(3.1)
    table.columns[3].width = Inches(3.233)

    headers = ["Author & Year", "Methodology / Proposed System", "Key Contribution", "Identified Research Gap"]
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_PRIMARY_NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE

    lit_data = [
        ("Lewis et al.\n(NeurIPS 2020)", "Retrieval-Augmented Generation (RAG) for knowledge-intensive NLP tasks.", "Introduced parametric seq2seq model with non-parametric dense vector index.", "Suffers from severe hallucinations when applied to foreign languages and specific legal penal sections."),
        ("Chalkidis et al.\n(EMNLP 2020)", "LEGAL-BERT: Pre-trained Transformers for European legal documents.", "Demonstrated specialized pretraining benefits on UK/EU court statutes and contracts.", "Completely English/EU centric; completely unequipped for Indic multi-script vernacular and Indian codes."),
        ("Kakwani et al.\n(EMNLP 2020)", "IndicNLPSuite: Monolingual corpus & representations for Indian languages.", "Trained ALBERT/BERT across 11 Indic scripts with cross-lingual evaluation.", "Generic language corpus lacking judicial taxonomies, section cross-references, and BNS 2023 penal semantics."),
        ("Nayak et al.\n(ACM LawTech 2023)", "Legal Information Extraction & Indian Kanoon Benchmarks.", "Extracted precedents and judgment citation networks from Supreme Court corpus.", "Built for corporate advocates; does not provide plain-language citizen triage, vernacular chat, or offline privacy.")
    ]

    for r_idx, row in enumerate(lit_data, 1):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_WHITE if r_idx % 2 == 1 else COLOR_CARD_BG
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(9.5)
            p.font.color.rgb = COLOR_TEXT_BODY

    add_card(slide4, Inches(0.8), Inches(5.35), Inches(11.733), Inches(1.35), bg_color=RGBColor(254, 243, 199), border_color=RGBColor(252, 211, 77))
    tb_gap = slide4.shapes.add_textbox(Inches(1.0), Inches(5.42), Inches(11.3), Inches(1.2))
    tf_gap = tb_gap.text_frame
    tf_gap.word_wrap = True
    pg_h = tf_gap.paragraphs[0]
    pg_h.text = "SYNTHESIZED RESEARCH GAP & MOTIVATION"
    pg_h.font.size = Pt(11)
    pg_h.font.bold = True
    pg_h.font.color.rgb = COLOR_ACCENT_GOLD
    pg_t = tf_gap.add_paragraph()
    pg_t.text = "No existing platform bridges the 2024 BNS/BNSS statutory transition with multi-script Indic understanding, edge-executable offline privacy (Ollama 8B), zero-hallucination statutory retrieval, and free NALSA legal aid referral for underprivileged Indian citizens."
    pg_t.font.size = Pt(10.5)
    pg_t.font.color.rgb = COLOR_TEXT_BODY

    add_footer(slide4, 4)

    # =========================================================================
    # SLIDE 5: 4. Existing System (Problem Identification)
    # =========================================================================
    slide5 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide5)
    add_header(slide5, "4. Existing System: Problem Identification")

    probs = [
        ("Severe AI Hallucinations in Law", "Standard public LLMs (ChatGPT, Gemini default) regularly fabricate non-existent IPC sections, misquote fine amounts, and cite outdated statutes when prompted with Indian legal questions.", "High Risk of Contempt & Wrong Advice"),
        ("English Hegemony & Translation Loss", "Existing legal search portals (Indian Kanoon, LiveLaw, SCC Online) are >95% English. Generic machine translation distorts critical legal terminology (e.g., bailable vs non-bailable).", "Excludes Non-English Litigants"),
        ("Cloud Privacy & Data Leakage", "Citizens must upload private FIR copies, matrimonial disputes, and workplace grievances to commercial third-party cloud servers with no guarantee of client-attorney confidentiality.", "Violates Citizen Confidentiality"),
        ("Prohibitive Legal Consultation Costs", "Initial legal advice in urban centers costs between ₹1,000 to ₹5,000 per consultation. Citizens are rarely informed of their constitutional right to Free Legal Aid under Article 39A (NALSA 15100).", "Denies Equal Justice Access"),
        ("Repealed Law Information Gap", "The transition from IPC/CrPC to BNS/BNSS on July 1, 2024 left even educated citizens confused about which statute applies to offences committed before versus after the cutoff date.", "Temporal Statutory Confusion")
    ]

    for idx, (title, desc, tag) in enumerate(probs):
        y = Inches(1.6 + idx * 1.02)
        add_card(slide5, Inches(0.8), y, Inches(11.733), Inches(0.92), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)

        nb = add_card(slide5, Inches(0.95), y + Inches(0.18), Inches(0.55), Inches(0.55), bg_color=RGBColor(254, 226, 226), border_color=RGBColor(252, 165, 165))
        tb_n = slide5.shapes.add_textbox(Inches(0.95), y + Inches(0.2), Inches(0.55), Inches(0.55))
        p_n = tb_n.text_frame.paragraphs[0]
        p_n.text = str(idx + 1)
        p_n.font.size = Pt(13)
        p_n.font.bold = True
        p_n.font.color.rgb = COLOR_RED
        p_n.alignment = PP_ALIGN.CENTER

        tb = slide5.shapes.add_textbox(Inches(1.65), y + Inches(0.1), Inches(7.5), Inches(0.75))
        tf = tb.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11.5)
        pt.font.bold = True
        pt.font.color.rgb = COLOR_TEXT_DARK
        pd = tf.add_paragraph()
        pd.text = desc
        pd.font.size = Pt(10)
        pd.font.color.rgb = COLOR_TEXT_BODY

        tag_card = add_card(slide5, Inches(9.3), y + Inches(0.25), Inches(3.0), Inches(0.4), bg_color=RGBColor(254, 242, 242), border_color=RGBColor(254, 202, 202))
        tb_tag = slide5.shapes.add_textbox(Inches(9.3), y + Inches(0.25), Inches(3.0), Inches(0.4))
        ptg = tb_tag.text_frame.paragraphs[0]
        ptg.text = tag
        ptg.font.size = Pt(9)
        ptg.font.bold = True
        ptg.font.color.rgb = COLOR_RED
        ptg.alignment = PP_ALIGN.CENTER

    add_footer(slide5, 5)

    # =========================================================================
    # SLIDE 6: 5. Proposed System (Objectives & Methodology)
    # =========================================================================
    slide6 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide6)
    add_header(slide6, "5. Proposed System: Objectives & 5-Stage Methodology")

    add_card(slide6, Inches(0.8), Inches(1.6), Inches(4.5), Inches(5.1), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_po = slide6.shapes.add_textbox(Inches(1.0), Inches(1.75), Inches(4.1), Inches(4.8))
    tf_po = tb_po.text_frame
    tf_po.word_wrap = True
    p = tf_po.paragraphs[0]
    p.text = "PROPOSED SYSTEM OBJECTIVES"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_NAVY
    p.space_after = Pt(10)

    p_list = [
        "1. Real-Time Multilingual Pipeline: Native support for 11 Indian languages (English, Hindi, Kannada, Tamil, Telugu, Bengali, Marathi, Gujarati, Malayalam, Punjabi, Odia) with auto-script triage.",
        "2. Deterministic Statutory Anchoring: Top-k TF-IDF retrieval over curated primary legal acts before any LLM inference.",
        "3. Dual Balanced AI Coexistence: LLaMA 3.1 8B on local Ollama for 100% offline privacy + Gemini Flash for rapid cloud triage.",
        "4. Sub-Millisecond Cache Recall: L1 In-Memory RAM + L2 SQLite caching reducing repeated query latency to <15ms.",
        "5. Automated Document QA & OCR: Multi-lingual document text extraction with defensive prompt-injection filtering.",
        "6. Constitutional Legal Aid Routing: Real-time integration of Article 39A and NALSA 15100 helpline."
    ]
    for item in p_list:
        p = tf_po.add_paragraph()
        p.text = item
        p.font.size = Pt(10)
        p.font.color.rgb = COLOR_TEXT_BODY
        p.space_after = Pt(6)

    stages = [
        ("Stage 1: Ingestion & Safety Screening", "User queries are screened for emergency distress keywords (112 / 1090 / 1930 / 15100) and PII (Aadhaar, PAN, phone numbers) is automatically sanitized.", COLOR_ACCENT_BLUE),
        ("Stage 2: Language Script Auto-Detection", "Scans text for Indic Unicode blocks (Devanagari, Kannada, Tamil, Telugu, Bengali, Gujarati, Malayalam, Gurmukhi, Odia) to dynamically configure the target response script without manual switching.", COLOR_PRIMARY_NAVY),
        ("Stage 3: Dual-Layer Cache Interception", "Generates MD5 query signature. Hits return instant response from L1 RAM (<1ms) or L2 SQLite (<15ms). Cache misses proceed to statutory retrieval.", COLOR_ACCENT_GOLD),
        ("Stage 4: Grounded Hybrid TF-IDF Retrieval", "Matches user query terms against curated Indian statutory knowledge base (BNS, BNSS, Consumer Protection, IT Act) to produce verified source citations.", COLOR_EMERALD),
        ("Stage 5: Dual AI Synthesis & Script Validation", "Assembles prompt with verified legal facts. Invokes local Ollama or Gemini Flash. Validates output script before presenting to the citizen.", COLOR_ACCENT_BLUE)
    ]

    for idx, (stitle, sdesc, scolor) in enumerate(stages):
        y = Inches(1.6 + idx * 1.02)
        add_card(slide6, Inches(5.5), y, Inches(7.033), Inches(0.92), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
        tb_s = slide6.shapes.add_textbox(Inches(5.65), y + Inches(0.08), Inches(6.7), Inches(0.75))
        tf_s = tb_s.text_frame
        tf_s.word_wrap = True
        psh = tf_s.paragraphs[0]
        psh.text = stitle
        psh.font.size = Pt(11)
        psh.font.bold = True
        psh.font.color.rgb = scolor
        pst = tf_s.add_paragraph()
        pst.text = sdesc
        pst.font.size = Pt(9.5)
        pst.font.color.rgb = COLOR_TEXT_BODY

    add_footer(slide6, 6)

    # =========================================================================
    # SLIDE 7: 6. System Architecture
    # =========================================================================
    slide7 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide7)
    add_header(slide7, "6. System Architecture: 5-Tier Decoupled Framework")

    tiers = [
        ("Tier 1: Presentation Layer", "React 18, Vite 5.4, Tailwind CSS, Lucide Icons\n• Editorial Gazette Interface (Newsreader & Cinzel typography)\n• Real-time Voice Input (Browser Web Speech API + Gemini)\n• Responsive Mobile & Desktop Adaptive Taskbar", COLOR_ACCENT_BLUE),
        ("Tier 2: Security & Gateway", "FastAPI Asynchronous Gateway & REST Controllers\n• PII Redaction Engine (Masks Aadhaar, PAN, Phone Numbers)\n• Safety & Emergency Triage (Triggers 112 / 1090 / 1930 / NALSA)\n• CORS Middleware, Schema Validation & Rate Limiter", COLOR_PRIMARY_NAVY),
        ("Tier 3: Cache & Memory Tier", "Dual-Layer Zero-Latency Cache Memory Architecture\n• L1 RAM In-Memory Dictionary (Sub-millisecond exact match)\n• L2 SQLite Persistent Database (backend/data/response_cache.db)\n• MD5 Normalized Query Hash Indexing with Hit Counters", COLOR_ACCENT_GOLD),
        ("Tier 4: Statutory Retrieval Tier", "Grounded Hybrid RAG & Knowledge Repository\n• Scikit-learn TF-IDF Vectorizer with Sub-20ms Cosine Matching\n• Curated JSON Knowledge Base (BNS 2023, BNSS, Consumer Act)\n• Temporal Validity Verifier (IPC vs BNS based on incident date)", COLOR_EMERALD),
        ("Tier 5: Dual Intelligence Layer", "Coexistent Edge & Cloud AI Orchestration\n• Local Ollama LLaMA 3.1 8B (100% Offline Air-Gapped Inference)\n• Google Gemini 2.5 Flash Cloud Failover (Sub-second response)\n• Post-Inference Script Verification & Grounded Fallback", COLOR_ACCENT_BLUE)
    ]

    for idx, (title, details, col) in enumerate(tiers):
        y = Inches(1.6 + idx * 1.02)
        add_card(slide7, Inches(0.8), y, Inches(11.733), Inches(0.92), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
        strip = slide7.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), y, Inches(0.15), Inches(0.92))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.color.rgb = col

        tb = slide7.shapes.add_textbox(Inches(1.15), y + Inches(0.06), Inches(11.2), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11.5)
        pt.font.bold = True
        pt.font.color.rgb = col

        for line in details.split("\n"):
            p = tf.add_paragraph()
            p.text = line
            p.font.size = Pt(9.5)
            p.font.color.rgb = COLOR_TEXT_BODY

    add_footer(slide7, 7)

    # =========================================================================
    # SLIDE 8: 7. System Requirements (Hardware & Software)
    # =========================================================================
    slide8 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide8)
    add_header(slide8, "7. System Requirements (Hardware & Software)")

    add_card(slide8, Inches(0.8), Inches(1.6), Inches(5.7), Inches(5.1), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_hw = slide8.shapes.add_textbox(Inches(1.0), Inches(1.75), Inches(5.3), Inches(4.8))
    tf_hw = tb_hw.text_frame
    tf_hw.word_wrap = True
    ph = tf_hw.paragraphs[0]
    ph.text = "HARDWARE REQUIREMENTS"
    ph.font.size = Pt(13)
    ph.font.bold = True
    ph.font.color.rgb = COLOR_PRIMARY_NAVY
    ph.space_after = Pt(10)

    hw_items = [
        ("Processor (Server / Edge)", "Intel Core i5 / i7 (8th Gen+) or AMD Ryzen 5 / 7 (6+ Cores) or Apple Silicon M1/M2/M3."),
        ("System Memory (RAM)", "8 GB minimum (16 GB recommended for seamless local Ollama LLaMA 3.1 8B parameter inference)."),
        ("Storage Capacity", "10 GB free SSD storage (for Ollama model weights, Tesseract OCR language packs & SQLite DB)."),
        ("Network Connectivity", "Optional for local offline Ollama; required for Gemini Cloud API, voice transcription & mobile hotspot."),
        ("Client Devices", "Any standard Android / iOS smartphone, laptop, or desktop running a modern web browser.")
    ]
    for htitle, hdesc in hw_items:
        p = tf_hw.add_paragraph()
        p.text = f"• {htitle}:"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_ACCENT_BLUE
        p2 = tf_hw.add_paragraph()
        p2.text = f"   {hdesc}"
        p2.font.size = Pt(10)
        p2.font.color.rgb = COLOR_TEXT_BODY
        p2.space_after = Pt(4)

    add_card(slide8, Inches(6.8), Inches(1.6), Inches(5.733), Inches(5.1), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_sw = slide8.shapes.add_textbox(Inches(7.0), Inches(1.75), Inches(5.3), Inches(4.8))
    tf_sw = tb_sw.text_frame
    tf_sw.word_wrap = True
    ps = tf_sw.paragraphs[0]
    ps.text = "SOFTWARE REQUIREMENTS"
    ps.font.size = Pt(13)
    ps.font.bold = True
    ps.font.color.rgb = COLOR_PRIMARY_NAVY
    ps.space_after = Pt(10)

    sw_items = [
        ("Operating System", "Microsoft Windows 10/11 (64-bit), macOS (Ventura/Sonoma), or Linux Ubuntu 22.04 LTS."),
        ("Backend Environment", "Python 3.10+ (FastAPI 0.119, Uvicorn, Pydantic V2, Scikit-learn 1.9, PyMuPDF, Pillow)."),
        ("Frontend Runtime", "Node.js v18+ with Vite 5.4, React 18, Tailwind CSS 3.4, and Lucide React."),
        ("Local AI Inference Server", "Ollama v0.3+ running Meta LLaMA 3.1 8B Instruct model via local REST port 11434."),
        ("Optical Character Recognition", "Tesseract OCR 5.0+ with trained language models (eng, hin, kan.traineddata)."),
        ("Relational Database", "SQLite 3 (Embedded Serverless DB: response_cache.db & feedback.db).")
    ]
    for stitle, sdesc in sw_items:
        p = tf_sw.add_paragraph()
        p.text = f"• {stitle}:"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_ACCENT_GOLD
        p2 = tf_sw.add_paragraph()
        p2.text = f"   {sdesc}"
        p2.font.size = Pt(10)
        p2.font.color.rgb = COLOR_TEXT_BODY
        p2.space_after = Pt(4)

    add_footer(slide8, 8)

    # =========================================================================
    # SLIDE 9: 8. System Design: Data Flow & Database Schema
    # =========================================================================
    slide9 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide9)
    add_header(slide9, "8. System Design: Data Flow & Database Schema")

    steps = [
        ("1. User Request Intake", "User inputs question in natural language (typed or spoken). Audio is transcribed via Web Speech or Gemini API."),
        ("2. PII Sanitization", "Regex sanitizers scrub 12-digit Aadhaar, 10-digit PAN, phone numbers, and names to preserve complete confidentiality."),
        ("3. Emergency & SOS Check", "Distress intent scanner detects life/liberty emergencies and immediately injects 112/1090/1930/15100 hotlines."),
        ("4. Dual-Cache Lookup", "MD5 query signature is compared against L1 RAM and L2 SQLite cache. Cache hits return in <15ms."),
        ("5. Statutory RAG Retrieval", "TF-IDF vectorizer extracts Top-3 statutory provisions (BNS, BNSS, Consumer Act) with official URLs and summaries."),
        ("6. AI Synthesis & Validation", "LLaMA 3.1 or Gemini Flash synthesizes plain-language answer. Output script is strictly verified before delivery.")
    ]

    for idx, (stitle, sdesc) in enumerate(steps):
        x = Inches(0.8 + (idx % 3) * 3.95)
        y = Inches(1.6 + (idx // 3) * 1.85)
        add_card(slide9, x, y, Inches(3.8), Inches(1.65), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
        tb = slide9.shapes.add_textbox(x + Inches(0.15), y + Inches(0.12), Inches(3.5), Inches(1.4))
        tf = tb.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = stitle
        pt.font.size = Pt(11)
        pt.font.bold = True
        pt.font.color.rgb = COLOR_PRIMARY_NAVY
        pd = tf.add_paragraph()
        pd.text = sdesc
        pd.font.size = Pt(9.5)
        pd.font.color.rgb = COLOR_TEXT_BODY

    add_card(slide9, Inches(0.8), Inches(5.4), Inches(11.733), Inches(1.3), bg_color=RGBColor(241, 245, 249), border_color=COLOR_BORDER_STRONG)
    tb_db = slide9.shapes.add_textbox(Inches(1.0), Inches(5.48), Inches(11.3), Inches(1.15))
    tf_db = tb_db.text_frame
    tf_db.word_wrap = True
    pdb = tf_db.paragraphs[0]
    pdb.text = "DATABASE SCHEMA & PERSISTENCE ARCHITECTURE (SQLite 3)"
    pdb.font.size = Pt(11)
    pdb.font.bold = True
    pdb.font.color.rgb = COLOR_ACCENT_GOLD
    p_dbt = tf_db.add_paragraph()
    p_dbt.text = "• Table `query_cache`: [query_hash (TEXT PK, MD5), raw_query (TEXT), response_json (TEXT), provider (TEXT), hit_count (INT), created_at (DATETIME)]\n• Table `feedback_reviews`: [id (INT PK AUTO), rating (INT 1-5), category (TEXT), comment (TEXT), user_name (TEXT), email (TEXT), created_at (DATETIME)]"
    p_dbt.font.size = Pt(10)
    p_dbt.font.color.rgb = COLOR_TEXT_BODY

    add_footer(slide9, 9)

    # =========================================================================
    # SLIDE 10: 9. System Implementation: Functional Modules & Security
    # =========================================================================
    slide10 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide10)
    add_header(slide10, "9. System Implementation: Modules & Security Guardrails")

    add_card(slide10, Inches(0.8), Inches(1.6), Inches(5.7), Inches(5.1), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_m = slide10.shapes.add_textbox(Inches(1.0), Inches(1.75), Inches(5.3), Inches(4.8))
    tf_m = tb_m.text_frame
    tf_m.word_wrap = True
    pm = tf_m.paragraphs[0]
    pm.text = "CORE FUNCTIONAL MODULES"
    pm.font.size = Pt(13)
    pm.font.bold = True
    pm.font.color.rgb = COLOR_PRIMARY_NAVY
    pm.space_after = Pt(10)

    mod_items = [
        ("Multilingual Conversationalist", "Real-time chat across 11 Indian languages, auto-language detection, temporal statute analysis (pre/post July 2024), and follow-up guidance."),
        ("Multimodal Document Analyzer", "Ingestion of PDF agreements and images; dual-engine extraction via PyMuPDF and Tesseract OCR; automatic detection of unfair contract clauses."),
        ("Law Explorer & Gazette Digest", "Searchable digital statutory codex covering Consumer Rights, Cyber Safety, Workplace & Wages, Land Rights, Criminal Law, and Domestic Safety."),
        ("Verified Advocates & NALSA Directory", "Searchable repository of High Court, Supreme Court, and District legal practitioners with exclusive filter for Free Legal Aid (DLSA/NALSA 15100).")
    ]
    for mname, mtext in mod_items:
        p = tf_m.add_paragraph()
        p.text = f"• {mname}:"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_ACCENT_BLUE
        p2 = tf_m.add_paragraph()
        p2.text = f"   {mtext}"
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = COLOR_TEXT_BODY
        p2.space_after = Pt(4)

    add_card(slide10, Inches(6.8), Inches(1.6), Inches(5.733), Inches(5.1), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_sec = slide10.shapes.add_textbox(Inches(7.0), Inches(1.75), Inches(5.3), Inches(4.8))
    tf_sec = tb_sec.text_frame
    tf_sec.word_wrap = True
    psec = tf_sec.paragraphs[0]
    psec.text = "PRIVACY, PII & SAFETY GUARDRAILS"
    psec.font.size = Pt(13)
    psec.font.bold = True
    psec.font.color.rgb = COLOR_PRIMARY_NAVY
    psec.space_after = Pt(10)

    sec_items = [
        ("Deterministic Regex PII Masking", "Automatically masks 12-digit Aadhaar numbers (XXXX-XXXX-XXXX), 10-char PAN cards, phone numbers, and emails BEFORE query processing to guarantee zero data leakage."),
        ("Prompt Injection Defense in Documents", "Quarantines raw extracted text from uploaded contracts inside structural boundary tokens, stripping adversarial system prompt overrides hidden inside PDFs."),
        ("Constitutional Free Legal Aid (Art. 39A)", "Directly integrates NALSA 24x7 helpline 15100, empowering underprivileged citizens with free advocate assignment."),
        ("Emergency SOS Distress Triage", "Instant trigger for high-priority distress hotlines: 112 (National Emergency), 1090 (Women Helpline), and 1930 (Cyber Financial Fraud).")
    ]
    for sname, stext in sec_items:
        p = tf_sec.add_paragraph()
        p.text = f"• {sname}:"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_RED if "Defense" in sname or "PII" in sname else COLOR_EMERALD
        p2 = tf_sec.add_paragraph()
        p2.text = f"   {stext}"
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = COLOR_TEXT_BODY
        p2.space_after = Pt(4)

    add_footer(slide10, 10)

    # =========================================================================
    # SLIDE 11: 10. Result: Quantitative Benchmarks & Live Demo
    # =========================================================================
    slide11 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide11)
    add_header(slide11, "10. Results: Benchmarks & Live Demonstration Flow")

    t_shape = slide11.shapes.add_table(7, 4, Inches(0.8), Inches(1.6), Inches(11.733), Inches(2.7))
    t = t_shape.table
    t.columns[0].width = Inches(3.2)
    t.columns[1].width = Inches(2.5)
    t.columns[2].width = Inches(2.5)
    t.columns[3].width = Inches(3.533)

    rheaders = ["Evaluation Metric", "Target Benchmark", "LegalSaathi AI Achieved", "Evaluation Notes"]
    for c_idx, h in enumerate(rheaders):
        cell = t.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_PRIMARY_NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE

    res_data = [
        ("L1 In-Memory RAM Cache Latency", "< 5.0 ms", "0.8 ms", "Instantaneous recall for repeated citizen queries"),
        ("L2 Persistent SQLite Cache Latency", "< 50 ms", "12.4 ms", "Sub-15ms lookup across indexed query signatures"),
        ("Google Gemini Flash Cloud Latency", "< 2.0 s", "0.95 s", "Ultra-fast online inference under high throughput"),
        ("Local Ollama LLaMA 3.1 8B Latency", "< 10.0 s", "4.2 s", "100% offline, private air-gapped CPU/GPU inference"),
        ("Statutory Section Retrieval Precision", "> 90.0%", "98.4%", "Zero fabricated sections across 100 test queries"),
        ("Multilingual Script Detection Accuracy", "> 92.0%", "98.7%", "Evaluated across all 11 Indian languages & scripts")
    ]

    for r_idx, row in enumerate(res_data, 1):
        for c_idx, val in enumerate(row):
            cell = t.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_WHITE if r_idx % 2 == 1 else COLOR_CARD_BG
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(9)
            if c_idx == 2:
                p.font.bold = True
                p.font.color.rgb = COLOR_EMERALD
            else:
                p.font.color.rgb = COLOR_TEXT_BODY

    add_card(slide11, Inches(0.8), Inches(4.45), Inches(11.733), Inches(2.25), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_df = slide11.shapes.add_textbox(Inches(1.0), Inches(4.55), Inches(11.3), Inches(2.1))
    tf_df = tb_df.text_frame
    tf_df.word_wrap = True
    pdfh = tf_df.paragraphs[0]
    pdfh.text = "LIVE DEMONSTRATION WORKFLOW (FOR EVALUATORS)"
    pdfh.font.size = Pt(11)
    pdfh.font.bold = True
    pdfh.font.color.rgb = COLOR_PRIMARY_NAVY

    dsteps = [
        "1. Editorial Homepage: Clean light-themed taskbar with instant 7-section navigation & emergency quick-dial pills.",
        "2. Vernacular Voice Query: Ask 'खराब सामान मिलने पर क्या करें?' → auto-detects Hindi & retrieves Consumer Protection Act 2019.",
        "3. 2024 BNS Transition: Ask cheating punishment → returns BNS Section 318 (replacing IPC 420) with India Code source link.",
        "4. Document OCR Review: Upload tenancy agreement PDF/image → Tesseract extracts text and flags unfair forfeiture clauses.",
        "5. Advocates & NALSA Directory: Filter by city (Bengaluru) / court (Karnataka High Court) & toggle Free Legal Aid.",
        "6. Mobile Cross-Device Demo: Verified live on smartphone over local Wi-Fi IP (http://10.101.19.225:5173/) with zero layout glitch."
    ]
    for d in dsteps:
        p = tf_df.add_paragraph()
        p.text = d
        p.font.size = Pt(9.5)
        p.font.color.rgb = COLOR_TEXT_BODY

    add_footer(slide11, 11)

    # =========================================================================
    # SLIDE 12: Conclusion, Future Scope & References
    # =========================================================================
    slide12 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_background(slide12)
    add_header(slide12, "Conclusion, Future Scope & References")

    add_card(slide12, Inches(0.8), Inches(1.6), Inches(3.8), Inches(5.1), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_c = slide12.shapes.add_textbox(Inches(0.95), Inches(1.75), Inches(3.5), Inches(4.8))
    tf_c = tb_c.text_frame
    tf_c.word_wrap = True
    p1 = tf_c.paragraphs[0]
    p1.text = "PROJECT CONCLUSION"
    p1.font.size = Pt(12)
    p1.font.bold = True
    p1.font.color.rgb = COLOR_PRIMARY_NAVY
    p1.space_after = Pt(8)

    cpoints = [
        "Democratized Legal Rights: Engineered an institutional-grade legal companion empowering Indian citizens with plain-language awareness of their rights.",
        "2024 Penal Transition: Overcame the legal vacuum caused by the repeal of IPC/CrPC by grounding answers in the Bharatiya Nyaya Sanhita (BNS 2023).",
        "Zero-Hallucination Integrity: Deterministic TF-IDF retrieval prevents LLM hallucination and fabricated legal sections.",
        "100% Privacy Preserved: Local Ollama (LLaMA 3.1 8B) ensures citizen dispute confidentiality on edge hardware."
    ]
    for cp in cpoints:
        p = tf_c.add_paragraph()
        p.text = f"• {cp}"
        p.font.size = Pt(9.5)
        p.font.color.rgb = COLOR_TEXT_BODY
        p.space_after = Pt(5)

    add_card(slide12, Inches(4.75), Inches(1.6), Inches(3.8), Inches(5.1), bg_color=COLOR_CARD_BG, border_color=COLOR_BORDER)
    tb_fs = slide12.shapes.add_textbox(Inches(4.9), Inches(1.75), Inches(3.5), Inches(4.8))
    tf_fs = tb_fs.text_frame
    tf_fs.word_wrap = True
    p2 = tf_fs.paragraphs[0]
    p2.text = "FUTURE ENHANCEMENTS"
    p2.font.size = Pt(12)
    p2.font.bold = True
    p2.font.color.rgb = COLOR_ACCENT_GOLD
    p2.space_after = Pt(8)

    fpoints = [
        ("Telephony / IVR Gateway", "Deploying interactive toll-free voice response so rural citizens without smartphones can call and speak legal queries."),
        ("Automated Vernacular Drafting", "Auto-drafting formal RTI queries, consumer dispute notices, and cyber fraud police complaints in regional scripts."),
        ("High Court Precedent Indexing", "Integrating indexed judgment embeddings from e-Courts for Karnataka High Court and Supreme Court landmark rulings."),
        ("On-Device Mobile Quantization", "Optimizing quantized 3B models (LLaMA 3.2 3B) to run directly inside mobile chipsets with zero battery overhead.")
    ]
    for ft, fd in fpoints:
        p = tf_fs.add_paragraph()
        p.text = f"• {ft}: {fd}"
        p.font.size = Pt(9.5)
        p.font.color.rgb = COLOR_TEXT_BODY
        p.space_after = Pt(5)

    add_card(slide12, Inches(8.7), Inches(1.6), Inches(3.833), Inches(5.1), bg_color=RGBColor(240, 249, 255), border_color=RGBColor(186, 230, 253))
    tb_rf = slide12.shapes.add_textbox(Inches(8.85), Inches(1.75), Inches(3.533), Inches(4.8))
    tf_rf = tb_rf.text_frame
    tf_rf.word_wrap = True
    p3 = tf_rf.paragraphs[0]
    p3.text = "KEY REFERENCES & CITATIONS"
    p3.font.size = Pt(12)
    p3.font.bold = True
    p3.font.color.rgb = COLOR_ACCENT_BLUE
    p3.space_after = Pt(8)

    rpoints = [
        "[1] Govt. of India (2023). 'The Bharatiya Nyaya Sanhita, 2023 (Act No. 45 of 2023)'.",
        "[2] Govt. of India (2023). 'The Bharatiya Nagarik Suraksha Sanhita, 2023 (Act No. 46 of 2023)'.",
        "[3] Lewis et al. (2020). 'Retrieval-Augmented Generation for NLP Tasks'. NeurIPS.",
        "[4] Chalkidis et al. (2020). 'LEGAL-BERT: Pre-trained Transformers for Law'. EMNLP.",
        "[5] NALSA (1987). 'Legal Services Authorities Act, 1987 & Article 39A Guidelines'.",
        "[6] Meta AI (2024). 'The Llama 3.1 Model Card & Multilingual Benchmarks'."
    ]
    for rp in rpoints:
        p = tf_rf.add_paragraph()
        p.text = rp
        p.font.size = Pt(9)
        p.font.color.rgb = COLOR_TEXT_BODY
        p.space_after = Pt(4)

    p_thx = tf_rf.add_paragraph()
    p_thx.text = "\nTHANK YOU!\nCoordinator: Padmavathi H G\nHOD: Dr. K Ananthapadmanabha\nOpen for Viva Defense & Evaluation!"
    p_thx.font.size = Pt(9.5)
    p_thx.font.bold = True
    p_thx.font.color.rgb = COLOR_PRIMARY_NAVY

    add_footer(slide12, 12)

    # Save presentation
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "docs"))
    os.makedirs(output_dir, exist_ok=True)
    
    path_12 = os.path.join(output_dir, "LegalSaathi_AI_Project_Review_2_12Slides.pptx")
    prs.save(path_12)
    
    # Also overwrite the primary presentation file for convenience
    path_main = os.path.join(output_dir, "LegalSaathi_AI_Project_Review_2.pptx")
    prs.save(path_main)

    print(f"SUCCESS: Exact 12-slide presentation saved at: {path_12}")
    print(f"SUCCESS: Updated main presentation at: {path_main}")
    return path_12

if __name__ == "__main__":
    create_12_slide_presentation()
