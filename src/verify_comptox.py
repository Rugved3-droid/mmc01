"""Audit every quantitative claim in the Computational Toxicology manuscript
against the result and audit files, plus the journal's formatting constraints.
Fails loudly.

Usage: python -I src/verify_comptox.py
"""
import collections
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results"
AUD = ROOT / "audit"
CFG = ROOT / "config"
CTX = ROOT / "paper" / "comptox"
PAPER = CTX / "manuscript.md"

text = PAPER.read_text(encoding="utf-8")
norm = (text.replace("\u2212", "-").replace("\u2013", "-")
            .replace("\u2014", "-").replace("\u2019", "'"))
checks, fails = [], []


def check(name, expected, as_str=None):
    if as_str is not None:
        forms = [as_str]
    elif isinstance(expected, float):
        forms = [str(expected)] + [f"{expected:.{d}f}" for d in (5, 4, 3, 2)]
        forms += [f.lstrip("-") for f in forms if f.startswith("-")]
    elif isinstance(expected, int):
        forms = [f"{expected:,}", str(expected)]
    else:
        forms = [str(expected)]
    hit = next((f for f in forms if f in norm), None)
    checks.append((name, hit or forms[0], hit is not None))
    if hit is None:
        fails.append((name, " | ".join(dict.fromkeys(forms))))


def require(name, cond, detail=""):
    checks.append((name, detail or ("ok" if cond else "FAIL"), bool(cond)))
    if not cond:
        fails.append((name, detail))


# ----------------------------------------------------------- integrity hashes
def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


out_hash = sha_file(ROOT / "sealed" / "outcomes.json")
check("sealed outcomes sha256", out_hash)
check("predictions sha256", hashlib.sha256(
    (RES / "predictions.json").read_text(encoding="utf-8").encode()).hexdigest())
check("modules sha256", hashlib.sha256(
    (CFG / "modules.yaml").read_text(encoding="utf-8").encode()).hexdigest())
rec = [l.split(":", 1)[1].strip() for l in
       (ROOT / "sealed" / "OUTCOMES_HASH.txt").read_text(encoding="utf-8").splitlines()
       if l.startswith("outcomes.json sha256:")][0]
require("seal integrity", rec == out_hash, f"{rec[:12]} vs {out_hash[:12]}")

# ----------------------------------------------------------------- graph sizes
gs = {g["threshold"]: g for g in json.loads((RES / "graph_stats.json").read_text())}
for thr in (400, 700, 900):
    check(f"LCC nodes {thr}", gs[thr]["lcc_nodes"])
    check(f"LCC edges {thr}", gs[thr]["lcc_edges_undirected"])

# -------------------------------------------------------------------- modules
ms = json.loads((RES / "module_stats.json").read_text())["modules"]
check("total module-source entries", sum(s["n_seed_sources"] for s in ms.values()))
for mid, n in (("M1", 34), ("M2", 15), ("M3", 13), ("M4", 15)):
    require(f"{mid} size in LCC700", ms[mid]["n_in_lcc"]["700"] == n,
            f"expected {n}, got {ms[mid]['n_in_lcc']['700']}")

# ---------------------------------------------------------------------- gates
g = json.loads((RES / "gates.json").read_text())
g3, g4, g1 = (g["gate3_positive_control"], g["gate4_negative_control"],
              g["gate1_target_coverage"])
check("gate3 z", g3["dexrazoxane_M1_z"])
check("gate3 cutoff", g3["top_quartile_cutoff_z"])
check("gate3 percentile", f"{g3['percentile_of_all_z']}")
check("median direction coverage", g1["median_direction_coverage"])
for v in g4["violations"]:
    check(f"gate4 {v['module']} z", v["z"])
require("gate verdicts as recorded",
        g3["verdict"] == "PASS" and g4["verdict"] == "FAIL",
        f"{g3['verdict']}/{g4['verdict']}")
