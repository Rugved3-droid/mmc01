"""Assemble the complete Computational Toxicology submission folder.

Elsevier wants the manuscript as an editable single-column Word file with the
figures supplied separately, highlights as their own file with "highlights" in
the name, a graphical abstract as its own file, and the competing-interest
declaration as a separate .docx. This script produces all of them from
paper/comptox/manuscript.md and the frozen analysis outputs.

Usage: python -I src/build_comptox.py
Writes: paper/comptox/submission/
"""
import pathlib
import re
import shutil

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parents[1]
CTX = ROOT / "paper" / "comptox"
FIG = ROOT / "results" / "figures"
OUT = CTX / "submission"

FIGURES = [("Fig. 1", FIG / "fig1_proximity_heatmap.png"),
           ("Fig. 2", FIG / "fig2_gate3_positive_control.png"),
           ("Fig. 3", FIG / "fig3_gate4_specificity.png"),
           ("Fig. 4", FIG / "fig4_direction_sensitivity.png")]

INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+?`)")
TAGS = re.compile(r"</?(sub|sup|em|strong|i|b)>")
SUB = re.compile(r"<sub>(.+?)</sub>")
SUP = re.compile(r"<sup>(.+?)</sup>")


def base_doc(size=11, spacing=2.0):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = st.paragraph_format
    pf.line_spacing = spacing
    pf.space_after = Pt(0)
    return doc


def add_page_numbers(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for instr in ("begin", "PAGE", "end"):
        el = OxmlElement("w:fldChar") if instr != "PAGE" else OxmlElement("w:instrText")
        if instr == "PAGE":
            el.set(qn("xml:space"), "preserve")
            el.text = " PAGE "
        else:
            el.set(qn("w:fldCharType"), instr)
        run._r.append(el)


def add_line_numbers(section):
    """Continuous line numbers: reviewers of computational work ask for them."""
    ln = OxmlElement("w:lnNumType")
    ln.set(qn("w:countBy"), "1")
    ln.set(qn("w:restart"), "continuous")
    ln.set(qn("w:distance"), "360")
    section._sectPr.append(ln)


def write_runs(par, text):
    """Emit text with **bold**, *italic*, `code`, <sub> and <sup> honoured."""
    pieces = []
    for chunk in re.split(r"(<sub>.+?</sub>|<sup>.+?</sup>)", text):
        if not chunk:
            continue
        if chunk.startswith("<sub>"):
            pieces.append(("sub", SUB.match(chunk).group(1)))
        elif chunk.startswith("<sup>"):
            pieces.append(("sup", SUP.match(chunk).group(1)))
        else:
            pieces.append(("text", chunk))
    for kind, chunk in pieces:
        if kind in ("sub", "sup"):
            r = par.add_run(TAGS.sub("", chunk).replace("\\*", "*"))
            if kind == "sub":
                r.font.subscript = True
            else:
                r.font.superscript = True
            continue
        chunk = TAGS.sub("", chunk).replace("\\*", "*")
        for piece in INLINE.split(chunk):
            if not piece:
                continue
            if piece.startswith("**") and piece.endswith("**"):
                par.add_run(piece[2:-2]).bold = True
            elif piece.startswith("*") and piece.endswith("*") and len(piece) > 2:
                par.add_run(piece[1:-1]).italic = True
            elif piece.startswith("`") and piece.endswith("`"):
                r = par.add_run(piece[1:-1])
                r.font.name = "Consolas"
                r.font.size = Pt(9)
            else:
                par.add_run(piece)


def add_table(doc, rows):
    header = [c.strip() for c in rows[0].strip("|").split("|")]
    body = [[c.strip() for c in r.strip("|").split("|")] for r in rows[2:]]
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        write_runs(cell.paragraphs[0], h)
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for r in body:
        cells = t.add_row().cells
        for i, v in enumerate(r[:len(header)]):
            cells[i].text = ""
            write_runs(cells[i].paragraphs[0], v)
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1.0
                for run in p.runs:
                    run.font.size = Pt(8.5)
    doc.add_paragraph()


def md_to_docx(md_path, dest, size=11, spacing=2.0, numbered=True, title0=True):
    doc = base_doc(size, spacing)
    add_page_numbers(doc.sections[0])
    if numbered:
        add_line_numbers(doc.sections[0])
    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if (line.startswith("|") and i + 1 < len(lines)
                and set(lines[i + 1].replace("|", "").strip()) <= set("-: ")):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            add_table(doc, block)
            continue
        if line.startswith("#### "):
            doc.add_heading(TAGS.sub("", line[5:]), level=4)
        elif line.startswith("### "):
            doc.add_heading(TAGS.sub("", line[4:]), level=3)
        elif line.startswith("## "):
            doc.add_heading(TAGS.sub("", line[3:]), level=2)
        elif line.startswith("# "):
            if title0:
                h = doc.add_heading("", level=0)
                write_runs(h, line[2:])
                h.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif line.strip() == "---" or line.startswith("```"):
            pass
        elif re.match(r"^\d+\.\s", line):
            p = doc.add_paragraph(style="List Number")
            write_runs(p, re.sub(r"^\d+\.\s", "", line))
        elif line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            write_runs(p, line[2:])
        elif line.strip():
            p = doc.add_paragraph()
            write_runs(p, line)
        else:
            doc.add_paragraph()
        i += 1
    doc.save(dest)


