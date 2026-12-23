"""
LegalSaathi AI — Complete VTU 7th Semester Project Report Generator (.docx and .pdf)
Strictly reproduces the formatting, 24pt box border, typography, headers/footers,
blue table headers (#D9EAF7), chapter dividers, Roman/Arabic pagination, diagrams,
snapshots, and appendices of the Sambhram Institute of Technology VTU reference PDF.
Uses 2-pass Word COM export so TOC, List of Figures, and List of Tables reflect
100% exact rendered page numbers in both DOCX and PDF.
"""

import os
import re
import sys
import subprocess
import fitz  # PyMuPDF
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from report_docx_helpers import (
    set_run_font,
    configure_a4_section,
    set_page_number_format,
    clear_headers_footers,
    apply_roman_footer,
    apply_body_header_footer,
    add_p,
    add_rich_p,
    add_bullet,
    add_chapter_heading,
    add_h1,
    add_h2,
    add_styled_table,
    add_figure,
    add_chapter_divider,
    set_table_borders,
    set_cell_margins,
    set_row_cant_split,
)
from report_chapters_content import (
    PROJECT_META,
    ABSTRACT_PARAGRAPHS,
    CH1_BACKGROUND,
    CH1_PROBLEM,
    CH1_OBJECTIVES,
    CH1_SCOPE,
    CH2_RELATED,
    CH2_TECH_CONTEXT,
    CH2_GAP,
    FR_ROWS,
    NFR_ROWS,
    HW_ROWS,
    SW_ROWS,
    ARCH_COMP_ROWS,
    TRANSITION_RULES_ROWS,
    TECH_STACK_ROWS,
    DATA_MODEL_ROWS,
    LIVE_TEST_SAMPLE_ROWS,
    USE_CASE_ROWS,
    RESULTS_TABLE_ROWS,
    ACRONYMS_ROWS,
    REFERENCES_LIST,
)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
ASSETS_DIR = os.path.join(DOCS_DIR, "report_assets")
OUT_DOCX = os.path.join(DOCS_DIR, "LegalSaathi_AI_VTU_Project_Report.docx")
OUT_PDF = os.path.join(DOCS_DIR, "LegalSaathi_AI_VTU_Project_Report.pdf")
ROOT_DOCX = os.path.abspath(os.path.join(BASE_DIR, "..", "LegalSaathi_AI_VTU_Project_Report.docx"))
ROOT_PDF = os.path.abspath(os.path.join(BASE_DIR, "..", "LegalSaathi_AI_VTU_Project_Report.pdf"))


def asset(name):
    p = os.path.join(ASSETS_DIR, name)
    if not os.path.exists(p):
        raise FileNotFoundError(f"Missing report asset: {p}")
    return p


def add_toc_table(doc, front_entries, chapter_entries):
    """Build Table of Contents matching Reference Page 6 layout."""
    total_rows = 2 + len(front_entries) + 1 + len(chapter_entries)
    # 3 columns: Sl/Chapter No | Titles | Page No
    tbl = doc.add_table(rows=1 + len(front_entries) + 1 + len(chapter_entries), cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, mode="none")

    widths = [1.05, 4.38, 0.84]
    for j, w in enumerate(widths):
        tbl.columns[j].width = Inches(w)

    def fill_row(row_idx, c0, c1, c2, bold=False, indent=0.0, top_rule=False, bottom_rule=False):
        row = tbl.rows[row_idx]
        set_row_cant_split(row, is_header=False)
        for j, (txt, align) in enumerate([
            (c0, WD_ALIGN_PARAGRAPH.CENTER),
            (c1, WD_ALIGN_PARAGRAPH.LEFT),
            (c2, WD_ALIGN_PARAGRAPH.CENTER),
        ]):
            cell = row.cells[j]
            cell.width = Inches(widths[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=12, bottom=12, left=40, right=40)
            p = cell.paragraphs[0]
            p.alignment = align
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            if j == 1 and indent > 0:
                p.paragraph_format.left_indent = Inches(indent)
            r = p.add_run(str(txt))
            set_run_font(r, size=10.5, bold=bold)
            # Horizontal rules using XML on cell tcBorders
            if top_rule or bottom_rule:
                from docx.oxml import parse_xml
                from docx.oxml.ns import nsdecls, qn
                tcPr = cell._tc.get_or_add_tcPr()
                t_xml = '<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>' if top_rule else '<w:top w:val="none"/>'
                b_xml = '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>' if bottom_rule else '<w:bottom w:val="none"/>'
                tcBorders = parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>{t_xml}<w:left w:val="none"/>{b_xml}<w:right w:val="none"/></w:tcBorders>'
                )
                tcPr.append(tcBorders)

    r_idx = 0
    fill_row(r_idx, "Sl. No", "Titles", "Page No", bold=True, top_rule=True, bottom_rule=True)
    r_idx += 1
    for no, title, pg in front_entries:
        fill_row(r_idx, no, title, pg, bold=False)
        r_idx += 1

    fill_row(r_idx, "Chapter No", "Titles", "Page No", bold=True, top_rule=True, bottom_rule=True)
    r_idx += 1
    for ch_no, title, pg, is_bold, indent_in in chapter_entries:
        fill_row(r_idx, ch_no, title, pg, bold=is_bold, indent=indent_in)
        r_idx += 1


