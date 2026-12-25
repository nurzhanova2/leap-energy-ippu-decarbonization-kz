"""Write Word drafts of the assembled article: called by build_article_full.py --docx.

pandoc converts the Markdown files (formulas become Word equations); python-docx then sets
the page, fonts, table borders, column widths and page numbers.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "article"
FONT = "Times New Roman"
WIDTH = 16.5   # cm, text width of the page
FILES = {f"article_full_{lang}.md": (f"article_draft_{lang}.docx", lang) for lang in ("ru", "en")}
FILES |= {f"article_full_supplement_{lang}.md": (f"article_draft_supplement_{lang}.docx", lang) for lang in ("ru", "en")}


def element(tag, **attributes):
    e = OxmlElement(tag)
    for k, v in attributes.items():
        e.set(qn(k.replace("_", ":")), str(v))
    return e


def set_font(style, size, bold=None, italic=None):
    style.font.name, style.font.size = FONT, Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    for a in list(fonts.attrib):
        if "Theme" in a or "theme" in a:
            del fonts.attrib[a]
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(a), FONT)


def in_order(parent, names):
    """Word requires the children of a properties element in the order of the schema."""
    rank = {qn(f"w:{n}"): i for i, n in enumerate(names)}
    for child in sorted(parent, key=lambda c: rank.get(c.tag, len(names))):
        parent.append(child)


def column_widths(rows, total):
    """Widths in cm: room for the longest word, then in proportion to the text."""
    n = max(len(r) for r in rows)
    longest, amount = [0] * n, [0.0] * n
    for r in rows:
        for i, text in enumerate(r):
            longest[i] = max([longest[i]] + [len(w) for w in text.replace("/", "/ ").split()])
            amount[i] = max(amount[i], min(len(text), 160))
    floor = [0.155 * x + 0.28 for x in longest]
    if sum(floor) >= total:
        return [total * x / sum(floor) for x in floor]
    need = [max(a * 0.155 + 0.28 - f, 0) for a, f in zip(amount, floor)]
    spare = total - sum(floor)
    scale = min(1, spare / sum(need)) if sum(need) else 0
    widths = [f + scale * x for f, x in zip(floor, need)]
    return [w * total / sum(widths) for w in widths]


def format_table(table):
    rows = [[c.text for c in r.cells] for r in table.rows]
    columns = len(rows[0])
    size = 8.5 if columns <= 6 else 7.5
    widths = column_widths(rows, WIDTH * (8.5 / size) if columns > 6 else WIDTH)
    widths = [w * WIDTH / sum(widths) for w in widths]
    table.alignment, table.autofit = WD_TABLE_ALIGNMENT.CENTER, False
    properties = table._tbl.tblPr
    for tag in ("w:tblBorders", "w:tblW", "w:tblCellMar"):
        for old in properties.findall(qn(tag)):
            properties.remove(old)
    properties.append(element("w:tblW", w_w=int(WIDTH * 567), w_type="dxa"))
    borders = element("w:tblBorders")
    for side, weight in (("top", 8), ("bottom", 8), ("insideH", 2)):
        borders.append(element(f"w:{side}", w_val="single", w_sz=weight, w_space=0, w_color="000000" if weight == 8 else "BFBFBF"))
    properties.append(borders)
    margins = element("w:tblCellMar")
    for side in ("left", "right"):
        margins.append(element(f"w:{side}", w_w=95, w_type="dxa"))
    properties.append(margins)
    in_order(properties, ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc",
                          "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption"])
    for grid, w in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        grid.set(qn("w:w"), str(int(w * 567)))
    for i, row in enumerate(table.rows):
        row_properties = row._tr.get_or_add_trPr()
        row_properties.append(element("w:cantSplit"))
        if i == 0 and row_properties.find(qn("w:tblHeader")) is None:
            row_properties.append(element("w:tblHeader"))
        for cell, w in zip(row.cells, widths):
            cell.width = Cm(w)
            if i == 0:
                cell._tc.get_or_add_tcPr().append(element("w:shd", w_val="clear", w_color="auto", w_fill="F2F2F2"))
                in_order(cell._tc.tcPr, ["tcW", "gridSpan", "vMerge", "tcBorders", "shd", "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign"])
            for p in cell.paragraphs:
                f = p.paragraph_format
                f.space_before = f.space_after = Pt(1.5)
                f.line_spacing, f.first_line_indent = 1.0, Pt(0)
                f.keep_with_next = i < min(len(table.rows) - 1, 3)   # caption and first rows stay together
                for run in p.runs:
                    run.font.size = Pt(size)
                    if i == 0:
                        run.font.bold = True


def format_document(path, lang):
    doc = Document(path)
    for s in doc.sections:
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2.25)
        s.top_margin = s.bottom_margin = Cm(2.2)
        p = s.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        field = element("w:fldSimple", w_instr="PAGE")
        run = element("w:r")
        run.append(element("w:t"))
        field.append(run)
        p._p.append(field)
    names = {s.name: s for s in doc.styles}
    for name in ("Normal", "Body Text", "First Paragraph", "Compact"):
        if name in names:
            set_font(names[name], 11)
            names[name].paragraph_format.space_before = Pt(0)
            names[name].paragraph_format.space_after = Pt(6)
            names[name].paragraph_format.line_spacing = 1.15
    for level, size in ((1, 16), (2, 13.5), (3, 12), (4, 11)):
        if f"Heading {level}" in names:
            style = names[f"Heading {level}"]
            set_font(style, size, bold=True, italic=False)
            style.paragraph_format.space_before = Pt({1: 0, 2: 16, 3: 11, 4: 8}[level])
            style.paragraph_format.space_after = Pt(5)
            style.paragraph_format.keep_with_next = True
    language = names["Normal"].element.get_or_add_rPr()
    for old in language.findall(qn("w:lang")):
        language.remove(old)
    language.append(element("w:lang", w_val="ru-RU" if lang == "ru" else "en-GB"))

    references = False
    for p in doc.paragraphs:
        text = p.text
        if p._p.findall(".//" + qn("w:drawing")):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
        elif text.startswith(("Таблица ", "Table ")) and p.runs and p.runs[0].bold:
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(8)
            for r in p.runs:
                r.font.size = Pt(10)
        elif (text.startswith(("Рисунок ", "Figure ")) and p.runs and p.runs[0].italic) or \
                text.startswith(("Источник:", "Источники:", "Source:", "Sources:", "Примечание:", "Note:")):
            p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(3), Pt(10)
            for r in p.runs:
                r.font.size = Pt(9)
        elif p.style.name.startswith("Heading"):
            references = text in ("Список литературы", "References")
        elif references:
            p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(0.9), Cm(-0.9)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.0
            for r in p.runs:
                r.font.size = Pt(10)
    for shape in doc.inline_shapes:
        ratio = shape.height / shape.width
        shape.width = Cm(WIDTH)
        shape.height = int(Cm(WIDTH) * ratio)
    for table in doc.tables:
        format_table(table)
    doc.core_properties.author = "Zarina Nurzhanova, Ayagoz Khamzina, Nurkhat Zhakiyev"
    doc.core_properties.title = doc.paragraphs[0].text
    doc.save(path)


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for source, (target, lang) in FILES.items():
        subprocess.run(["pandoc", ROOT / "docs" / source, "-f", "markdown-implicit_figures-auto_identifiers", "-t", "docx",
                        "--resource-path", ROOT / "docs", "-o", OUT / target], check=True)
        format_document(OUT / target, lang)
        print(f"outputs/article/{target}")


if __name__ == "__main__":
    build()