def tsv_to_docx(paths, dest, title):
    doc = base_doc(9, 1.0)
    doc.add_heading(title, level=1)
    for p in paths:
        doc.add_heading(p.stem.replace("_", " "), level=2)
        rows = [l.split("\t") for l in
                p.read_text(encoding="utf-8").splitlines() if l.strip()]
        t = doc.add_table(rows=1, cols=len(rows[0]))
        t.style = "Table Grid"
        for i, h in enumerate(rows[0]):
            c = t.rows[0].cells[i]
            c.text = ""
            c.paragraphs[0].add_run(h.replace("_", " ")).bold = True
        for r in rows[1:]:
            cells = t.add_row().cells
            for i, v in enumerate(r[:len(rows[0])]):
                cells[i].text = v
        for row in t.rows:
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.line_spacing = 1.0
                    for run in par.runs:
                        run.font.size = Pt(7)
        doc.add_paragraph()
    doc.save(dest)


DECLARATION = """Declaration of competing interest

Manuscript title: Pre-registered interactome analysis of four cancer-therapy cardiotoxicity mechanisms, with deterministic verification of an AI-assisted pipeline

The authors whose names are listed immediately below certify that they have NO affiliations with or involvement in any organization or entity with any financial interest (such as honoraria; educational grants; participation in speakers' bureaus; membership, employment, consultancies, stock ownership, or other equity interest; and expert testimony or patent-licensing arrangements), or non-financial interest (such as personal or professional relationships, affiliations, knowledge or beliefs) in the subject matter or materials discussed in this manuscript.

Rugved Parmar
Md Fahim
Adam Budzikowski

No author holds an editorial or advisory-board role with Computational Toxicology.

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

Author signatures are not required by the journal for this declaration."""


def extract(md, start_marker, end_marker):
    body = md.split(start_marker, 1)[1].split(end_marker, 1)[0]
    return [l.rstrip() for l in body.strip().splitlines()]


