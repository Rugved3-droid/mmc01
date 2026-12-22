"""Audit step 2: independent, deterministic re-extraction of the module genes.

The module gene lists were produced by a blinded large-language-model builder
reading the seed reviews (Methods 2.1, 2.3). This script re-checks that work
without any language model. It takes the frozen gene lists and their per-gene
source citations from config/modules.yaml, the publisher full-text XML fetched
by audit_fetch_fulltext.py, and the frozen HGNC complete set, and asks a purely
mechanical question of every declared gene-source citation:

    does the approved symbol, a previous symbol or an HGNC alias of this gene
    actually occur as a token in the text of that review?

Two quantities come out of it:

  precision  how many of the declared gene-source citations are confirmed as
             textual facts, and how many genes still satisfy the two-source
             rule on confirmed citations alone.
  recall     how many further HGNC symbols occur in two or more of a module's
             reviews but are absent from the module, i.e. the size of the set
             the builder's contextual adjudication removed.

The scanner reads whole article bodies minus the reference list, which is a
superset of what the builder was allowed to read (the builder excluded therapy,
prevention, diagnosis, biomarker and imaging sections, and several sources were
restricted to named sections). A confirmed citation is therefore necessary but
not sufficient evidence that the builder read it in an admissible section; an
unconfirmed citation is decisive evidence of an error.

Usage:  python -I src/audit_extraction.py
Writes: audit/extraction_audit.json, audit/extraction_audit.md
"""
import collections
import json
import pathlib
import re
import unicodedata
import xml.etree.ElementTree as ET

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
FT = ROOT / "audit" / "fulltext"
OUT = ROOT / "audit"

# Sections the protocol excluded from gene scanning (Methods 2.3). The pattern
# is applied to a section title from which the names of therapy classes have
# first been removed, so that a heading such as "Mechanisms of chemotherapy-
# induced cardiotoxicity" is not mistaken for a therapy section.
CLASS_WORDS = re.compile(
    r"chemotherap\w*|radiotherap\w*|immunotherap\w*|anticancer therap\w*|"
    r"targeted therap\w*|anti-?HER2 therap\w*|cancer therap\w*|"
    r"antitumou?r therap\w*|systemic therap\w*|anthracycline therap\w*", re.I)
EXCLUDE_TITLE = re.compile(
    r"\btherap|\btreatment|\bprevent|prophyla|cardioprotect|diagnos|biomarker|"
    r"\bimaging|echocardiograph|screening|surveillance|monitoring|management|"
    r"clinical trial|future direction|conclusion|reference", re.I)


def is_excluded(title: str) -> bool:
    return bool(EXCLUDE_TITLE.search(CLASS_WORDS.sub(" ", title)))

