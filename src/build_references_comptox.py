"""Rebuild references 8-41 (the module seed articles) in Elsevier numbered
style from the publisher full-text XML retrieved for the verification audit,
so that every author list, title, journal, year, volume, pagination and DOI in
the reference list comes from the article record rather than from a draft.

Prints the reference block; with --write it substitutes it into
paper/comptox/manuscript.md between the existing entries 8 and 41.

Usage: python -I src/build_references_comptox.py [--write]
"""
import json
import pathlib
import re
import sys
import time
import unicodedata
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
FT = ROOT / "audit" / "fulltext"
MD = ROOT / "paper" / "comptox" / "manuscript.md"

# Journal title abbreviations (LTWA), keyed by the full title as the XML gives it.
ABBREV = {
    "Basic Res Cardiol": "Basic Res. Cardiol.",
    "Biomark Insights": "Biomark. Insights",
    "Biomedicines": "Biomedicines",
    "Blood Cancer J": "Blood Cancer J.",
    "Cardiol Plus": "Cardiol. Plus",
    "Cardiooncology": "Cardiooncology",
    "Cardiovasc Toxicol": "Cardiovasc. Toxicol.",
    "Cells": "Cells",
    "ESMO Open": "ESMO Open",
    "EXCLI J": "EXCLI J.",
    "Front Cardiovasc Med": "Front. Cardiovasc. Med.",
    "Front Oncol": "Front. Oncol.",
    "Front Pharmacol": "Front. Pharmacol.",
    "Genes Dis": "Genes Dis.",
    "Int J Biol Sci": "Int. J. Biol. Sci.",
    "Int J Mol Med": "Int. J. Mol. Med.",
    "Int J Mol Sci": "Int. J. Mol. Sci.",
    "J Cardiovasc Dev Dis": "J. Cardiovasc. Dev. Dis.",
    "J Pharm Health Care Sci": "J. Pharm. Health Care Sci.",
    "MedComm (2020)": "MedComm",
    "Metabolites": "Metabolites",
    "Rev Cardiovasc Med": "Rev. Cardiovasc. Med.",
    "Signal Transduct Target Ther": "Signal Transduct. Target. Ther.",
    "Toxics": "Toxics",
}


CACHE = ROOT / "audit" / "europepmc_records.json"
REST = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search"
        "?query=PMCID:{}&resultType=core&format=json")


def initials(name_part):
    out = []
    for part in re.split(r"[\s\-]+", name_part.strip()):
        if part:
            out.append(part[0].upper() + ".")
    return "".join(out)


SPECIAL = {"\u0142": "l", "\u0141": "L", "\u00f8": "o", "\u00d8": "O",
           "\u0111": "d", "\u0110": "D", "\u00e6": "ae", "\u00c6": "Ae",
           "\u00df": "ss", "\u0127": "h", "\u0131": "i",
           "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-",
           "\u2014": "-", "\u2212": "-", "\u2018": "'", "\u2019": "'",
           "\u201c": '"', "\u201d": '"'}


def deaccent(s):
    for k, v in SPECIAL.items():
        s = s.replace(k, v)
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn")


