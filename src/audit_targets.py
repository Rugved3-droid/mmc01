"""Audit step 3: independent re-derivation of every drug-target set.

Written against the frozen DGIdb file and the frozen HGNC complete set only,
without reusing build_targets.py, and compared edge by edge with the target
sets the analysis actually used (results/targets.json). It reports, per agent:
the DGIdb rows matched by the pre-specified allow-list of spellings, the
resulting HGNC-approved symbols, which of them lie in the STRING 700 largest
connected component, the fraction of rows that state a direction, and any
disagreement with the analysis file.

It also answers the Methods/Results coverage question explicitly: for each of
the 16 cardioprotectants, whether DGIdb holds any row under the agent's base
name alone, and if not, which allow-listed spelling supplies its targets.

Usage:  python -I src/audit_targets.py
Writes: audit/target_audit.json, audit/target_audit.md, audit/TableS1.tsv
"""
import collections
import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "audit"
DIRECTIONAL = None  # resolved below from the data itself


def hgnc_map():
    """approved-symbol lexicon: any symbol / prev / alias -> approved symbol."""
    path = ROOT / "data" / "raw" / "hgnc_complete_set.txt"
    header, approved, lex = None, set(), {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if header is None:
                header = {k: i for i, k in enumerate(f)}
                continue
            if f[header["status"]] != "Approved":
                continue
            sym = f[header["symbol"]].strip().upper()
            approved.add(sym)
            lex.setdefault(sym, sym)
            for col in ("prev_symbol", "alias_symbol"):
                for a in f[header[col]].strip('"').split("|"):
                    a = a.strip().upper()
                    if a and a not in approved:
                        lex.setdefault(a, sym)
    for s in approved:
        lex[s] = s
    return lex


def lcc_nodes():
    g = json.loads((ROOT / "results" / "graph_700.json").read_text(encoding="utf-8"))
    for key in ("lcc_nodes", "nodes", "lcc"):
        if isinstance(g.get(key), list):
            return set(g[key])
    raise SystemExit(f"cannot find node list in graph_700.json; keys={list(g)[:10]}")


def main():
    tj = json.loads((ROOT / "results" / "targets.json").read_text(encoding="utf-8"))
    lex = hgnc_map()
    nodes = lcc_nodes()

    spellings = {}
    for group in ("protectants", "negative_controls"):
        for drug, rec in tj[group].items():
            spellings[drug] = (group, [s.upper() for s in rec["accepted_spellings"]])

    # one DGIdb spelling may be allow-listed by more than one agent (VALSARTAN
    # belongs both to valsartan and to the sacubitril/valsartan combination)
    want = collections.defaultdict(list)
    for d, (_, sp) in spellings.items():
        for s in sp:
            want[s].append(d)
    rows = collections.defaultdict(list)
    base_name_hits = collections.Counter()
    with open(ROOT / "data" / "raw" / "dgidb_interactions.tsv",
              encoding="utf-8", errors="replace", newline="") as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        for r in rd:
            dn = (r["drug_name"] or "").strip().upper()
            for d in want.get(dn, ()):
                rows[d].append(r)
            # separate question: does the bare base name appear at all?
            for drug in spellings:
                if dn == drug.upper():
                    base_name_hits[drug] += 1

    audit, disagree = {}, []
    s1 = [["agent", "role", "accepted_spellings", "dgidb_rows",
           "base_name_in_dgidb", "spelling_supplying_targets",
           "targets_mapped", "targets_in_lcc700", "direction_coverage",
           "target_symbols_in_lcc700"]]

    for drug, (group, sp) in spellings.items():
        rr = rows.get(drug, [])
        mapped, unmapped, provenance = set(), set(), collections.defaultdict(list)
        directional = set()
        for r in rr:
            raw = (r["gene_name"] or r["gene_claim_name"] or "").strip().upper()
            sym = lex.get(raw)
            if sym is None:
                unmapped.add(raw)
                continue
            mapped.add(sym)
            provenance[sym].append((r["interaction_source_db_name"],
                                    r["interaction_type"]))
            if (r["interaction_type"] or "NULL").strip().upper() not in ("", "NULL", "N/A"):
                directional.add(sym)
        in_lcc = sorted(s for s in mapped if s in nodes)
        # direction_coverage is defined per target, not per row: the fraction of
        # a drug's mapped targets for which at least one DGIdb row states a
        # direction (Methods 2.4)
        dir_cov = (round(len(directional & set(in_lcc)) / len(in_lcc), 3)
                   if in_lcc else 0.0)

        ref = tj[group][drug]
        ref_lcc = sorted(ref["targets_in_lcc"])
        if in_lcc != ref_lcc:
            disagree.append({
                "drug": drug,
                "only_in_audit": sorted(set(in_lcc) - set(ref_lcc)),
                "only_in_analysis": sorted(set(ref_lcc) - set(in_lcc))})

        supplying = sorted({(r["drug_name"] or "").strip().upper() for r in rr})
        audit[drug] = {
            "role": group, "accepted_spellings": sp, "dgidb_rows": len(rr),
            "base_name_in_dgidb": base_name_hits[drug] > 0,
            "spellings_supplying_rows": supplying,
            "n_targets_mapped": len(mapped), "n_targets_in_lcc700": len(in_lcc),
            "targets_in_lcc700": in_lcc, "unmapped_gene_strings": sorted(unmapped),
            "direction_coverage_audit": dir_cov,
            "direction_coverage_analysis": ref["direction_coverage"],
            "agrees_with_analysis": in_lcc == ref_lcc,
            "per_target_provenance": {k: v for k, v in provenance.items() if k in nodes},
        }
        s1.append([drug, "cardioprotectant" if group == "protectants" else "negative control",
                   "; ".join(sp), len(rr), "yes" if base_name_hits[drug] else "no",
                   "; ".join(supplying), len(mapped), len(in_lcc), f"{dir_cov:.3f}",
                   " ".join(in_lcc)])

    prot = [d for d, a in audit.items() if a["role"] == "protectants"]
    no_base = sorted(d for d in prot if not audit[d]["base_name_in_dgidb"])
    med = sorted(audit[d]["direction_coverage_audit"] for d in prot)
    n = len(med)
    median = med[n // 2] if n % 2 else (med[n // 2 - 1] + med[n // 2]) / 2

    summary = {
        "n_agents_audited": len(audit),
        "n_agents_agreeing_with_analysis": sum(a["agrees_with_analysis"] for a in audit.values()),
        "disagreements": disagree,
        "protectants_with_no_dgidb_row_under_base_name": no_base,
        "n_protectants_with_no_base_name_row": len(no_base),
        "n_protectants_with_targets_in_lcc700":
            sum(1 for d in prot if audit[d]["n_targets_in_lcc700"] > 0),
        "median_direction_coverage_protectants_audit": round(median, 3),
    }
    (OUT / "target_audit.json").write_text(
        json.dumps({"summary": summary, "agents": audit}, indent=1), encoding="utf-8")
    with open(OUT / "TableS1.tsv", "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh, delimiter="\t").writerows(s1)

    L = ["# Independent re-derivation of drug-target sets", "",
         f"Agents audited: {summary['n_agents_audited']}; "
         f"target sets identical to the analysis file: "
         f"{summary['n_agents_agreeing_with_analysis']}", "",
         f"Cardioprotectants with targets in the primary LCC: "
         f"{summary['n_protectants_with_targets_in_lcc700']}/16", "",
         f"Cardioprotectants with no DGIdb row under the base name alone "
         f"({len(no_base)}): {', '.join(no_base) if no_base else 'none'}", "",
         f"Median direction_coverage, cardioprotectants (audit): "
         f"{summary['median_direction_coverage_protectants_audit']}", ""]
    if disagree:
        L += ["## Disagreements", ""]
        for d in disagree:
            L.append(f"- {d['drug']}: audit-only {d['only_in_audit']}, "
                     f"analysis-only {d['only_in_analysis']}")
    else:
        L += ["No disagreement: every agent's target set in the primary largest "
              "connected component was reproduced exactly.", ""]
    (OUT / "target_audit.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