require("16/16 protectants mapped", g1["n_protectants_mapped_in_lcc"] == 16,
        str(g1["n_protectants_mapped_in_lcc"]))

# -------------------------------------------------------- verification audits
ea = json.loads((AUD / "extraction_audit.json").read_text(encoding="utf-8"))
es = ea["summary"]
check("declared gene-source citations", es["declared_gene_source_citations"])
check("citations confirmed", es["citations_confirmed_in_full_text"])
check("module genes total", es["genes_total"])
require("all citations confirmed",
        es["citations_confirmed_in_full_text"] == es["declared_gene_source_citations"],
        f"{es['citations_confirmed_in_full_text']}/{es['declared_gene_source_citations']}")
require("all genes keep two sources",
        es["genes_with_two_or_more_confirmed_sources"] == es["genes_total"],
        f"{es['genes_with_two_or_more_confirmed_sources']}/{es['genes_total']}")
require("34 seed articles read in full text", ea["n_sources_read"] == 34,
        str(ea["n_sources_read"]))
extras = [m["n_symbols_in_two_or_more_sources_not_in_module"]
          for m in ea["modules"].values()]
check("recall range low", min(extras))
check("recall range high", max(extras))

ta = json.loads((AUD / "target_audit.json").read_text(encoding="utf-8"))["summary"]
require("every agent reproduced",
        ta["n_agents_audited"] == ta["n_agents_agreeing_with_analysis"],
        f"{ta['n_agents_agreeing_with_analysis']}/{ta['n_agents_audited']}")
check("agents audited", ta["n_agents_audited"])
require("the six base-name agents are named",
        all(d in norm for d in ta["protectants_with_no_dgidb_row_under_base_name"]),
        str(ta["protectants_with_no_dgidb_row_under_base_name"]))
require("six agents stated as six",
        ta["n_protectants_with_no_base_name_row"] == 6,
        str(ta["n_protectants_with_no_base_name_row"]))

sens = json.loads((AUD / "sensitivity_audit.json").read_text(encoding="utf-8"))
A = sens["A_directed_edge_restriction"]
check("dexrazoxane M1 directional z", A["dexrazoxane|M1"]["z_directional_only"])
check("levothyroxine M2 directional z", A["levothyroxine|M2"]["z_directional_only"])
check("levothyroxine M3 directional z", A["levothyroxine|M3"]["z_directional_only"])
B = sens["B_negative_control_composition"]
require("Gate 4 passes without levothyroxine",
        B["levothyroxine_removed"]["verdict"] == "PASS",
        B["levothyroxine_removed"]["verdict"])
require("Gate 4 passes with finasteride",
        B["levothyroxine_replaced_by_finasteride"]["verdict"] == "PASS",
        B["levothyroxine_replaced_by_finasteride"]["verdict"])
C = sens["C_module_membership_PDGFRB"]["pairs"]
deltas = sorted(abs(r["delta"]) for r in C.values())
require("PDGFRB deltas quoted as a range",
        f"{deltas[0]:.2f}" in norm and f"{deltas[-1]:.2f}" in norm,
        f"{deltas[0]:.2f}-{deltas[-1]:.2f}")

pa_path = AUD / "proximity_audit.json"
if pa_path.exists():
    pa = json.loads(pa_path.read_text(encoding="utf-8"))
    require("rebuilt LCC node count agrees", pa["graph"]["nodes_agree"],
            f"{pa['graph']['audit_lcc_nodes']} vs {pa['graph']['analysis_lcc_nodes']}")
    require("rebuilt LCC edge count agrees", pa["graph"]["edges_agree"],
            f"{pa['graph']['audit_lcc_edges']} vs {pa['graph']['analysis_lcc_edges']}")
    for key, r in pa["pairs"].items():
        a = r.get("analysis_record") or {}
        if a:
            require(f"d_c reproduced {key}",
                    abs(r["observed_d_c"] - a["d_closest"]) < 1e-9,
                    f"{r['observed_d_c']} vs {a['d_closest']}")