def fetch_records(pmcids):
    """One authoritative bibliographic record per article, cached on disk."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    for pmcid in pmcids:
        if pmcid in cache:
            continue
        with urllib.request.urlopen(REST.format(pmcid), timeout=60) as r:
            res = json.loads(r.read())["resultList"]["result"]
        if not res:
            raise SystemExit(f"no Europe PMC record for {pmcid}")
        cache[pmcid] = res[0]
        time.sleep(0.3)
    CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
    return cache


def record(rec):
    authors = []
    for a in rec.get("authorList", {}).get("author", []):
        ln = (a.get("lastName") or a.get("collectiveName") or "").strip()
        ini = (a.get("initials") or "").strip()
        if not ln:
            continue
        authors.append(f"{'.'.join(ini) + '.' if ini else ''} {ln}".strip())
    if not authors and rec.get("authorString"):
        for a in rec["authorString"].rstrip(".").split(", "):
            bits = a.split()
            authors.append(f"{initials(bits[-1])} {' '.join(bits[:-1])}"
                           if len(bits) > 1 else a)
    ji = rec.get("journalInfo", {})
    jt = ji.get("journal", {})
    journal = (jt.get("isoabbreviation") or jt.get("medlineAbbreviation")
               or jt.get("title") or "")
    return {"authors": authors,
            "title": (rec.get("title") or "").strip().rstrip("."),
            "journal": journal,
            "year": str(ji.get("yearOfPublication") or rec.get("pubYear") or ""),
            "volume": str(ji.get("volume") or ""),
            "pages": (rec.get("pageInfo") or "").strip(),
            "doi": (rec.get("doi") or "").strip()}


KEEP = {"HER2", "HER-2", "HER-2-positive", "HER2-positive", "ErbB", "ErbB2",
        "VEGF", "VEGF-A", "VEGF/VEGFR", "VEGFR", "CAR-T", "NRG-1", "NRG1",
        "TKI", "SGLT2", "HCC", "DNA", "RNA", "mTOR", "NF-kB", "AMPK",
        "PGC-1alpha", "QTc", "Review", "MedComm", "I", "II", "III"}


def sentence_case(title):
    """Sentence case, leaving acronyms and established capitalisations alone.
    Applied piece by piece across hyphens so that "Doxorubicin-Induced"
    becomes "doxorubicin-induced" and "HER-2-Positive" becomes
    "HER-2-positive"."""
    def fix_piece(piece, first):
        core = piece.strip("(),:;.?!\"'")
        if not core or core in KEEP or core.isupper() and len(core) > 1:
            return piece
        if any(ch.isdigit() for ch in core) and any(ch.isupper() for ch in core):
            return piece
        if first:
            return piece[0].upper() + piece[1:]
        return piece[0].lower() + piece[1:] if core[0].isupper() else piece

    words = title.split(" ")
    out = []
    for wi, w in enumerate(words):
        pieces = w.split("-")
        out.append("-".join(fix_piece(pc, wi == 0 and pi == 0)
                            for pi, pc in enumerate(pieces)))
    return " ".join(out)

def format_ref(n, r):
    au = ", ".join(r["authors"])
    jr = ABBREV.get(r["journal"], r["journal"])
    vol = f" {r['volume']}" if r["volume"] else ""
    return deaccent(f"{n}. {au}, {sentence_case(r['title'])}, {jr}{vol} "
                    f"({r['year']}) {r['pages']}. https://doi.org/{r['doi']}.")


def main():
    cfg = yaml.safe_load((ROOT / "config" / "modules.yaml").read_text(encoding="utf-8"))
    order, seen = [], set()
    for mid in ("M1", "M2", "M3", "M4"):
        for s in cfg["modules"][mid]["seed_sources"]:
            if s["pmcid"] not in seen:
                seen.add(s["pmcid"])
                order.append(s["pmcid"])
    cache = fetch_records(order)
    lines = []
    for i, pmcid in enumerate(order, start=8):
        r = record(cache[pmcid])
        missing = [k for k in ("authors", "title", "journal", "year", "doi")
                   if not r[k]]
        if missing:
            print(f"!! {pmcid} incomplete: {missing}", file=sys.stderr)
        lines.append(format_ref(i, r))
    block = "\n".join(lines)
    if "--write" in sys.argv:
        md = MD.read_text(encoding="utf-8")
        # anchor on the reference list itself, never on a bare "8." which
        # also begins a numbered limitation
        head = md.index("\n## References\n")
        start = md.index("\n8. ", head)
        end = md.index("\n\n## Figure captions")
        if not (head < start < end):
            raise SystemExit("reference block anchors are out of order")
        MD.write_text(md[:start] + "\n" + block + md[end:], encoding="utf-8")
        print(f"wrote {len(lines)} references into {MD}")
    else:
        print(block)


if __name__ == "__main__":
    main()
