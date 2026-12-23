"""
Word XML & styling helpers for VTU 7th-Semester Project Report generation.
Matches exact geometry of the Sambhram Institute of Technology / VTU reference PDF:
- A4 portrait (8.27in x 11.69in)
- 1.5pt black box page border at 24pt from page edge
- Times New Roman typography, 1.5 line spacing, light-blue (#D9EAF7) table headers
- Separate sections for Unnumbered Front Matter, Roman Front Matter (i-vi),
  Chapter Dividers, Chapter Body (with suppressed first-page header/footer),
  and Concluding Sections (Conclusion, References, Appendices).
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls


def set_run_font(run, name="Times New Roman", size=12, bold=False, italic=False, color=None):
    """Apply Times New Roman font metrics across ASCII, hAnsi, and CS ranges."""
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)


def configure_a4_section(
    section,
    left=1.00,
    right=1.00,
    top=0.72,
    bottom=0.72,
    header_dist=0.11,
    footer_dist=0.09,
    diff_first=False,
):
    """Configure symmetric A4 dimensions, margins, header/footer clearance, and centered 24pt black border."""
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(left)
    section.right_margin = Inches(right)
    section.top_margin = Inches(top)
    section.bottom_margin = Inches(bottom)
    section.header_distance = Inches(header_dist)
    section.footer_distance = Inches(footer_dist)
    section.different_first_page_header_footer = diff_first

    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgBorders")):
        sectPr.remove(old)

    pgBorders = OxmlElement("w:pgBorders")
    pgBorders.set(qn("w:offsetFrom"), "page")
    for edge in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{edge}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "12")  # 1.5 pt solid black border matching ref 1.4pt
        b.set(qn("w:space"), "24")  # 24 pt from page edge
        b.set(qn("w:color"), "000000")
        pgBorders.append(b)
    sectPr.append(pgBorders)


def set_page_number_format(section, fmt="decimal", start=None):
    """Set w:pgNumType fmt ('lowerRoman', 'decimal') and optional restart value."""
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    pgNum = OxmlElement("w:pgNumType")
    pgNum.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNum.set(qn("w:start"), str(start))
    sectPr.append(pgNum)


def add_field(paragraph, field_name="PAGE", size=10, bold=False):
    """Insert a dynamic Word field (e.g. PAGE) into a paragraph."""
    r_begin = paragraph.add_run()
    set_run_font(r_begin, size=size, bold=bold)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    r_begin._r.append(fld1)

    r_instr = paragraph.add_run()
    set_run_font(r_instr, size=size, bold=bold)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {field_name} "
    r_instr._r.append(instr)

    r_sep = paragraph.add_run()
    set_run_font(r_sep, size=size, bold=bold)
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    r_sep._r.append(fld2)

    r_val = paragraph.add_run("1")
    set_run_font(r_val, size=size, bold=bold)

    r_end = paragraph.add_run()
    set_run_font(r_end, size=size, bold=bold)
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    r_end._r.append(fld3)


def clear_headers_footers(section):
    """Unlink and empty both primary and first-page headers and footers."""
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    section.first_page_header.is_linked_to_previous = False
    section.first_page_footer.is_linked_to_previous = False
    for hf in (section.header, section.footer, section.first_page_header, section.first_page_footer):
        for p in hf.paragraphs:
            p.text = ""


def apply_roman_footer(section):
    """Apply centered lowercase Roman numeral footer cleanly below the bottom 24pt border."""
    clear_headers_footers(section)
    p = section.footer.paragraphs[0]
    p.style = "Normal"
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    add_field(p, "PAGE", size=10, bold=False)


def apply_body_header_footer(section, left_title, right_chapter):
    """
    Apply VTU reference running header & footer aligned strictly to section margins outside the 24pt border:
    Header: left_title <right-tab> right_chapter (10pt TNR)
    Footer: Department of ISE, SaIT <center-tab> 2026-27 <right-tab> <PAGE> (10pt TNR)
    """
    clear_headers_footers(section)
    usable_width = section.page_width - section.left_margin - section.right_margin
    center_tab = int(usable_width // 2)

    # Header
    hp = section.header.paragraphs[0]
    hp.style = "Normal"
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    hp.paragraph_format.tab_stops.clear_all()
    hp.paragraph_format.tab_stops.add_tab_stop(usable_width, WD_TAB_ALIGNMENT.RIGHT)
    r1 = hp.add_run(left_title)
    set_run_font(r1, size=10)
    rt = hp.add_run("\t")
    set_run_font(rt, size=10)
    r2 = hp.add_run(right_chapter)
    set_run_font(r2, size=10)

    # Footer
    fp = section.footer.paragraphs[0]
    fp.style = "Normal"
    fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    fp.paragraph_format.tab_stops.clear_all()
    fp.paragraph_format.tab_stops.add_tab_stop(center_tab, WD_TAB_ALIGNMENT.CENTER)
    fp.paragraph_format.tab_stops.add_tab_stop(usable_width, WD_TAB_ALIGNMENT.RIGHT)
    f1 = fp.add_run("Department of ISE, SaIT\t2026-27\t")
    set_run_font(f1, size=10)
    add_field(fp, "PAGE", size=10)


def add_p(
    doc,
    text="",
    size=12,
    bold=False,
    italic=False,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    line_spacing=1.5,
    space_before=0,
    space_after=8,
    keep_with_next=False,
):
    """Add a formatted paragraph with standard Times New Roman styling."""
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_with_next
    if text:
        r = p.add_run(text)
        set_run_font(r, size=size, bold=bold, italic=italic)
    return p


def add_rich_p(
    doc,
    segments,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    line_spacing=1.5,
    space_before=0,
    space_after=8,
    keep_with_next=False,
):
    """Add a paragraph built from (text, bold, italic, size) tuples."""
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_with_next
    for seg in segments:
        txt = seg[0]
        b = seg[1] if len(seg) > 1 else False
        it = seg[2] if len(seg) > 2 else False
        sz = seg[3] if len(seg) > 3 else 12
        r = p.add_run(txt)
        set_run_font(r, size=sz, bold=b, italic=it)
    return p


def add_bullet(doc, text, bold_prefix=None, size=12, space_after=6):
    """Add a bullet point paragraph matching reference indent and spacing."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Inches(0.38)
    pf.first_line_indent = Inches(-0.20)
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    rb = p.add_run("•   ")
    set_run_font(rb, size=size)
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        set_run_font(rp, size=size, bold=True)
    rt = p.add_run(text)
    set_run_font(rt, size=size)
    return p