def add_list_table(doc, col0_title, rows_data):
    """Build List of Figures or List of Tables matching Reference Pages 7–9."""
    tbl = doc.add_table(rows=1 + len(rows_data), cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, mode="none")
    widths = [1.15, 4.28, 0.84]
    for j, w in enumerate(widths):
        tbl.columns[j].width = Inches(w)

    def set_row(row_idx, c0, c1, c2, is_hdr=False):
        row = tbl.rows[row_idx]
        set_row_cant_split(row, is_header=is_hdr)
        for j, (txt, align) in enumerate([
            (c0, WD_ALIGN_PARAGRAPH.LEFT),
            (c1, WD_ALIGN_PARAGRAPH.LEFT),
            (c2, WD_ALIGN_PARAGRAPH.CENTER),
        ]):
            cell = row.cells[j]
            cell.width = Inches(widths[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_margins(cell, top=55, bottom=55, left=40, right=40)
            p = cell.paragraphs[0]
            p.alignment = align
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.2
            r = p.add_run(str(txt))
            set_run_font(r, size=11, bold=is_hdr)
            if is_hdr:
                from docx.oxml import parse_xml
                from docx.oxml.ns import nsdecls
                tcPr = cell._tc.get_or_add_tcPr()
                tcPr.append(parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    '<w:top w:val="none"/><w:left w:val="none"/>'
                    '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                    '<w:right w:val="none"/></w:tcBorders>'
                ))

    set_row(0, col0_title, "Title", "Page No", is_hdr=True)
    for idx, (label, title, pg) in enumerate(rows_data, start=1):
        set_row(idx, label, title, pg, is_hdr=False)


def build_report(page_map=None):
    pm = page_map or {}
    def pg(key, default="1"):
        return str(pm.get(key, default))

    doc = Document()
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(12)

    # =========================================================================
    # SECTION 0: UNNUMBERED FRONT MATTER (COVER, CERTIFICATE, DECLARATION)
    # =========================================================================
    sec0 = doc.sections[0]
    configure_a4_section(sec0, diff_first=False)
    clear_headers_footers(sec0)

    # --- PAGE 1: COVER PAGE ---
    add_p(doc, "VISVESVARAYA TECHNOLOGICAL UNIVERSITY", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=3)
    add_p(doc, "“JNANA SANGAMA” BELAGAVI-590018, KARNATAKA", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=6)

    p_vtu = doc.add_paragraph()
    p_vtu.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_vtu.paragraph_format.space_after = Pt(6)
    p_vtu.add_run().add_picture(asset("ref_p1_img1.jpeg"), width=Inches(1.05))

    add_p(doc, "A PROJECT REPORT", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=2)
    add_p(doc, "on", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=4)
    add_p(doc, PROJECT_META["cover_name"], size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=3)
    add_p(doc, PROJECT_META["cover_subtitle"], size=14.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=6)
    add_p(doc, "Submitted in the partial fulfillment of the requirement of Seventh Semester\nfor the award of", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.15, space_after=5)
    add_p(doc, "Bachelor of Engineering", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=2)
    add_p(doc, "in", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=2)
    add_p(doc, "Information Science and Engineering", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=6)
    add_p(doc, "Submitted by", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=4)

    # Borderless 2-col table for centered 4 team members + USNs matching Page 1
    students = PROJECT_META["students"]
    t_stud = doc.add_table(rows=len(students), cols=2)
    t_stud.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_stud.autofit = False
    t_stud.columns[0].width = Inches(2.6)
    t_stud.columns[1].width = Inches(2.6)
    set_table_borders(t_stud, mode="none")
    for r_idx, (s_name, s_usn) in enumerate(students):
        for idx_s, txt_s in enumerate([s_name, s_usn]):
            c = t_stud.rows[r_idx].cells[idx_s]
            c.width = Inches(2.6)
            set_cell_margins(c, top=14, bottom=14, left=40, right=40)
            p = c.paragraphs[0]
            if len(students) == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if idx_s == 0 else WD_ALIGN_PARAGRAPH.RIGHT
                if idx_s == 0:
                    p.paragraph_format.left_indent = Inches(0.45)
                else:
                    p.paragraph_format.right_indent = Inches(0.45)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(txt_s)
            set_run_font(r, size=14 if len(students) == 1 else 13, bold=True)

    add_p(doc, "Under the guidance of", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.15, space_before=6, space_after=2)
    add_p(doc, PROJECT_META["guide_name"], size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=2)
    add_p(doc, PROJECT_META["guide_desig"], size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=4)
    add_p(doc, "DEPARTMENT OF INFORMATION SCIENCE AND ENGINEERING", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=6)

    p_logo1 = doc.add_paragraph()
    p_logo1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo1.paragraph_format.space_after = Pt(4)
    p_logo1.add_run().add_picture(asset("ref_p1_img2.jpeg"), width=Inches(4.75))

    add_p(doc, "M S Palya, Vidyaranyapur Bengaluru-560097", size=12.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=3)
    add_p(doc, PROJECT_META["year"], size=13.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=0)

    # --- PAGE 2: CERTIFICATE ---
    doc.add_page_break()
    p_logo2 = doc.add_paragraph()
    p_logo2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo2.paragraph_format.space_after = Pt(3)
    p_logo2.add_run().add_picture(asset("ref_p2_img1.jpeg"), width=Inches(4.75))

    add_p(doc, "M S Palya, Vidyaranyapur Bengaluru-560097", size=12.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=3)
    add_p(doc, "DEPARTMENT OF INFORMATION SCIENCE AND ENGINEERING", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=6)
    add_p(doc, "CERTIFICATE", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.12, space_after=8)

    add_rich_p(doc, [
        ("This is to certify that the project work entitled ", False, False, 13.5),
        (f"“{PROJECT_META['full_title']}”", True, False, 13.5),
        (" is a bonafide work carried out by", False, False, 13.5),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.35, space_after=8)

    t_cert_s = doc.add_table(rows=1 + len(students), cols=2)
    t_cert_s.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_cert_s.autofit = False
    t_cert_s.columns[0].width = Inches(2.6)
    t_cert_s.columns[1].width = Inches(2.6)
    set_table_borders(t_cert_s, mode="none")
    cert_rows = [("Name", "USN")] + students
    for rr, row_vals in enumerate(cert_rows):
        for cc, val in enumerate(row_vals):
            cell = t_cert_s.rows[rr].cells[cc]
            cell.width = Inches(2.6)
            set_cell_margins(cell, top=14, bottom=14, left=40, right=40)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            set_run_font(r, size=12, bold=True)

    add_rich_p(doc, [
        ("in partial fulfillment for the requirement of Seventh Semester, ", False, False, 13.5),
        ("Bachelor of Engineering in Information Science and Engineering of Visvesvaraya Technological University, Belagavi ", True, False, 13.5),
        (f"during the year {PROJECT_META['year']}. It is certified that all corrections and suggestions indicated for the internal assessment have been incorporated in the report. This project report has been approved as it satisfies the academic requirements in respect to the work prescribed for the Bachelor of Engineering degree.", False, False, 13.5),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.38, space_before=8, space_after=18)

    # 4-Column Signature Block matching reference Page 2
    t_sigs = doc.add_table(rows=1, cols=4)
    t_sigs.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_sigs.autofit = False
    for j in range(4):
        t_sigs.columns[j].width = Inches(1.5675)
    set_table_borders(t_sigs, mode="none")
    sig_blocks = [
        f".....................\nProject Guide\n{PROJECT_META['guide_name']}\nAssociate Professor\nDepartment of ISE\nSAIT, Bangalore-97",
        f".....................\nProject Coordinator\n{PROJECT_META['coordinator_name']}\nAssistant Professor\nDepartment of ISE\nSAIT, Bangalore-97",
        f".....................\nHead of Department\n{PROJECT_META['hod_name']}\nDepartment of ISE\nSAIT, Bangalore-97",
        f".....................\nPrincipal\n{PROJECT_META['principal_name']}\nSAIT, Bangalore-97",
    ]
    for j, block in enumerate(sig_blocks):
        cell = t_sigs.rows[0].cells[j]
        cell.width = Inches(1.5675)
        set_cell_margins(cell, top=20, bottom=20, left=20, right=20)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(0)
        lines = block.split("\n")
        for li, ltxt in enumerate(lines):
            if li > 0:
                p.add_run("\n")
            r = p.add_run(ltxt)
            set_run_font(r, size=9.5, bold=(li == 1))

    add_p(doc, "", size=10, space_after=8)
    t_exam = doc.add_table(rows=3, cols=2)
    t_exam.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_exam.autofit = False
    t_exam.columns[0].width = Inches(3.135)
    t_exam.columns[1].width = Inches(3.135)
    set_table_borders(t_exam, mode="none")
    for rr, (c0, c1) in enumerate([
        ("Name of the Examiners", "Signature with date"),
        ("1.  _________________________________", "____________________________"),
        ("2.  _________________________________", "____________________________"),
    ]):
        for cc, val in enumerate((c0, c1)):
            cell = t_exam.rows[rr].cells[cc]
            cell.width = Inches(3.135)
            set_cell_margins(cell, top=40, bottom=40, left=40, right=40)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if rr == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            set_run_font(r, size=11 if rr == 0 else 10, bold=(rr == 0))

    # --- PAGE 3: DECLARATION ---
    doc.add_page_break()
    p_logo3 = doc.add_paragraph()
    p_logo3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo3.paragraph_format.space_after = Pt(4)
    p_logo3.add_run().add_picture(asset("ref_p3_img1.jpeg"), width=Inches(4.75))

    add_p(doc, "M S Palya, Vidyaranyapur Bengaluru-560097", size=12.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.15, space_after=4)
    add_p(doc, "DEPARTMENT OF INFORMATION SCIENCE AND ENGINEERING", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.15, space_after=20)
    add_p(doc, "DECLARATION", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.15, space_after=14)

    is_group = len(students) > 1
    add_rich_p(doc, [
        ("We, the students of the 7" if is_group else "I, the student of the 7", False, False, 12),
        ("th", False, False, 9),
        (" semester, ", False, False, 12),
        ("DEPARTMENT OF INFORMATION SCIENCE AND ENGINEERING, SAMBHRAM INSTITUTE OF TECHNOLOGY", True, False, 12),
        (", hereby declare that the project titled ", False, False, 12),
        (f"“{PROJECT_META['full_title']}”", True, False, 12),
        (
            " has been carried out and submitted in partial fulfilment for the award of degree Bachelor of Engineering. We declare that this work is not carried out by any other students for the award of degree in any other branch."
            if is_group else
            " has been carried out and submitted in partial fulfilment for the award of degree Bachelor of Engineering. I declare that this work is not carried out by any other students for the award of degree in any other branch.",
            False, False, 12
        ),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.55, space_after=40 if is_group else 60)

    if is_group:
        decl_col_w = [0.65, 2.02, 1.55, 2.05]  # sum = 6.27 in
        t_decl = doc.add_table(rows=1 + len(students), cols=4)
        t_decl.alignment = WD_TABLE_ALIGNMENT.CENTER
        t_decl.autofit = False
        for j, w in enumerate(decl_col_w):
            t_decl.columns[j].width = Inches(w)
        set_table_borders(t_decl, mode="none")
        decl_rows = [("NO.", "Student Name", "USN", "Signature")] + [
            (f"{idx_d}.", s_name, s_usn, "____________________")
            for idx_d, (s_name, s_usn) in enumerate(students, start=1)
        ]
        for rr, row_vals in enumerate(decl_rows):
            for cc, val in enumerate(row_vals):
                cell = t_decl.rows[rr].cells[cc]
                cell.width = Inches(decl_col_w[cc])
                set_cell_margins(cell, top=55 if rr == 0 else 40, bottom=55 if rr == 0 else 40, left=30, right=30)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if cc in (0, 2, 3) else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                r = p.add_run(val)
                set_run_font(r, size=12, bold=(rr > 0 and cc == 2))
    else:
        t_decl = doc.add_table(rows=2, cols=3)
        t_decl.alignment = WD_TABLE_ALIGNMENT.CENTER
        t_decl.autofit = False
        for j in range(3):
            t_decl.columns[j].width = Inches(2.09)
        set_table_borders(t_decl, mode="none")
        for rr, row_vals in enumerate([
            ("Place: Bengaluru", "Student Name", "Signature"),
            ("Date:", PROJECT_META["student_name_mixed"], "____________________"),
        ]):
            for cc, val in enumerate(row_vals):
                cell = t_decl.rows[rr].cells[cc]
                cell.width = Inches(2.09)
                set_cell_margins(cell, top=80, bottom=80, left=40, right=40)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if cc > 0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(0)
                r = p.add_run(val)
                set_run_font(r, size=12, bold=(cc == 1 or (rr == 0 and cc == 2)))


    # =========================================================================
    # SECTION 1: ROMAN FRONT MATTER (i - vi)
    # =========================================================================
    sec_rom = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_rom, diff_first=False)
    set_page_number_format(sec_rom, fmt="lowerRoman", start=1)
    apply_roman_footer(sec_rom)

    # --- PAGE i: ABSTRACT ---
    add_p(doc, "ABSTRACT", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.15, space_after=8)
    for para in ABSTRACT_PARAGRAPHS:
        add_p(doc, para, size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.32, space_after=5)

    # --- PAGE ii: ACKNOWLEDGEMENT ---
    doc.add_page_break()
    add_p(doc, "ACKNOWLEDGEMENT", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.15, space_after=10)
    subj = "we" if is_group else "I"
    subj_cap = "We" if is_group else "I"
    add_p(
        doc,
        "The satisfaction and euphoria that accompanies the successful completion of any task "
        "would be incomplete without mentioning the people who made it possible. With deep "
        f"gratitude, {subj} acknowledge all those guidance and encouragement, which served as beacon of "
        f"light and crowned our efforts with success. {subj_cap} thank each one of them for their valuable support.",
        size=12, line_spacing=1.38 if not is_group else 1.32, space_after=8 if not is_group else 6
    )
    ack_entries = [
        (f"{subj_cap} express our sincere thanks to ", f"{PROJECT_META['chairman_name']}, Chairman, ", "Sambhram Institute of Technology, Bangalore, for providing necessary facilities and motivation to carry out project work successfully."),
        (f"{subj_cap} {'are' if is_group else 'am'} deeply grateful to ", f"{PROJECT_META['principal_name']}, Principal, ", "Sambhram Institute of Technology, Bangalore, for his guidance and administrative support, and for ensuring the availability of the facilities and resources required to complete this project successfully."),
        (f"{subj_cap} express our heartfelt gratitude and humble thanks to ", f"{PROJECT_META['hod_name']}, Head of Department, ISE, ", "Sambhram Institute of Technology, Bangalore, for the constant encouragement and help to carry out project work successfully."),
        (f"{subj_cap} would also like to express our humble thanks to Project guide ", f"{PROJECT_META['guide_name']}, ", "department of ISE, Bangalore for guiding and having facilitated us to complete our project work successfully."),
        (f"{subj_cap} take this opportunity to express our sincere gratitude to Project Coordinator ", f"{PROJECT_META['coordinator_name']}, Assistant Professor, Dept of ISE, ", "Sambhram Institute of Technology, Bangalore for encouraging us throughout the Project work."),
    ]
    for pre, b_mid, post in ack_entries:
        add_rich_p(doc, [(pre, False), (b_mid, True), (post, False)], line_spacing=1.38 if not is_group else 1.32, space_after=8 if not is_group else 6)

    add_p(
        doc,
        f"{subj_cap} would like to mention our special thanks to all the faculty members of Information "
        "Science and Engineering Department, Sambhram Institute of Technology, Bangalore for "
        f"their invaluable support and guidance. {subj_cap} finally thank our family and friends who have been "
        "encouraging us constantly and inspiring throughout the completion of our project.",
        size=12, line_spacing=1.38 if not is_group else 1.32, space_after=20 if not is_group else 14
    )
    if is_group:
        ack_w = [2.87, 2.00, 1.40]  # sum = 6.27 in
        t_ack = doc.add_table(rows=len(students), cols=3)
        t_ack.alignment = WD_TABLE_ALIGNMENT.CENTER
        t_ack.autofit = False
        for j, w in enumerate(ack_w):
            t_ack.columns[j].width = Inches(w)
        set_table_borders(t_ack, mode="none")
        for rr, (s_name, s_usn) in enumerate(students):
            for cc, val in enumerate(("", s_name, s_usn)):
                cell = t_ack.rows[rr].cells[cc]
                cell.width = Inches(ack_w[cc])
                set_cell_margins(cell, top=8, bottom=8, left=20, right=10)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if cc == 1 else WD_ALIGN_PARAGRAPH.RIGHT
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.15
                r = p.add_run(val)
                set_run_font(r, size=11.5, bold=(cc == 2))
    else:
        add_rich_p(
            doc,
            [(f"{students[0][0]}            {students[0][1]}", True, False, 12)],
            align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.2, space_after=0
        )

    # --- PAGE iii: TABLE OF CONTENTS ---
    doc.add_page_break()
    add_p(doc, "TABLE OF CONTENTS", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.15, space_after=6)
    front_toc = [
        ("1", "Abstract", pg("toc_abstract", "i")),
        ("2", "Acknowledgement", pg("toc_ack", "ii")),
        ("3", "Table of Contents", pg("toc_toc", "iii")),
        ("4", "List of Figures", pg("toc_lof", "iv")),
        ("5", "List of Tables", pg("toc_lot", "vi")),
    ]
    chapter_toc = [
        ("1", "Introduction", pg("ch1", "1"), True, 0.0),
        ("", "1.1 Background", pg("sec1_1", "1"), False, 0.20),
        ("", "1.2 Problem Statement", pg("sec1_2", "1"), False, 0.20),
        ("", "1.3 Objectives", pg("sec1_3", "2"), False, 0.20),
        ("", "1.4 Scope", pg("sec1_4", "2"), False, 0.20),
        ("", "1.5 Organization of the Report", pg("sec1_5", "3"), False, 0.20),
        ("2", "Literature Survey", pg("ch2", "4"), True, 0.0),
        ("", "2.1 Overview of Related Approaches", pg("sec2_1", "5"), False, 0.20),
        ("", "2.2 Technology Context", pg("sec2_2", "6"), False, 0.20),
        ("", "2.3 Identified Need and Gap", pg("sec2_3", "7"), False, 0.20),
        ("3", "System Analysis", pg("ch3", "8"), True, 0.0),
        ("", "3.1 Existing System and Disadvantages", pg("sec3_1", "9"), False, 0.20),
        ("", "3.2 Proposed System and Advantages", pg("sec3_2", "9"), False, 0.20),
        ("", "3.3 System Requirement Specifications", pg("sec3_3", "10"), False, 0.20),
        ("4", "Methodology", pg("ch4", "13"), True, 0.0),
        ("", "4.1 Proposed Methodology", pg("sec4_1", "14"), False, 0.20),
        ("", "4.2 System Architecture / Block Diagram Explanation", pg("sec4_2", "14"), False, 0.20),
        ("", "4.3 Algorithms and Design Approach", pg("sec4_3", "16"), False, 0.20),
        ("", "4.4 Security, Privacy and Validation Strategy", pg("sec4_4", "20"), False, 0.20),
        ("5", "System Design and Implementation", pg("ch5", "21"), True, 0.0),
        ("", "5.1 System Design", pg("sec5_1", "22"), False, 0.20),
        ("", "5.2 Module Description", pg("sec5_2", "23"), False, 0.20),
        ("", "5.3 Tools and Technologies Used", pg("sec5_3", "25"), False, 0.20),
        ("", "5.4 Implementation Details", pg("sec5_4", "26"), False, 0.20),
        ("", "5.5 Use-Case and UML Descriptions", pg("sec5_5", "28"), False, 0.20),
        ("6", "Results and Discussion", pg("ch6", "30"), True, 0.0),
        ("", "6.1 Experimental Setup", pg("sec6_1", "31"), False, 0.20),
        ("", "6.2 Results Obtained", pg("sec6_2", "31"), False, 0.20),
        ("", "6.3 Application Screenshots", pg("sec6_3", "33"), False, 0.20),
        ("", "6.4 Performance Evaluation and Discussion", pg("sec6_4", "38"), False, 0.20),
        ("", "6.5 System Limitations", pg("sec6_5", "39"), False, 0.20),
        ("", "Conclusion and Future Scope", pg("sec_conc", "40"), True, 0.0),
        ("", "References", pg("sec_ref", "42"), True, 0.0),
        ("", "Appendix A: Snapshots", pg("sec_appa", "44"), True, 0.0),
        ("", "Appendix B: Acronyms", pg("sec_appb", "46"), True, 0.0),
    ]
    add_toc_table(doc, front_toc, chapter_toc)

    # --- PAGES iv - v: LIST OF FIGURES ---
    doc.add_page_break()
    add_p(doc, "LIST OF FIGURES", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.2, space_after=10)
    lof_rows = [
        ("Figure 4.1", "High-level system architecture (logical representation)", pg("fig4_1", "15")),
        ("Figure 4.2", "Multilingual legal query and triage processing workflow", pg("fig4_2", "17")),
        ("Figure 4.3", "Query grounding, caching and script-validation state model", pg("fig4_3", "19")),
        ("Figure 5.1", "Logical component design of LegalSaathi AI", pg("fig5_1", "22")),
        ("Figure 5.2", "Citizen user and system capability use-case overview", pg("fig5_2", "28")),
        ("Figure 6.1", "Editorial Legal Gazette home screen and procedural workflow", pg("fig6_1", "33")),
        ("Figure 6.2", "Multilingual chat consultation screen with Case Context controls and Cache Hit badge", pg("fig6_2", "34")),
        ("Figure 6.3", "Grounded response displaying inline statutory citations and temporal check", pg("fig6_3", "34")),
        ("Figure 6.4", "Live retrieval comparison (TF-IDF vs Dense Semantic vs Hybrid + Domain Reranker)", pg("fig6_4", "35")),
        ("Figure 6.5", "Statute Provenance, Version & Effective Date Registry showing BNS 2023 transitions", pg("fig6_5", "35")),
        ("Figure 6.6", "Local in-memory document analyzer showing uploaded sample file and PII guarantee", pg("fig6_6", "36")),
        ("Figure 6.7", "Verified Advocates Directory filtered by Free Legal Aid (NALSA / DLSA 15100)", pg("fig6_7", "36")),
        ("Figure 6.8", "Multilingual language selector (11 scripts) and Dual Engine status panel", pg("fig6_8", "37")),
        ("Figure 6.9", "SQLite3 persistent database tables (response_cache, feedback_reviews, consultations)", pg("fig6_9", "37")),
        ("Figure A.1", "Close-up of Statute Explorer with category filters and effective dates", pg("figA_1", "44")),
        ("Figure A.2", "Close-up of sanitized residential lease agreement inspection preview", pg("figA_2", "44")),
        ("Figure A.3", "Close-up of Cache Memory analytics and SQLite Feedback submission panel", pg("figA_3", "45")),
        ("Figure A.4", "Close-up of Verified Advocate profile cards and consultation actions", pg("figA_4", "45")),
    ]
    add_list_table(doc, "Figure No", lof_rows)

    # --- PAGE vi: LIST OF TABLES ---
    doc.add_page_break()
    add_p(doc, "LIST OF TABLES", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.2, space_after=10)
    lot_rows = [
        ("Table 3.1", "Functional requirements", pg("tbl3_1", "10")),
        ("Table 3.2", "Non-functional requirements", pg("tbl3_2", "11")),
        ("Table 3.3", "Hardware requirements", pg("tbl3_3", "11")),
        ("Table 3.4", "Software requirements", pg("tbl3_4", "12")),
        ("Table 4.1", "Architecture components", pg("tbl4_1", "15")),
        ("Table 4.2", "Query lifecycle and guardrail transition rules", pg("tbl4_2", "18")),
        ("Table 5.1", "Technology stack", pg("tbl5_1", "25")),
        ("Table 5.2", "Logical data model", pg("tbl5_2", "26")),
        ("Table 5.3", "Observed live datastore and directory verification records", pg("tbl5_3", "27")),
        ("Table 5.4", "Use-case summary", pg("tbl5_4", "28")),
        ("Table 6.1", "Observed automated test and benchmark verification results", pg("tbl6_1", "32")),
        ("Table B.1", "Meaning and expansion of acronyms", pg("tblB_1", "46")),
    ]
    add_list_table(doc, "Table No", lot_rows)

    # =========================================================================
    # CHAPTER 1: INTRODUCTION
    # =========================================================================
    add_chapter_divider(doc, 1, "INTRODUCTION", restart_at_one=True)
    sec_ch1 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_ch1, diff_first=False)
    set_page_number_format(sec_ch1, fmt="decimal", start=1)
    apply_body_header_footer(sec_ch1, PROJECT_META["short_title"], "INTRODUCTION")

    add_chapter_heading(doc, 1, "INTRODUCTION")
    add_h1(doc, "1.1 Background")
    for p in CH1_BACKGROUND:
        add_p(doc, p)
    add_h1(doc, "1.2 Problem Statement")
    for p in CH1_PROBLEM:
        add_p(doc, p)
    add_h1(doc, "1.3 Objectives")
    for b in CH1_OBJECTIVES:
        add_bullet(doc, b)
    add_h1(doc, "1.4 Scope")
    for p in CH1_SCOPE:
        add_p(doc, p)
    add_h1(doc, "1.5 Organization of the Report")
    add_p(doc, "Chapter 1 introduces the project background, problem statement, objectives, and scope. Chapter 2 surveys multilingual legal NLP, RAG retrieval, and technology foundations. Chapter 3 analyzes existing gaps and specifies system requirements. Chapter 4 details the query workflow, architecture, hybrid ranking, temporal checks, and PII security. Chapter 5 presents modules, datastores, schemas, and UML use cases. Chapter 6 reports verified tests, benchmarks, screenshots, discussion, and limitations, followed by Conclusion, References, and Appendices A and B.")

    # =========================================================================
    # CHAPTER 2: LITERATURE SURVEY
    # =========================================================================
    add_chapter_divider(doc, 2, "LITERATURE SURVEY")
    sec_ch2 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_ch2, diff_first=False)
    set_page_number_format(sec_ch2, fmt="decimal", start=None)
    apply_body_header_footer(sec_ch2, PROJECT_META["short_title"], "LITERATURE SURVEY")

    add_chapter_heading(doc, 2, "LITERATURE SURVEY")
    add_h1(doc, "2.1 Overview of Related Approaches")
    for sub_t, sub_paras in CH2_RELATED:
        add_h2(doc, sub_t)
        for p in sub_paras:
            add_p(doc, p)
    add_h1(doc, "2.2 Technology Context")
    for p in CH2_TECH_CONTEXT:
        add_p(doc, p)
    add_h1(doc, "2.3 Identified Need and Gap")
    for p in CH2_GAP:
        add_p(doc, p)

    # =========================================================================
    # CHAPTER 3: SYSTEM ANALYSIS
    # =========================================================================
    add_chapter_divider(doc, 3, "SYSTEM ANALYSIS")
    sec_ch3 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_ch3, diff_first=False)
    set_page_number_format(sec_ch3, fmt="decimal", start=None)
    apply_body_header_footer(sec_ch3, PROJECT_META["short_title"], "SYSTEM ANALYSIS")

    add_chapter_heading(doc, 3, "SYSTEM ANALYSIS")
    add_h1(doc, "3.1 Existing System and Disadvantages")
    add_p(doc, "The baseline problem context spans traditional legal portals designed for advocates and generic public chatbots that lack statutory anchoring or Indian vernacular workflows. The following structural limitations motivate this project:")
    for b in [
        "Over 80% of ordinary Indian citizens struggle to interpret statutory portals written in complex formal English without plain-language explanations.",
        "General-purpose public LLMs routinely fabricate non-existent IPC sections, misquote statutory procedures, or cite outdated colonial statutes without canonical government URLs.",
        "The July 1, 2024 transition from IPC/CrPC/IEA to BNS/BNSS/BSA 2023 causes widespread confusion when users ask about incidents spanning before and after commencement.",
        "Commercial speech engines frequently transcribe regional Indian queries (e.g. spoken Kannada) into Romanized phonetics, preventing accurate legal search unless normalized.",
        "Uploading private legal contracts containing Aadhaar, PAN, phone, or bank details to external cloud chatbots compromises confidentiality and risks prompt-injection attacks.",
        "High consultation fees deter early citizen inquiry while failing to inform eligible individuals of free constitutional representation under Article 39A and NALSA 15100.",
    ]:
        add_bullet(doc, b)

    add_h1(doc, "3.2 Proposed System and Advantages")
    add_p(doc, "LEGALSATHI AI introduces a centralized yet privacy-conscious multilingual platform built with React/Vite on the client and FastAPI on the server, orchestrating Hybrid RAG, dual local/cloud inference, local document OCR, and SQLite persistence.")
    for b in [
        "11-language Citizen Support: Conversational UI, language auto-detection, Romanized script normalization, and native-script output enforcement across major Indian scripts.",
        "Deterministic Statutory Grounding: Combines Pure-Python BM25, TF-IDF cosine vector matching, and multilingual character n-grams over 19 verified records (16 Acts) before invoking an LLM.",
        "Claim-Level Citations & Provenance Registry: Embeds [Act | Sec | In Effect Since | Applies To | Official Source URL] beside legal claims and logs statutory amendments in JSONL.",
        "Temporal & State Jurisdiction Guard: Evaluates optional incident dates against July 1, 2024 under Section 531 BNSS & Section 358 BNS to distinguish IPC vs BNS applicability.",
        "Dual AI Coexistence & Dual-Layer Cache: Pairs offline Ollama (llama3.2:1b) privacy with Gemini Flash failover, backed by <1 ms L1 RAM and SQLite L2 caching.",
        "Local In-Memory Document OCR & PII Masking: Sanitizes 8 Indian PII classes locally via regex, neutralizes prompt injections, and enforces a 60-minute TTL purge.",
    ]:
        add_bullet(doc, b)

    add_h1(doc, "3.3 System Requirement Specifications")
    add_h2(doc, "3.3.1 Functional Requirements")
    add_styled_table(
        doc, ["ID", "Requirement", "Priority"], FR_ROWS, [0.85, 4.57, 0.85],
        caption="Table 3.1. Functional requirements", font_size=10.5
    )

    add_h2(doc, "3.3.2 Non-Functional Requirements")
    add_styled_table(
        doc, ["ID", "Quality Attribute", "Requirement"], NFR_ROWS, [0.80, 1.55, 3.92],
        caption="Table 3.2. Non-functional requirements", font_size=10.5
    )

    add_h2(doc, "3.3.3 Hardware Requirements")
    add_styled_table(
        doc, ["ID", "Component", "Minimum practical requirement / purpose"], HW_ROWS, [0.80, 1.55, 3.92],
        caption="Table 3.3. Hardware requirements", font_size=10.5
    )

    add_h2(doc, "3.3.4 Software Requirements")
    add_styled_table(
        doc, ["ID", "Software / Service", "Purpose"], SW_ROWS, [0.80, 2.05, 3.42],
        caption="Table 3.4. Software requirements", font_size=10.5
    )

    # =========================================================================
    # CHAPTER 4: METHODOLOGY
    # =========================================================================
    add_chapter_divider(doc, 4, "METHODOLOGY")
    sec_ch4 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_ch4, diff_first=False)
    set_page_number_format(sec_ch4, fmt="decimal", start=None)
    apply_body_header_footer(sec_ch4, PROJECT_META["short_title"], "METHODOLOGY")

    add_chapter_heading(doc, 4, "METHODOLOGY")
    add_h1(doc, "4.1 Proposed Methodology")
    add_p(doc, "The methodology enforces a deterministic safety, caching, retrieval, and grounding pipeline before generating any legal awareness response. First, a citizen enters a question via text or voice across any of 11 Indian languages, optionally selecting a State/Union Territory and incident date. If voice produces Romanized text, the frontend invokes /api/speech/normalize-script so the user can review the normalized native script in the input field prior to sending.")
    add_p(doc, "Upon submission to POST /api/chat, the server strips non-printable control characters, runs detect_emergency() to surface immediate official helplines (112, 1091/181, 1930, 15100), and resolves the target output script via resolve_language(). Next, CacheMemoryService checks L1 RAM and L2 SQLite response_cache.db (rejecting cached responses if they fail native-script validation). On cache miss, LegalRetrievalService executes Hybrid RAG search—falling back to cross-lingual English query translation when an Indic query initially returns zero matches—and constructs grounded SourceCitation and ClaimCitation lists. Finally, AIService selects either local Ollama or Gemini Flash, enforces native-script compliance, checks temporal validity against July 1, 2024, persists the answer to cache, and returns the payload to the UI.")

    add_h1(doc, "4.2 System Architecture / Block Diagram Explanation")
    add_p(doc, "The architecture is structured into clean presentation, gateway/security, caching, hybrid retrieval, dual intelligence, document OCR, and SQLite persistence layers as depicted logically in Figure 4.1.")
    add_figure(doc, asset("diag_fig4_1_architecture.png"), 5.95, "Figure 4.1. High-level system architecture (logical representation)")
    add_styled_table(
        doc, ["Layer / Service", "Input", "Main responsibility", "Output"], ARCH_COMP_ROWS,
        [1.40, 1.32, 2.15, 1.40], caption="Table 4.1. Architecture components", font_size=10
    )
    add_p(doc, "Figure 4.1 summarizes the logical decoupling between browser interaction, FastAPI middleware validation, deterministic statutory search, local/cloud LLM execution, and lightweight SQLite stores, enabling each module to be unit-tested independently.")

    add_h1(doc, "4.3 Algorithms and Design Approach")
    add_h2(doc, "4.3.1 Multilingual Query Normalization & Consultation Workflow")
    for step in [
        "1. Citizen submits text or voice audio via ChatPage / useSpeechRecognition.",
        "2. If speech returns Romanized Latin text while an Indic language is selected (or detected via _looks_like_romanized_kannada / hindi), /api/speech/normalize-script transliterates it into native script for confirmation.",
        "3. /api/chat runs sanitize_user_text() and detect_emergency() for distress keywords.",
        "4. resolve_language() locks target_lang across the 11 supported scripts.",
        "5. CacheMemoryService checks normalized_query in RAM (exact), SQLite (exact), and RAM semantic matcher (>= 0.82 threshold) while verifying _is_valid_script().",
        "6. On miss, LegalRetrievalService executes Hybrid search, running translate_to_english() fallback if initial retrieval yields zero records.",
        "7. AIService builds dynamic_system_prompt, invokes Dual AI (Gemini Flash / local Ollama llama3.2:1b), validates native script ratio (>= 25% of target Unicode block), and stores the verified result into response_cache.db.",
    ]:
        add_p(doc, step, space_after=4)
    add_figure(doc, asset("diag_fig4_2_workflow.png"), 5.95, "Figure 4.2. Multilingual legal query and triage processing workflow")

    add_h2(doc, "4.3.2 Hybrid Statutory Retrieval & Semantic Cache Similarity")
    add_p(doc, "LegalRetrievalService executes resilient multi-signal scoring across the 19 verified legal records. Whenever Scikit-learn native extensions run normally, sublinear TF-IDF cosine vectors and multilingual character n-grams (analyzer='char_wb', ngram_range=(2, 5)) combine with conceptual keyword expansion (CONCEPT_MAP linking vernacular terms like 'haddubastu', 'kabza', 'salary', and 'FIR' to canonical English legal terms). If OS security policies restrict compiled libraries, PurePythonBM25 (k1=1.5, b=0.75) and PurePythonCharNgram provide identical zero-dependency scoring automatically.")
    add_p(doc, "For fast repeat queries, CacheMemoryService calculates composite similarity between normalized query strings q1 and q2 as: Similarity = 0.6 * SequenceMatcher(q1, q2) + 0.4 * (|tokens1 ∩ tokens2| / |tokens1 ∪ tokens2|), triggering a semantic cache hit when Similarity >= 0.82 under matching language, state jurisdiction, and incident date.")

    add_h2(doc, "4.3.3 Temporal Cutoff, Script Compliance & Guardrail State Model")
    add_p(doc, "Temporal validation inspects the user-supplied incident_date against the statutory transition date 2024-07-01 for any record referencing BNS or BNSS. Prior dates attach a Section 531 BNSS / Section 358 BNS advisory noting IPC 1860 applicability. Script validation ensures indic answers retain at least 25% characters within the target Unicode range (\\u0900-\\u097F Devanagari, \\u0C80-\\u0CFF Kannada, \\u0B80-\\u0BFF Tamil, etc.) before delivery or caching.")
    add_styled_table(
        doc, ["Current state", "Requested state / action", "Rule"], TRANSITION_RULES_ROWS,
        [1.55, 1.55, 3.17], caption="Table 4.2. Query lifecycle and guardrail transition rules", font_size=10.5
    )
    add_figure(doc, asset("diag_fig4_3_statemodel.png"), 5.85, "Figure 4.3. Query grounding, caching and script-validation state model")

    add_h2(doc, "4.3.4 Document PII Redaction & Prompt-Injection Defense")
    add_p(doc, "When a citizen uploads a legal contract or scanned image, DocumentService enforces extension validation (.pdf, .txt, .png, .jpg, .jpeg) and a 10 MB size ceiling, extracts text via PyMuPDF (falling back cleanly to pytesseract OCR on scanned PDFs/images), strips adversarial instructions (such as 'ignore previous instructions' or 'system prompt') via sanitize_document_content(), and masks 8 Indian identity patterns (Aadhaar, PAN, phone, email, IFSC, bank accounts, Voter ID, Passport) in memory before enclosing excerpts inside <UNTRUSTED_DOCUMENT_EVIDENCE> tags for AI QA or summarization.")

    add_h1(doc, "4.4 Security, Privacy and Validation Strategy")
    add_p(doc, "Data protection and validation span three enforcement boundaries: Pydantic V2 schema constraints (length limits, allowed language codes, integer 1–5 ratings, regex phone sanitization) at the API gateway; deterministic in-memory PII masking and 60-minute automatic TTL eviction in DocumentService so sensitive citizen contracts never persist to disk or leak to third-party servers; and environment-based credential isolation keeping API keys inside backend/.env excluded by .gitignore. All statutory outputs carry prominent educational disclaimers alongside direct access to emergency helplines (112, 15100, 1930, 1091).")

    # =========================================================================
    # CHAPTER 5: SYSTEM DESIGN AND IMPLEMENTATION
    # =========================================================================
    add_chapter_divider(doc, 5, "SYSTEM DESIGN AND IMPLEMENTATION")
    sec_ch5 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_ch5, diff_first=False)
    set_page_number_format(sec_ch5, fmt="decimal", start=None)
    apply_body_header_footer(sec_ch5, PROJECT_META["short_title"], "SYSTEM DESIGN AND IMPLEMENTATION")

    add_chapter_heading(doc, 5, "SYSTEM DESIGN AND IMPLEMENTATION")
    add_h1(doc, "5.1 System Design")
    add_p(doc, "LegalSaathi AI separates user presentation, FastAPI service logic, SQLite/JSON persistence, and edge/cloud AI engines into four distinct structural tiers, illustrated in Figure 5.1. The React frontend handles chat state, voice recording via Web Speech / MediaRecorder, filter interactions, and localStorage conversation history (up to 50 recent threads), while all statutory grounding, PII redaction, caching, and persistence happen authoritatively inside the FastAPI backend.")
    add_figure(doc, asset("diag_fig5_1_components.png"), 5.85, "Figure 5.1. Logical component design of LegalSaathi AI")

    add_h1(doc, "5.2 Module Description")
    modules_text = [
        ("5.2.1 Multilingual Legal Consultation Module (routes_chat.py, ChatPage.jsx)",
         "Accepts typed or spoken queries in 11 languages, applies Case Context parameters (Indian State/UT, incident date, retrieval engine, and AI provider selector: Auto/Dual, Gemini Flash, or local Ollama), renders Markdown guidance alongside interactive ClaimCitation tags and SourceCards, provides copy and audio listen playback (/api/speech/synthesize), and suggests contextual follow-up questions."),
        ("5.2.2 Speech Transcription & Script Normalization Module (routes_speech.py, useSpeechRecognition.js)",
         "Combines browser Web Speech API with MediaRecorder audio upload (/api/speech/transcribe using Gemini audio or local Faster-Whisper fallback). On speech completion or stop, Romanized regional speech (e.g. spoken Kannada) is automatically sent to /api/speech/normalize-script so the native Indic text appears inside the input field for user verification."),
        ("5.2.3 Hybrid Law Explorer & Provenance Registry Module (routes_legal.py, KnowledgePage.jsx)",
         "Provides browsable cards across 8 legal categories, keyword search, side-by-side Retrieval Comparison benchmarking TF-IDF Keyword Only vs Dense Multilingual Semantic vs Hybrid + Domain Reranker scores, and the Statute Provenance Registry displaying statutory versions, effective commencement dates, replaced predecessors, and append-only audit logs."),
        ("5.2.4 Local Document OCR & PII Protection Module (routes_documents.py, DocumentPage.jsx)",
         "Processes PDF, TXT, PNG, JPG, and JPEG uploads strictly inside local RAM using PyMuPDF and pytesseract OCR. Automatically masks 8 Indian PII formats, sanitizes prompt injections, offers one-click plain-language summaries and grounded document Q&A, explains legal jargon via extract_legal_terms_explained(), and provides immediate Delete Now purging alongside a 60-minute TTL timer."),
        ("5.2.5 Verified Advocates Directory, Cache & Feedback Modules (routes_lawyers.py, routes_cache.py, routes_feedback.py)",
         "Exposes 20 verified advocates filterable by city, specialization, 12 languages, and Free Legal Aid (NALSA/DLSA 15100), with persistent booking storage in consultations.db. SettingsPage surfaces real-time health of Dual AI engines (Gemini + Ollama), live L1/L2 cache analytics (/api/cache/stats), and SQLite-backed Citizen Feedback submissions (/api/feedback)."),
    ]
    for h, txt in modules_text:
        add_h2(doc, h)
        add_p(doc, txt)

    add_h1(doc, "5.3 Tools and Technologies Used")
    add_styled_table(
        doc, ["Layer", "Technology", "Role in the project"], TECH_STACK_ROWS, [1.45, 1.75, 3.07],
        caption="Table 5.1. Technology stack", font_size=10.5
    )

    add_h1(doc, "5.4 Implementation Details")
    add_h2(doc, "5.4.1 Dual-Layer Persistent Storage Architecture")
    add_p(doc, "Rather than relying on volatile session variables or requiring heavy external cloud database servers, the backend persists operational metadata across three dedicated SQLite3 databases under backend/data/: response_cache.db (housing response_cache and cache_metrics tables, warm-loaded up to 500 entries into RAM at startup), feedback.db (storing verified citizen ratings 1–5 and comments), and consultations.db (recording advocate booking requests with unique reference IDs). Statutory content resides in versioned legal_knowledge_base.json with amendment history tracked in statute_update_audit.jsonl.")

    add_h2(doc, "5.4.2 Logical Data Model")
    add_styled_table(
        doc, ["Logical entity / column", "Purpose", "Validation / operational rule"], DATA_MODEL_ROWS,
        [1.75, 2.20, 2.32], caption="Table 5.2. Logical data model", font_size=10
    )

    add_h2(doc, "5.4.3 Live System & Datastore Verification Summary")
    add_p(doc, "Direct database and endpoint inspections conducted on the running local environment confirm live persistence across all configured datastores, summarized in Table 5.3.")
    add_styled_table(
        doc, ["Component / Datastore", "Observed live state", "Verification method"], LIVE_TEST_SAMPLE_ROWS,
        [1.60, 2.62, 2.05], caption="Table 5.3. Observed live datastore and directory verification records", font_size=10
    )

    add_h1(doc, "5.5 Use-Case and UML Descriptions")
    add_p(doc, "The platform supports four primary interaction roles—Citizen User, Document Reviewer, Legal Researcher, and Legal Aid Seeker / Evaluator—each communicating with validated FastAPI routes and SQLite/JSON persistence layers.")
    add_figure(doc, asset("diag_fig5_2_usecase.png"), 5.85, "Figure 5.2. Citizen user and system capability use-case overview")
    add_styled_table(
        doc, ["Actor", "Use cases", "Preconditions / constraints"], USE_CASE_ROWS, [1.25, 2.82, 2.20],
        caption="Table 5.4. Use-case summary", font_size=10.5
    )

    # =========================================================================
    # CHAPTER 6: RESULTS AND DISCUSSION
    # =========================================================================
    add_chapter_divider(doc, 6, "RESULTS AND DISCUSSION")
    sec_ch6 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_ch6, diff_first=False)
    set_page_number_format(sec_ch6, fmt="decimal", start=None)
    apply_body_header_footer(sec_ch6, PROJECT_META["short_title"], "RESULTS AND DISCUSSION")

    add_chapter_heading(doc, 6, "RESULTS AND DISCUSSION")
    add_h1(doc, "6.1 Experimental Setup")
    add_p(doc, "All verification runs were executed directly against the workspace codebase on Windows 11 using the configured Python 3.11 virtual environment, live FastAPI Uvicorn server on port 8000, Vite 5.4.21 dev server on port 5173, and local Ollama server on port 11434. Automated verification combined four complementary mechanisms: the pytest test suite (tests/), the 19-case multi-category grounding and retrieval benchmark (tests/evaluate.py), the live regional lawyers directory script (tests/test_lawyers_languages.py), and SQLite datastore inspections.")

    add_h1(doc, "6.2 Results Obtained")
    add_p(doc, "Running pytest across tests/ collected 33 test items against the live backend, with 29 passing and 4 documented failures caused by permissive no-coverage fallback thresholds, transient external Gemini/Google Translate HTTP 503 rate limits during automated bursts, and an outdated assertion string in test_speech.py. Concurrently, tests/evaluate.py measured 93.8% (15/16) Top-1 retrieval precision with Hybrid RAG versus 81.2% (13/16) using baseline TF-IDF, along with 100.0% (19/19) language detection consistency and emergency detection accuracy.")
    add_styled_table(
        doc, ["Test / verification area", "Observed result", "Interpretation and qualification"], RESULTS_TABLE_ROWS,
        [1.65, 1.55, 3.07], caption="Table 6.1. Observed automated test and benchmark verification results", font_size=10
    )

    add_h1(doc, "6.3 Application Screenshots")
    add_p(doc, "Figures 6.1 through 6.9 present unedited screenshots captured directly from the live LegalSaathi AI application running in Chrome across desktop viewport and inspected SQLite database schemas.")

    add_figure(doc, asset("fig_home.png"), 5.55, "Figure 6.1. Editorial Legal Gazette home screen and procedural workflow")
    add_figure(doc, asset("fig_chat_en.png"), 5.55, "Figure 6.2. Multilingual chat consultation screen with Case Context controls and Cache Hit badge")
    add_figure(doc, asset("fig_chat_en_sources.png"), 5.55, "Figure 6.3. Grounded response displaying inline statutory citations and temporal check")
    add_figure(doc, asset("fig_hybrid_compare.png"), 5.55, "Figure 6.4. Live retrieval comparison (TF-IDF vs Dense Semantic vs Hybrid + Domain Reranker)")
    add_figure(doc, asset("fig_source_registry.png"), 5.55, "Figure 6.5. Statute Provenance, Version & Effective Date Registry showing BNS 2023 transitions")
    add_figure(doc, asset("fig_doc_analysis.png"), 5.55, "Figure 6.6. Local in-memory document analyzer showing uploaded sample file and PII guarantee")
    add_figure(doc, asset("fig_lawyers_aid.png"), 5.55, "Figure 6.7. Verified Advocates Directory filtered by Free Legal Aid (NALSA / DLSA 15100)")
    add_figure(doc, asset("fig_settings.png"), 5.55, "Figure 6.8. Multilingual language selector (11 scripts) and Dual Engine status panel")
    add_figure(doc, asset("diag_fig6_9_db_schema.png"), 3.85, "Figure 6.9. SQLite3 persistent database tables (response_cache, feedback_reviews, consultations)")

    add_h1(doc, "6.4 Performance Evaluation and Discussion")
    add_p(doc, "Quantitative benchmarking confirms that adding multilingual character n-grams and conceptual keyword expansion improves Top-1 statutory retrieval precision from 81.2% (TF-IDF only, MRR 0.844) to 93.8% (Hybrid RAG, MRR 0.969) on bilingual and colloquial citizen queries, with an average retrieval pipeline latency of 111.2 ms. Furthermore, L1 in-memory cache exact hits return previously grounded JSON responses in ~0.001 s (~1 ms), bypassing full LLM inference latency altogether.")
    add_p(doc, "At the same time, candid analysis highlights that running full-scale LLM synthesis synchronously under automated bursts can experience external API rate-limit errors (HTTP 429/503), and keeping the permissive general-counsel prompt active on zero-coverage queries trades strict closed-world rejection for broader civic guidance. Formal concurrency load testing, labeled Tesseract OCR accuracy measurement across distorted scans, and blind human legal-expert audits remain important evaluation milestones prior to public deployment.")

    add_h1(doc, "6.5 System Limitations")
    for lim in [
        "No-coverage strictness trade-off: With uncovered general counseling active, ungrounded test queries (UNCOV-01/02) generated general AI guidance instead of strictly rejecting out-of-scope topics (0/2 rejection in evaluate.py).",
        "Four observed pytest test failures require remediation prior to CI enforcement (tuning ungrounded threshold assertions and mock isolation for external HTTP 503 bursts).",
        "Scanned document OCR accuracy depends heavily on upload clarity and requires installed Tesseract traineddata packs for non-English scripts (hin, kan).",
        "Statutory corpus currently indexes 19 foundational records (16 Acts); comprehensive central and state-level statutory coverage requires expanded institutional indexing.",
        "Live audio transcription relies on Gemini API or local Faster-Whisper availability and browser microphone permissions; background street noise can still necessitate user review.",
        "No formal multi-user concurrency load benchmark, penetration test, or formal legal usability trial with District Legal Services Authorities has been executed yet.",
    ]:
        add_bullet(doc, lim)

    # =========================================================================
    # CONCLUSION AND FUTURE SCOPE
    # =========================================================================
    sec_conc = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_conc, diff_first=False)
    set_page_number_format(sec_conc, fmt="decimal", start=None)
    apply_body_header_footer(sec_conc, PROJECT_META["short_title"], "CONCLUSION AND FUTURE SCOPE")

    add_p(doc, "CONCLUSION AND FUTURE SCOPE", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.2, space_after=12)
    add_h1(doc, "Conclusion")
    add_p(doc, "LEGALSATHI AI successfully demonstrates an integrated, citizen-focused legal awareness web platform that unites multilingual accessibility across 11 Indian scripts, phonetic Romanized speech normalization, deterministic Hybrid statutory RAG, temporal July 1, 2024 BNS/IPC validation, local RAM-only document OCR analysis with 8-pattern PII redaction, dual offline/cloud AI execution, SQLite response caching, and verified NALSA 15100 legal-aid navigation.")
    add_p(doc, "Empirical verification confirms 29/33 pytest assertions passing against the running architecture, a +12.5% P@1 improvement (93.8% vs 81.2%) from Hybrid retrieval over lexical TF-IDF, sub-millisecond L1 cache recall (~1 ms), 20 language-tagged advocates across 12 regional languages, and persisted feedback/consultation SQLite storage.")

    add_h1(doc, "Future Scope")
    for fs in [
        "Enforce strict configurable closed-world mode to resolve uncovered test assertions and eliminate residual out-of-scope hallucination risk.",
        "Align remaining legacy exception string tests and add offline mock fixtures so the full 33-test pytest suite executes at 100% pass rate cleanly in CI.",
        "Expand the statutory knowledge base beyond 19 curated records to include complete state-specific Land Revenue, Labour, and High Court precedent digests.",
        "Integrate automated vernacular legal drafting templates (RTI applications, consumer complaints, and written FIR escalation representations to SPs under Section 173(4) BNSS).",
        "Quantitatively benchmark multi-user concurrency, Tesseract OCR accuracy across regional scans, and citizen usability with legal-aid clinics.",
    ]:
        add_bullet(doc, fs)

    # =========================================================================
    # REFERENCES
    # =========================================================================
    sec_ref = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_ref, diff_first=False)
    set_page_number_format(sec_ref, fmt="decimal", start=None)
    apply_body_header_footer(sec_ref, PROJECT_META["short_title"], "REFERENCES")

    add_p(doc, "REFERENCES", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.2, space_after=8)
    for ref in REFERENCES_LIST:
        add_p(doc, ref, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.22, space_after=4)

    # =========================================================================
    # APPENDIX A: SNAPSHOTS
    # =========================================================================
    sec_appa = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_appa, diff_first=False)
    set_page_number_format(sec_appa, fmt="decimal", start=None)
    apply_body_header_footer(sec_appa, PROJECT_META["short_title"], "APPENDIX A: SNAPSHOTS")

    add_p(doc, "APPENDIX A: SNAPSHOTS", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.2, space_after=8)
    add_p(doc, "This appendix contains supplementary screenshots captured from the live LegalSaathi AI portal corresponding to modules summarized in Section 6.3.", size=12, line_spacing=1.35, space_after=8)
    add_figure(doc, asset("fig_laws.png"), 5.55, "Figure A.1. Close-up of Statute Explorer with category filters and effective dates")
    add_figure(doc, asset("fig_doc_terms.png"), 5.55, "Figure A.2. Close-up of sanitized residential lease agreement inspection preview")
    add_figure(doc, asset("fig_feedback_bottom.png"), 5.55, "Figure A.3. Close-up of Cache Memory analytics and SQLite Feedback submission panel")
    add_figure(doc, asset("fig_lawyers.png"), 5.55, "Figure A.4. Close-up of Verified Advocate profile cards and consultation actions")

    # =========================================================================
    # APPENDIX B: ACRONYMS
    # =========================================================================
    sec_appb = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_appb, diff_first=False)
    set_page_number_format(sec_appb, fmt="decimal", start=None)
    apply_body_header_footer(sec_appb, PROJECT_META["short_title"], "APPENDIX B: ACRONYMS")

    add_p(doc, "APPENDIX B: ACRONYMS", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.2, space_after=10)
    add_styled_table(
        doc, ["Acronym", "Expansion / meaning"], ACRONYMS_ROWS, [1.55, 4.72],
        caption="Table B.1. Meaning and expansion of acronyms", font_size=10.5
    )

    os.makedirs(DOCS_DIR, exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Saved DOCX: {OUT_DOCX}")


def export_pdf_via_word(docx_path, pdf_path):
    """Use Microsoft Word COM automation so page borders, fields, and pagination match Word identically."""
    ps_script = f"""
    $ErrorActionPreference = 'Stop'
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    try {{
        $doc = $word.Documents.Open('{os.path.abspath(docx_path)}', $false, $true)
        $doc.Fields.Update() | Out-Null
        $doc.Repaginate()
        $doc.ExportAsFixedFormat('{os.path.abspath(pdf_path)}', 17)
        $doc.Close($false)
    }} finally {{
        $word.Quit()
    }}
    """
    res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Word COM PDF export failed: {res.stderr}\n{res.stdout}")
    print(f"Exported PDF: {pdf_path} ({os.path.getsize(pdf_path)} bytes)")


def extract_exact_page_map(pdf_path):
    """Scan Pass-1 PDF with PyMuPDF to resolve exact printed Roman & Arabic page numbers."""
    doc = fitz.open(pdf_path)
    total = len(doc)
    print(f"Pass-1 PDF total pages: {total}")

    first_body_idx = None
    first_ch1_content_idx = None
    for idx in range(3, total):
        txt = doc[idx].get_text()
        if "CHAPTER 1" in txt:
            if first_body_idx is None:
                first_body_idx = idx
            if "1.1 Background" in txt:
                first_ch1_content_idx = idx
                break
    if first_body_idx is None:
        first_body_idx = 8
    if first_ch1_content_idx is None:
        first_ch1_content_idx = first_body_idx + 1

    # Determine the printed page label for every PDF page index (0-based) using footer coordinates
    labels = [""] * total
    arabic_cursor = 0
    for idx in range(total):
        if idx < 3:
            labels[idx] = ""
            continue
        blocks = doc[idx].get_text("blocks")
        footer_texts = [b[4].strip() for b in blocks if b[1] > 790 and b[4].strip()]
        footer_str = " ".join(footer_texts).strip()

        if idx < first_body_idx:
            m_rom = re.search(r"\b([ivxlcdm]+)\b", footer_str.lower())
            labels[idx] = m_rom.group(1) if m_rom else ""
            continue

        if idx < first_ch1_content_idx:
            labels[idx] = "1"
            continue
        if idx == first_ch1_content_idx:
            arabic_cursor = 1
            labels[idx] = "1"
            continue

        m_foot = re.search(r"2026-27\s+(\d+)\b", footer_str)
        if m_foot:
            arabic_cursor = int(m_foot.group(1))
            labels[idx] = str(arabic_cursor)
        else:
            arabic_cursor += 1
            labels[idx] = str(arabic_cursor)

    # Search markers dynamically across Roman front matter and Arabic body pages
    markers = {
        "toc_abstract": ("ABSTRACT", 3, first_body_idx),
        "toc_ack": ("ACKNOWLEDGEMENT", 3, first_body_idx),
        "toc_toc": ("TABLE OF CONTENTS", 3, first_body_idx),
        "toc_lof": ("LIST OF FIGURES", 3, first_body_idx),
        "toc_lot": ("LIST OF TABLES", 3, first_body_idx),
        "ch1": ("CHAPTER 1", first_body_idx, total),
        "sec1_1": ("1.1 Background", first_body_idx, total),
        "sec1_2": ("1.2 Problem Statement", first_body_idx, total),
        "sec1_3": ("1.3 Objectives", first_body_idx, total),
        "sec1_4": ("1.4 Scope", first_body_idx, total),
        "sec1_5": ("1.5 Organization of the Report", first_body_idx, total),
        "ch2": ("CHAPTER 2", first_body_idx, total),
        "sec2_1": ("2.1 Overview of Related Approaches", first_body_idx, total),
        "sec2_2": ("2.2 Technology Context", first_body_idx, total),
        "sec2_3": ("2.3 Identified Need and Gap", first_body_idx, total),
        "ch3": ("CHAPTER 3", first_body_idx, total),
        "sec3_1": ("3.1 Existing System and Disadvantages", first_body_idx, total),
        "sec3_2": ("3.2 Proposed System and Advantages", first_body_idx, total),
        "sec3_3": ("3.3 System Requirement Specifications", first_body_idx, total),
        "ch4": ("CHAPTER 4", first_body_idx, total),
        "sec4_1": ("4.1 Proposed Methodology", first_body_idx, total),
        "sec4_2": ("4.2 System Architecture", first_body_idx, total),
        "sec4_3": ("4.3 Algorithms and Design Approach", first_body_idx, total),
        "sec4_4": ("4.4 Security, Privacy and Validation Strategy", first_body_idx, total),
        "ch5": ("CHAPTER 5", first_body_idx, total),
        "sec5_1": ("5.1 System Design", first_body_idx, total),
        "sec5_2": ("5.2 Module Description", first_body_idx, total),
        "sec5_3": ("5.3 Tools and Technologies Used", first_body_idx, total),
        "sec5_4": ("5.4 Implementation Details", first_body_idx, total),
        "sec5_5": ("5.5 Use-Case and UML Descriptions", first_body_idx, total),
        "ch6": ("CHAPTER 6", first_body_idx, total),
        "sec6_1": ("6.1 Experimental Setup", first_body_idx, total),
        "sec6_2": ("6.2 Results Obtained", first_body_idx, total),
        "sec6_3": ("6.3 Application Screenshots", first_body_idx, total),
        "sec6_4": ("6.4 Performance Evaluation and Discussion", first_body_idx, total),
        "sec6_5": ("6.5 System Limitations", first_body_idx, total),
        "sec_conc": ("CONCLUSION AND FUTURE SCOPE", first_body_idx, total),
        "sec_ref": ("REFERENCE", first_body_idx, total),
        "sec_appa": ("APPENDIX A: SNAPSHOTS", first_body_idx, total),
        "sec_appb": ("APPENDIX B: ACRONYMS", first_body_idx, total),
        # Figures
        "fig4_1": ("Figure 4.1.", first_body_idx, total),
        "fig4_2": ("Figure 4.2.", first_body_idx, total),
        "fig4_3": ("Figure 4.3.", first_body_idx, total),
        "fig5_1": ("Figure 5.1.", first_body_idx, total),
        "fig5_2": ("Figure 5.2.", first_body_idx, total),
        "fig6_1": ("Figure 6.1.", first_body_idx, total),
        "fig6_2": ("Figure 6.2.", first_body_idx, total),
        "fig6_3": ("Figure 6.3.", first_body_idx, total),
        "fig6_4": ("Figure 6.4.", first_body_idx, total),
        "fig6_5": ("Figure 6.5.", first_body_idx, total),
        "fig6_6": ("Figure 6.6.", first_body_idx, total),
        "fig6_7": ("Figure 6.7.", first_body_idx, total),
        "fig6_8": ("Figure 6.8.", first_body_idx, total),
        "fig6_9": ("Figure 6.9.", first_body_idx, total),
        "figA_1": ("Figure A.1.", first_body_idx, total),
        "figA_2": ("Figure A.2.", first_body_idx, total),
        "figA_3": ("Figure A.3.", first_body_idx, total),
        "figA_4": ("Figure A.4.", first_body_idx, total),
        # Tables
        "tbl3_1": ("Table 3.1.", first_body_idx, total),
        "tbl3_2": ("Table 3.2.", first_body_idx, total),
        "tbl3_3": ("Table 3.3.", first_body_idx, total),
        "tbl3_4": ("Table 3.4.", first_body_idx, total),
        "tbl4_1": ("Table 4.1.", first_body_idx, total),
        "tbl4_2": ("Table 4.2.", first_body_idx, total),
        "tbl5_1": ("Table 5.1.", first_body_idx, total),
        "tbl5_2": ("Table 5.2.", first_body_idx, total),
        "tbl5_3": ("Table 5.3.", first_body_idx, total),
        "tbl5_4": ("Table 5.4.", first_body_idx, total),
        "tbl6_1": ("Table 6.1.", first_body_idx, total),
        "tblB_1": ("Table B.1.", first_body_idx, total),
    }

    resolved = {}
    for key, (needle, start_p, end_p) in markers.items():
        for idx in range(start_p, min(end_p, total)):
            txt = doc[idx].get_text()
            if needle in txt:
                resolved[key] = labels[idx]
                break
    doc.close()
    print(f"Resolved {len(resolved)}/{len(markers)} TOC/LOF/LOT entries (first_body_idx={first_body_idx}, ch1_content={first_ch1_content_idx}).")
    sample_keys = ("toc_abstract", "toc_ack", "toc_toc", "toc_lof", "toc_lot", "ch1", "sec1_1", "ch2", "ch5", "ch6", "sec_conc", "sec_ref", "sec_appa", "sec_appb")
    print("Front/Chapter map:", {k: resolved.get(k) for k in sample_keys})
    return resolved


if __name__ == "__main__":
    import shutil
    print("=== PASS 1: Building initial DOCX and converting to PDF via MS Word ===")
    build_report(page_map=None)
    export_pdf_via_word(OUT_DOCX, OUT_PDF)

    print("=== Extracting exact printed Roman & Arabic page numbers ===")
    exact_pages = extract_exact_page_map(OUT_PDF)

    print("=== PASS 2: Rebuilding DOCX with verified exact page numbers & exporting final PDF ===")
    build_report(page_map=exact_pages)
    export_pdf_via_word(OUT_DOCX, OUT_PDF)

    for src, dst in ((OUT_DOCX, ROOT_DOCX), (OUT_PDF, ROOT_PDF)):
        try:
            shutil.copyfile(src, dst)
            print(f"Copied to workspace root: {dst}")
        except PermissionError:
            alt = dst.replace(".docx", "_Updated.docx").replace(".pdf", "_Updated.pdf")
            shutil.copyfile(src, alt)
            print(f"Root file locked by open app; wrote updated copy instead: {alt}")