GREEK = {"\u03b1": "alpha", "\u03b2": "beta", "\u03b3": "gamma", "\u03b4": "delta",
         "\u03b5": "epsilon", "\u03ba": "kappa", "\u03bb": "lambda", "\u03bc": "mu",
         "\u03c3": "sigma", "\u03c9": "omega", "\u0391": "alpha", "\u0392": "beta"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for dash in "\u2010\u2011\u2012\u2013\u2014\u2212":
        s = s.replace(dash, "-")
    for g, r in GREEK.items():
        s = s.replace(g, r)
    return s.upper()


def tokens_of(text: str) -> collections.Counter:
    """Alphanumeric tokens, plus the hyphen/space-collapsed form of each
    hyphenated compound, so that TOP2B matches 'Top2-beta' written as
    'Top2-b' only through its HGNC aliases, never through a substring."""
    t = norm(text)
    counts = collections.Counter(re.findall(r"[A-Z0-9]+(?:[-/][A-Z0-9]+)*", t))
    out = collections.Counter()
    for tok, n in counts.items():
        out[tok] += n
        flat = tok.replace("-", "").replace("/", "")
        if flat != tok:
            out[flat] += n
        for piece in re.split(r"[-/]", tok):
            if len(piece) >= 3:
                out[piece] += n
    return out


def body_text(xml_path: pathlib.Path):
    """Return (whole_body_text, section_restricted_text, dropped_titles).

    Pass A (whole body) is everything the article says except its reference
    list: a superset of what the blinded builder was permitted to read, giving
    a confirmation test that cannot be failed for a reason of our own making.
    Pass B additionally drops the therapy, prevention, diagnosis, biomarker and
    imaging sections, reconstructing the protocol's own scanning rule.
    """
    root = ET.parse(xml_path).getroot()
    body = root.find(".//body")
    if body is None:
        return "", "", []
    whole, kept, dropped = [], [], []

    def title_of(sec):
        t = sec.find("title")
        return " ".join(t.itertext()).strip() if t is not None else ""

    def walk(node, admissible=True):
        for sec in node.findall("sec"):
            ttl = title_of(sec)
            ok = admissible and not (ttl and is_excluded(ttl))
            if admissible and not ok:
                dropped.append(ttl)
            walk(sec, ok)
            for el in sec:
                if el.tag not in ("sec", "title"):
                    txt = " ".join(el.itertext())
                    whole.append(txt)
                    if ok:
                        kept.append(txt)
    walk(body)
    for el in body:
        if el.tag != "sec":
            txt = " ".join(el.itertext())
            whole.append(txt)
            kept.append(txt)
    # abstract, tables, figure legends and abbreviation lists are the article's
    # own text and were admissible to the builder
    for tag in (".//abstract", ".//table-wrap", ".//fig", ".//glossary"):
        for el in root.findall(tag):
            txt = " ".join(el.itertext())
            whole.append(txt)
            kept.append(txt)
    return " ".join(whole), " ".join(kept), dropped


# ---------------------------------------------------------------- HGNC lexicon
def hgnc_lexicon():
    path = ROOT / "data" / "raw" / "hgnc_complete_set.txt"
    header = None
    sym2tok, tok2sym = {}, collections.defaultdict(set)
    stop = {"AND", "THE", "FOR", "NOT", "ALL", "CAN", "MAY", "WAS", "ARE", "HAS",
            "ONE", "TWO", "AGE", "AIM", "ARM", "CAD", "ICU", "MRI", "ECG", "LVEF",
            "SET", "TYPE", "CELL", "HEART", "ACID", "IRON", "IMPACT", "CAMP",
            "APC", "PET", "AGO", "MICE", "MAP", "BAD", "REST", "NODAL", "SHE",
            "CS", "ER", "HR", "MS", "PC", "CT", "AT", "IN", "OS"}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if header is None:
                header = {k: i for i, k in enumerate(f)}
                continue
            if f[header["status"]] != "Approved":
                continue
            if f[header["locus_group"]] != "protein-coding gene":
                continue
            sym = f[header["symbol"]].strip().upper()
            toks = {sym}
            for col in ("alias_symbol", "prev_symbol"):
                raw = f[header[col]] if header[col] < len(f) else ""
                for a in raw.strip('"').split("|"):
                    a = norm(a.strip())
                    if len(a) >= 3 and a not in stop:
                        toks.add(a)
                        toks.add(a.replace("-", ""))
            toks = {t for t in toks if len(t) >= 2 and t not in stop}
            sym2tok[sym] = toks
            for t in toks:
                tok2sym[t].add(sym)
    return sym2tok, tok2sym


# Hand-resolved spellings recorded in config/modules_draft.yaml, added so the
# mechanical scanner is not penalised for spellings HGNC does not list.
EXTRA = {
    "AKT1": {"AKT"}, "MAPK1": {"ERK", "ERK2", "P42MAPK"}, "MAPK3": {"ERK1"},
    "MAPK14": {"P38", "P38MAPK"}, "MAPK8": {"JNK", "SAPK"}, "DNM1L": {"DRP1"},
    "ATP2A2": {"SERCA", "SERCA2A", "SERCA2"}, "SLC8A1": {"NCX", "NCX1"},
    "PPARGC1A": {"PGC1ALPHA", "PGC1A"}, "PPARGC1B": {"PGC1BETA", "PGC1B"}, "PRKN": {"PARKIN", "PARK2"},
    "BNIP3L": {"NIX"}, "SLC40A1": {"FPN", "FPN1", "FERROPORTIN"},
    "TFRC": {"TFR1", "CD71"}, "CRYAB": {"HSPB5", "CRYAB", "ALPHABCRYSTALLIN"},
    "MAP1LC3B": {"LC3", "LC3B", "LC3II", "LC3I"}, "EIF2S1": {"EIF2ALPHA", "EIF2A"},
    "NFE2L2": {"NRF2"}, "NOS2": {"INOS"}, "YAP1": {"YAP"}, "HIF1A": {"HIF1"},
    "TOP2B": {"TOP2BETA", "TOPOISOMERASE2BETA", "TOPIIBETA", "TOP2B"},
    "TOP2A": {"TOP2ALPHA", "TOPIIALPHA"}, "ERBB2": {"HER2", "NEU"},
    "ERBB3": {"HER3"}, "ERBB4": {"HER4"}, "NRG1": {"NEUREGULIN1", "NRG1BETA"},
    "KDR": {"VEGFR2", "FLK1"}, "FLT1": {"VEGFR1"}, "FLT4": {"VEGFR3"},
    "VEGFA": {"VEGF", "VEGFA"}, "NOS3": {"ENOS"}, "TP53": {"P53"},
    "CDKN1A": {"P21"}, "GSK3B": {"GSK3BETA"}, "PRKAA2": {"AMPKALPHA2"},
    "SQSTM1": {"P62"}, "BECN1": {"BECLIN1"}, "CASP3": {"CASPASE3"},
    "CASP9": {"CASPASE9"}, "CYCS": {"CYTOCHROMEC"}, "SOD2": {"MNSOD"},
    "SOD1": {"CUZNSOD"}, "GPX4": {"GPX4"}, "SLC7A11": {"XCT"},
    "ACSL4": {"ACSL4"}, "FTH1": {"FERRITINHEAVYCHAIN"}, "HMOX1": {"HO1"},
    "NFKB1": {"NFKB", "NFKAPPAB"}, "RELA": {"P65"}, "PINK1": {"PINK1"},
    "MFN1": {"MFN1"}, "MFN2": {"MFN2"}, "OPA1": {"OPA1"},
    "PPARG": {"PPARGAMMA"}, "THRA": {"THRALPHA"}, "THRB": {"THRBETA"},
}


def main():
    cfg = yaml.safe_load((ROOT / "config" / "modules.yaml").read_text(encoding="utf-8"))
    sym2tok, tok2sym = hgnc_lexicon()

    # ---- read every source once
    src_tokens, src_tokens_b, dropped_sections = {}, {}, {}
    for mid, m in cfg["modules"].items():
        for s in m["seed_sources"]:
            p = FT / f"{s['pmcid']}.xml"
            if s["pmcid"] in src_tokens or not p.exists():
                continue
            whole, restricted, dropped = body_text(p)
            src_tokens[s["pmcid"]] = tokens_of(whole)
            src_tokens_b[s["pmcid"]] = tokens_of(restricted)
            dropped_sections[s["pmcid"]] = dropped

    report = {"modules": {}, "n_sources_read": len(src_tokens),
              "dropped_sections": dropped_sections}
    tot_cit = tot_ok = tot_gene = tot_gene_ok = 0
    tot_cit_b = tot_gene_ok_b = tot_cit_s = tot_gene_ok_s = 0
    recall_rows = []

    for mid, m in cfg["modules"].items():
        slot = {s["id"]: s["pmcid"] for s in m["seed_sources"]}
        genes = {}
        for gene, sids in m["genes"].items():
            gsym = gene.upper()
            toks = set(sym2tok.get(gsym, {gsym})) | EXTRA.get(gsym, set())
            toks = {t for t in toks if len(t) >= 2}
            # strict lexicon: drop any token that HGNC also lists for a
            # different approved symbol, and which this study has not resolved
            # by hand, so that e.g. "PDGFR" cannot confirm PDGFRB when the
            # review in fact wrote PDGFR-alpha
            strict = {t for t in toks
                      if t == gsym or t in EXTRA.get(gsym, set())
                      or len(tok2sym.get(t, {gsym})) == 1}
            conf, unconf, conf_b, conf_s = [], [], 0, 0
            for sid in sids:
                pmcid = slot.get(sid)
                tk = src_tokens.get(pmcid)
                if tk is None:
                    unconf.append({"source": sid, "pmcid": pmcid, "why": "no full text"})
                    continue
                hit = sorted(t for t in toks if tk.get(t))
                (conf if hit else unconf).append(
                    {"source": sid, "pmcid": pmcid, "tokens": hit[:4]} if hit
                    else {"source": sid, "pmcid": pmcid, "why": "symbol absent"})
                if any(src_tokens_b[pmcid].get(t) for t in toks):
                    conf_b += 1
                if any(tk.get(t) for t in strict):
                    conf_s += 1
            genes[gsym] = {
                "declared_sources": len(sids),
                "confirmed_sources": len(conf),
                "confirmed_sources_section_restricted": conf_b,
                "confirmed_sources_unambiguous_symbols": conf_s,
                "two_source_rule_confirmed": len(conf) >= 2,
                "two_source_rule_confirmed_section_restricted": conf_b >= 2,
                "two_source_rule_confirmed_unambiguous": conf_s >= 2,
                "confirmed": conf, "unconfirmed": unconf,
            }
            tot_cit += len(sids)
            tot_ok += len(conf)
            tot_gene += 1
            tot_gene_ok += len(conf) >= 2
            tot_cit_b += conf_b
            tot_gene_ok_b += conf_b >= 2
            tot_cit_s += conf_s
            tot_gene_ok_s += conf_s >= 2

        # recall: symbols in >=2 of this module's sources that are not in the module
        pmcids = [slot[s] for s in slot if slot[s] in src_tokens]
        hitcount = collections.Counter()
        for pmcid in set(pmcids):
            tk = src_tokens[pmcid]
            seen = set()
            for t in tk:
                for sym in tok2sym.get(t, ()):
                    seen.add(sym)
            for sym in seen:
                hitcount[sym] += 1
        declared = {g.upper() for g in m["genes"]}
        extra = sorted(s for s, n in hitcount.items() if n >= 2 and s not in declared)
        recall_rows.append((mid, len(declared), len(extra)))
        report["modules"][mid] = {
            "n_sources": len(slot), "n_sources_with_fulltext": len(set(pmcids)),
            "genes": genes,
            "n_symbols_in_two_or_more_sources_not_in_module": len(extra),
            "symbols_in_two_or_more_sources_not_in_module": extra,
        }

    report["summary"] = {
        "declared_gene_source_citations": tot_cit,
        "citations_confirmed_in_full_text": tot_ok,
        "citation_confirmation_rate": round(tot_ok / tot_cit, 4) if tot_cit else None,
        "genes_total": tot_gene,
        "genes_with_two_or_more_confirmed_sources": tot_gene_ok,
        "citations_confirmed_section_restricted": tot_cit_b,
        "genes_with_two_or_more_confirmed_sources_section_restricted": tot_gene_ok_b,
        "citations_confirmed_unambiguous_symbols": tot_cit_s,
        "genes_with_two_or_more_confirmed_sources_unambiguous": tot_gene_ok_s,
    }
    (OUT / "extraction_audit.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")

    # markdown summary
    L = ["# Independent deterministic re-extraction audit", "",
         f"Sources read in full text: {report['n_sources_read']}", "",
         "| module | genes | declared citations | confirmed | genes with >=2 confirmed |",
         "|---|---|---|---|---|"]
    for mid, mr in report["modules"].items():
        c = sum(g["declared_sources"] for g in mr["genes"].values())
        k = sum(g["confirmed_sources"] for g in mr["genes"].values())
        ok = sum(g["two_source_rule_confirmed"] for g in mr["genes"].values())
        L.append(f"| {mid} | {len(mr['genes'])} | {c} | {k} | {ok}/{len(mr['genes'])} |")
    L += ["", f"**Overall: {tot_ok}/{tot_cit} citations confirmed "
              f"({100*tot_ok/tot_cit:.1f}%); {tot_gene_ok}/{tot_gene} genes retain "
              f"two or more confirmed naming sources.**", "",
          "## Unconfirmed citations", ""]
    for mid, mr in report["modules"].items():
        for g, gr in mr["genes"].items():
            for u in gr["unconfirmed"]:
                L.append(f"- {mid} {g} <- {u['source']} ({u['pmcid']}): {u['why']}")
    L += ["", "## Symbols reaching two sources but excluded by the builder", ""]
    for mid, n, e in recall_rows:
        L.append(f"- {mid}: {n} genes in module, {e} further HGNC symbols "
                 f"token-present in >=2 of its sources")
    (OUT / "extraction_audit.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:40]))
    print(f"\nwrote {OUT/'extraction_audit.json'}")


if __name__ == "__main__":
    main()