def build_abstract_and_titlepage(md_path):
    """Elsevier item types often include a standalone 'Abstract' and a
    'Title Page'. The abstract item wants the abstract TEXT; the graphical
    abstract is a separate, explicitly named item."""
    md = md_path.read_text(encoding="utf-8")
    title = md.splitlines()[0].lstrip("# ").strip()

    # ---- Abstract.docx and Abstract.txt
    abs_lines = extract(md, "## Abstract", "## 1. Introduction")
    doc = base_doc(11, 1.5)
    h = doc.add_heading("", level=1)
    write_runs(h, "Abstract")
    plain = []
    for line in abs_lines:
        if not line.strip():
            continue
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(8)
        write_runs(par, line)
        plain.append(TAGS.sub("", line).replace("**", "").replace("\\*", "*"))
    doc.save(OUT / "Abstract.docx")
    (OUT / "Abstract.txt").write_text("\n\n".join(plain) + "\n", encoding="utf-8")

    # ---- TitlePage.docx
    tp = base_doc(11, 1.5)
    t = tp.add_heading("", level=0)
    write_runs(t, title)
    for line in extract(md, "**Article type:**", "## Abstract"):
        if not line.strip():
            tp.add_paragraph()
            continue
        par = tp.add_paragraph()
        write_runs(par, line)
    for extra in (
            "Funding: This research did not receive any specific grant from "
            "funding agencies in the public, commercial, or not-for-profit sectors.",
            "Declaration of competing interest: The authors declare that they "
            "have no known competing financial interests or personal "
            "relationships that could have appeared to influence the work "
            "reported in this paper.",
            "Data availability: archived at https://doi.org/10.5281/zenodo.25547575 "
            "(concept DOI) and https://github.com/Rugved3-droid/mmc01."):
        q = tp.add_paragraph()
        q.paragraph_format.space_before = Pt(8)
        q.add_run(extra)
    tp.save(OUT / "TitlePage.docx")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    md_to_docx(CTX / "manuscript.md", OUT / "Manuscript.docx",
               size=11, spacing=2.0, numbered=True)
    build_abstract_and_titlepage(CTX / "manuscript.md")
    md_to_docx(CTX / "cover_letter.md", OUT / "CoverLetter.docx",
               size=11, spacing=1.15, numbered=False, title0=False)
    md_to_docx(CTX / "highlights.md", OUT / "Highlights.docx",
               size=11, spacing=1.15, numbered=False)

    d = base_doc(11, 1.15)
    for para in DECLARATION.split("\n\n"):
        p = d.add_paragraph()
        p.add_run(para)
        p.paragraph_format.space_after = Pt(8)
    d.paragraphs[0].runs[0].bold = True
    d.save(OUT / "DeclarationOfCompetingInterest.docx")

    sup = CTX / "supplementary"
    tsv_to_docx(sorted(sup.glob("TableS*.tsv")),
                OUT / "SupplementaryTables.docx", "Supplementary Tables")
    notes = base_doc(10, 1.15)
    for note in sorted(sup.glob("Note*.md")):
        for line in note.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                notes.add_heading(line[3:], level=2)
            elif line.startswith("# "):
                notes.add_heading(line[2:], level=1)
            elif line.startswith("|") or line.startswith("```"):
                p = notes.add_paragraph()
                r = p.add_run(line)
                r.font.name = "Consolas"
                r.font.size = Pt(8)
            elif line.strip():
                p = notes.add_paragraph()
                write_runs(p, line)
            else:
                notes.add_paragraph()
        notes.add_page_break()
    notes.save(OUT / "SupplementaryNotes.docx")

    for n, (_, path) in enumerate(FIGURES, start=1):
        if path.exists():
            shutil.copy2(path, OUT / f"Fig{n}.png")
    ga = FIG / "graphical_abstract.png"
    if ga.exists():
        shutil.copy2(ga, OUT / "GraphicalAbstract.png")
    for p in sorted(sup.glob("TableS*.tsv")):
        shutil.copy2(p, OUT / p.name)

    print(f"submission folder: {OUT}\n")
    total = 0
    for f in sorted(OUT.iterdir()):
        kb = max(1, f.stat().st_size // 1024)
        total += kb
        print(f"  {f.name:<38} {kb:>6} KB")
    print(f"  {'TOTAL':<38} {total:>6} KB")


if __name__ == "__main__":
    main()