def add_chapter_heading(doc, ch_num, ch_title):
    """Add left 'CHAPTER X' (16pt bold) and centered 'TITLE' (16pt bold) on content page 1."""
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(2)
    p1.paragraph_format.line_spacing = 1.15
    p1.paragraph_format.keep_with_next = True
    r1 = p1.add_run(f"CHAPTER {ch_num}")
    set_run_font(r1, size=16, bold=True)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(2)
    p2.paragraph_format.space_after = Pt(14)
    p2.paragraph_format.line_spacing = 1.15
    p2.paragraph_format.keep_with_next = True
    r2 = p2.add_run(ch_title)
    set_run_font(r2, size=16, bold=True)


def add_h1(doc, text):
    """Add 16pt Bold major section heading (e.g. 1.1 Background)."""
    return add_p(
        doc, text, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.2, space_before=10, space_after=6, keep_with_next=True
    )


def add_h2(doc, text):
    """Add 14pt Bold subsection heading (e.g. 2.1.1 ...)."""
    return add_p(
        doc, text, size=14, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.2, space_before=8, space_after=4, keep_with_next=True
    )


def set_cell_shading(cell, fill_hex="D9EAF7"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, sz="4", color="000000", mode="grid"):
    """Apply clean solid grid borders or header-only horizontal rules."""
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    if mode == "none":
        xml = f'''
        <w:tblBorders {nsdecls("w")}>
          <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>
          <w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>
        </w:tblBorders>'''
    elif mode == "toc":
        xml = f'''
        <w:tblBorders {nsdecls("w")}>
          <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>
          <w:left w:val="none"/>
          <w:bottom w:val="none"/>
          <w:right w:val="none"/>
          <w:insideH w:val="none"/>
          <w:insideV w:val="none"/>
        </w:tblBorders>'''
    else:
        xml = f'''
        <w:tblBorders {nsdecls("w")}>
          <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
          <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
          <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
          <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
          <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
          <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
        </w:tblBorders>'''
    tblPr.append(parse_xml(xml))


def set_row_cant_split(row, is_header=False):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    if is_header:
        trPr.append(OxmlElement("w:tblHeader"))


def add_styled_table(doc, headers, rows, col_widths, caption=None, font_size=11):
    """Build a crisp light-blue-header academic table matching Trace Paws reference."""
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for j, w in enumerate(col_widths):
        tbl.columns[j].width = Inches(w)
    set_table_borders(tbl, sz="4", color="000000", mode="grid")

    # Header row
    hdr_row = tbl.rows[0]
    set_row_cant_split(hdr_row, is_header=True)
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Inches(col_widths[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "D9EAF7")
        set_cell_margins(cell, top=75, bottom=75, left=95, right=95)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(h_text)
        set_run_font(r, size=font_size, bold=True)

    # Data rows
    for i, rdata in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row, is_header=False)
        for j, val in enumerate(rdata):
            cell = row.cells[j]
            cell.width = Inches(col_widths[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=50, bottom=50, left=95, right=95)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            if caption and i == len(rows) - 1:
                p.paragraph_format.keep_with_next = True
            r = p.add_run(str(val))
            set_run_font(r, size=font_size, bold=False)

    if caption:
        add_p(
            doc, caption, size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
            line_spacing=1.15, space_before=6, space_after=10
        )
    else:
        add_p(doc, "", size=6, space_before=0, space_after=4)
    return tbl


def add_figure(doc, img_path, width_in, caption, border=True):
    """Insert a centered figure image + caption locked together across page breaks."""
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.line_spacing = 1.0
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(img_path, width=Inches(width_in))
    if border:
        # Subtle thin dark frame around screenshots matching reference PDF
        inline = run._r.xpath(".//wp:inline")[0]
        pic = inline.xpath(".//pic:pic")[0]
        spPr = pic.xpath("./pic:spPr")[0]
        ln = OxmlElement("a:ln")
        ln.set("w", "9525")  # 0.75 pt
        solidFill = OxmlElement("a:solidFill")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", "94A3B8")
        solidFill.append(srgb)
        ln.append(solidFill)
        spPr.append(ln)

    add_p(
        doc, caption, size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.15, space_before=2, space_after=10
    )


def add_chapter_divider(doc, ch_num, ch_title, restart_at_one=False):
    """Add a vertically and horizontally centered chapter divider page matching VTU reference."""
    sec_div = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_div, diff_first=False)
    clear_headers_footers(sec_div)
    set_page_number_format(sec_div, fmt="decimal", start=(1 if restart_at_one else None))

    add_p(
        doc, f"CHAPTER {ch_num}", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.2, space_before=310, space_after=14
    )
    add_p(
        doc, ch_title, size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.2, space_before=0, space_after=12
    )