else:
    fails.append(("proximity audit", "audit/proximity_audit.json missing"))

# ------------------------------------------------------- journal constraints
abstract = text.split("## Abstract", 1)[1].split("**Keywords", 1)[0].strip()
n_abs = len(abstract.split())
require("abstract <= 250 words", n_abs <= 250, f"{n_abs} words")
kw = [k.strip() for k in
      text.split("**Keywords:**", 1)[1].split("\n", 1)[0].split(";") if k.strip()]
require("1-7 keywords", 1 <= len(kw) <= 7, f"{len(kw)}: {kw}")

hl = [l[2:].strip() for l in
      (CTX / "highlights.md").read_text(encoding="utf-8").splitlines()
      if l.startswith("- ")]
require("3-5 highlights", 3 <= len(hl) <= 5, str(len(hl)))
for h in hl:
    require(f"highlight <= 85 chars ({len(h)})", len(h) <= 85, h)

# references: every [n] cited exists, every listed reference is cited
ref_block = text.split("\n## References", 1)[1].split("\n## Figure captions", 1)[0]
listed = sorted(int(m.group(1)) for m in
                re.finditer(r"^(\d+)\.\s", ref_block, re.M))
body = text.split("## 1. Introduction", 1)[1].split("\n## References", 1)[0]
cited = set()
for m in re.finditer(r"\[(\d+(?:[,-]\s?\d+)*)\]", body):
    for part in m.group(1).split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            cited.update(range(int(a), int(b) + 1))
        else:
            cited.add(int(part))
require("reference numbers are contiguous from 1",
        listed == list(range(1, len(listed) + 1)), str(listed[:5]))
require("every listed reference is cited",
        not (set(listed) - cited), str(sorted(set(listed) - cited)))
require("every cited reference is listed",
        not (cited - set(listed)), str(sorted(cited - set(listed))))
dups = [k for k, v in collections.Counter(
    re.findall(r"https://doi\.org/\S+?(?=\.$|\.\n|\s|$)", ref_block)).items() if v > 1]
require("no duplicate DOIs in the reference list", not dups, str(dups))

# placeholders. One is expected to remain until the author mints the archive
# DOI; it is reported as an open item rather than as a failure.
OPEN = []
ph = [x for x in re.findall(r"@@\w+@@|\[[A-Z][A-Z ]{6,}\]", text) if x not in OPEN]
require("no unresolved placeholders", not ph, str(ph))
open_items = [x for x in OPEN if x in text]

# the archive DOI must be present and must be the concept DOI
require("concept DOI in Data availability",
        "10.5281/zenodo.25547575" in text, "concept DOI")
require("version DOI recorded too",
        "10.5281/zenodo.25547576" in text, "version DOI")

# supplementary files present
for f in ("TableS1_drug_targets.tsv", "TableS2_module_genes.tsv",
          "TableS3_seed_sources.tsv", "TableS4_per_target_evidence.tsv",
          "TableS5_sensitivity.tsv", "NoteS1_extraction_adjudications.md",
          "NoteS2_verification_report.md"):
    require(f"supplementary {f}", (CTX / "supplementary" / f).exists())

# ------------------------------------------------------------------- report
print(f"{'CHECK':<46} {'VALUE':<34} OK")
for name, val, ok in checks:
    print(f"{name:<46} {str(val)[:34]:<34} {'yes' if ok else 'NO'}")
print(f"\n{len(checks)} checks, {len(fails)} failures, "
      f"abstract {n_abs} words, {len(listed)} references, {len(hl)} highlights")
if fails:
    print("\nFAILURES:")
    for name, detail in fails:
        print(f"  {name}: {detail}")
    sys.exit(1)
if open_items:
    print("\nOPEN ITEMS FOR THE AUTHOR (not failures):")
    for x in open_items:
        print(f"  {x}")
print("\nALL CHECKS PASS")
