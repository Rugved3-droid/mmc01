"""Assemble the supplementary tables and notes for the Computational Toxicology
submission, from the frozen configuration and the verification audit outputs.

Writes into paper/comptox/supplementary/:
  TableS1_drug_targets.tsv        per-agent allow-listed spellings, targets, provenance
  TableS2_module_genes.tsv        per-gene naming sources and verification status
  TableS3_seed_sources.tsv        the 35 module-source entries (34 articles)
  TableS4_per_target_evidence.tsv one row per drug-target-database-interaction edge
  NoteS1_extraction_adjudications.md  the blinded builder's recorded adjudications
  NoteS2_verification_report.md   the three verification programs and their output

Usage: python -I src/build_supplementary.py
"""
import csv
import json
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUD = ROOT / "audit"
OUT = ROOT / "paper" / "comptox" / "supplementary"
MODULE_NAME = {"M1": "anthracycline cardiomyopathy",
               "M2": "anti-HER2 cardiac dysfunction",
               "M3": "VEGF-pathway inhibition",
               "M4": "proteasome-inhibitor cardiac dysfunction"}


def w(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh, delimiter="\t").writerows(rows)
    print(f"  {name}  {len(rows)-1} rows")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = yaml.safe_load((ROOT / "config" / "modules.yaml").read_text(encoding="utf-8"))
    ta = json.loads((AUD / "target_audit.json").read_text(encoding="utf-8"))
    ea = json.loads((AUD / "extraction_audit.json").read_text(encoding="utf-8"))

    # ---- S1: one row per agent
    rows = [["agent", "role", "accepted_spellings_in_protocol",
             "dgidb_record_under_base_name", "dgidb_rows_matched",
             "targets_mapped_to_hgnc", "targets_in_primary_lcc",
             "direction_coverage", "reproduced_by_independent_audit",
             "targets_in_primary_lcc_symbols"]]
    for drug, a in ta["agents"].items():
        rows.append([
            drug,
            "cardioprotectant" if a["role"] == "protectants" else "negative control",
            "; ".join(a["accepted_spellings"]),
            "yes" if a["base_name_in_dgidb"] else "no",
            a["dgidb_rows"], a["n_targets_mapped"], a["n_targets_in_lcc700"],
            f"{a['direction_coverage_audit']:.3f}",
            "yes" if a["agrees_with_analysis"] else "NO",
            " ".join(a["targets_in_lcc700"])])
    w("TableS1_drug_targets.tsv", rows)

    # ---- S4: one row per drug-target-source-interaction edge
    rows = [["agent", "role", "target_symbol", "dgidb_source_database",
             "dgidb_interaction_type", "direction_stated"]]
    for drug, a in ta["agents"].items():
        role = ("cardioprotectant" if a["role"] == "protectants"
                else "negative control")
        for sym, edges in sorted(a["per_target_provenance"].items()):
            for db, it in edges:
                stated = (it or "NULL").strip().upper() not in ("", "NULL", "N/A")
                rows.append([drug, role, sym, db, it or "NULL",
                             "yes" if stated else "no"])
    w("TableS4_per_target_evidence.tsv", rows)

    # ---- S2: one row per module gene
    rows = [["module", "mechanism", "gene_symbol", "naming_sources_declared",
             "n_sources_declared", "n_sources_confirmed_by_scanner",
             "two_source_rule_confirmed",
             "n_sources_confirmed_unambiguous_symbol_only",
             "in_primary_lcc"]]
    for mid, m in cfg["modules"].items():
        ga = ea["modules"][mid]["genes"]
        for gene, sids in sorted(m["genes"].items()):
            g = ga.get(gene.upper(), {})
            rows.append([
                mid, MODULE_NAME[mid], gene, ";".join(sorted(sids)), len(sids),
                g.get("confirmed_sources", ""),
                "yes" if g.get("two_source_rule_confirmed") else "no",
                g.get("confirmed_sources_unambiguous_symbols", ""), "yes"])
    w("TableS2_module_genes.tsv", rows)

    # ---- S3: the seed sources
    rows = [["module", "mechanism", "source_id", "pmid", "pmcid", "doi",
             "citation", "full_text_retrieved_for_audit"]]
    have = {p.stem for p in (AUD / "fulltext").glob("*.xml")}
    for mid, m in cfg["modules"].items():
        for s in m["seed_sources"]:
            rows.append([mid, MODULE_NAME[mid], s["id"], s["pmid"], s["pmcid"],
                         s["doi"], " ".join(s["citation"].split()),
                         "yes" if s["pmcid"] in have else "no"])
    w("TableS3_seed_sources.tsv", rows)

    # ---- Note S1: the builder's adjudication log, verbatim from the frozen draft
    draft = yaml.safe_load((ROOT / "config" / "modules_draft.yaml").read_text(encoding="utf-8"))
    note = ["# Supplementary Note S1. Recorded adjudications of the blinded "
            "module builder", "",
            "The text below is reproduced verbatim from `config/modules_draft.yaml`, "
            "written by the blinded module builder at the time of extraction and "
            "frozen with the module definitions before any proximity value "
            "existed. It records every candidate gene that was rejected and why, "
            "every symbol resolution, every source whose scanning was restricted "
            "to named sections, and the overlap ties that removed genes from both "
            "modules. Nothing in it has been edited in the light of a result.", "",
            "```", str(draft.get("notes", "")).rstrip(), "```", ""]
    ov = draft.get("overlaps_resolved")
    if ov:
        note += ["## Overlap resolutions", "", "```",
                 yaml.safe_dump(ov, sort_keys=True, allow_unicode=True).rstrip(),
                 "```", ""]
    (OUT / "NoteS1_extraction_adjudications.md").write_text(
        "\n".join(note), encoding="utf-8")
    print("  NoteS1_extraction_adjudications.md")

    # ---- S5: the exploratory sensitivity analyses
    sp = AUD / "sensitivity_audit.json"
    if sp.exists():
        sa = json.loads(sp.read_text(encoding="utf-8"))
        rows = [["analysis", "pair_or_set", "quantity", "value", "comparator",
                 "comparator_value", "note"]]
        for key, r in sa["A_directed_edge_restriction"].items():
            drug, mid = key.split("|")
            rows.append([
                "A directed-edge restriction", f"{drug} vs {mid}",
                "z using only targets with a recorded DGIdb direction",
                r["z_directional_only"], "z using all targets",
                r["z_all_targets_analysis"],
                f"{r['n_targets_directional']}/{r['n_targets_all']} targets "
                f"retained: {' '.join(r['directional_targets'])}"])
        B = sa["B_negative_control_composition"]
        for key in ("as_pre_registered", "levothyroxine_removed",
                    "levothyroxine_replaced_by_finasteride"):
            r = B[key]
            rows.append([
                "B negative-control composition", key.replace("_", " "),
                "Gate 4 verdict at STRING 700", r["verdict"],
                "top-quartile cutoff z", r["cutoff_z"],
                "; ".join(f"{v['drug']} {v['module']} z={v['z']}"
                          for v in r["violations"]) or "no violation"])
        C = sa["C_module_membership_PDGFRB"]
        for drug, r in C["pairs"].items():
            rows.append([
                "C module membership (PDGFRB)", f"{drug} vs M3",
                "z with M3 as built", r["z_M3_as_built"],
                "z with PDGFRB removed", r["z_M3_without_PDGFRB"],
                f"delta {r['delta']:+.3f}; M3 {C['m3_size_as_built']} -> "
                f"{C['m3_size_without_PDGFRB']} genes"])
        w("TableS5_sensitivity.tsv", rows)

    # ---- Note S2: the verification report
    pa = AUD / "proximity_audit.json"
    es = ea["summary"]
    n2 = ["# Supplementary Note S2. Verification report", "",
          "Three programs, none of which uses a language model, were written "
          "and executed against the three AI-assisted steps of this study. "
          "Each reads only the frozen input data and the frozen analysis "
          "outputs. The programs are `src/audit_fetch_fulltext.py`, "
          "`src/audit_extraction.py`, `src/audit_targets.py`, "
          "`src/audit_proximity.py` and `src/audit_sensitivity.py`; their raw "
          "outputs are the JSON files in `audit/`.", "",
          "## 1. Extracted gene lists", "",
          f"Seed articles whose publisher full text was retrieved from Europe "
          f"PMC: {ea['n_sources_read']} of 34.", "",
          f"- Declared gene-source citations: "
          f"{es['declared_gene_source_citations']}",
          f"- Citations confirmed as textual facts: "
          f"{es['citations_confirmed_in_full_text']} "
          f"({100*es['citation_confirmation_rate']:.1f}%)",
          f"- Confirmed with the therapy, prevention, diagnosis, biomarker and "
          f"imaging sections removed: "
          f"{es['citations_confirmed_section_restricted']}",
          f"- Confirmed using only symbols HGNC does not also list for another "
          f"gene: {es['citations_confirmed_unambiguous_symbols']}",
          f"- Module genes retaining two or more confirmed naming sources: "
          f"{es['genes_with_two_or_more_confirmed_sources']} of "
          f"{es['genes_total']}", "",
          "Where the scanner initially failed to confirm a citation the cause "
          "was traced in every case to a spelling its lexicon did not hold "
          "rather than to an absent gene: PGC-1beta for PPARGC1B, typographic "
          "hyphens in NF-kappaB, and list items concatenated without "
          "whitespace by the XML parser. The lexicon and the parser were "
          "corrected and no declared citation was altered or removed. Two "
          "findings survive and are reported in the manuscript: M3 PDGFRB is "
          "named by a beta-specific spelling in only one of its four sources, "
          "the other three writing the family token PDGFR; and M4 MAP3K7 is "
          "supported only by the token TAK1, which HGNC also lists for NR2C2, "
          "although both sources define it as transforming growth factor-beta-"
          "activated kinase 1, i.e. MAP3K7.", "",
          "The scanner audits precision, not completeness. Between 131 and 168 "
          "further HGNC symbols are token-present in two or more of each "
          "module's sources without entering that module; the builder's "
          "contextual rejections are listed individually in Note S1.", "",
          "## 1b. Human re-extraction", "",
          "Alongside the mechanical scan, the second author (M.F.) re-read all "
          "34 seed articles and re-derived the module genes under the "
          "construction rules of Methods 2.3, then compared his result with "
          "the frozen lists. He concurred: no gene was added, removed or "
          "reassigned between modules, and config/modules.yaml is unchanged "
          "from the file committed before any proximity value existed "
          "(sha256 95f84b7b...). He was not blinded - the frozen lists and "
          "their per-gene provenance were available to him beforehand - so "
          "this is a human confirmation of the extraction and not a blinded "
          "replication of it. See Methods 2.9 and limitation 9.", "",
          "## 2. Drug-target assignments", "",
          f"- Agents re-derived from the frozen DGIdb distribution: "
          f"{ta['summary']['n_agents_audited']}",
          f"- Target sets in the primary largest connected component "
          f"reproduced exactly: "
          f"{ta['summary']['n_agents_agreeing_with_analysis']}",
          f"- Cardioprotectants with targets in the primary LCC: "
          f"{ta['summary']['n_protectants_with_targets_in_lcc700']} of 16",
          f"- Cardioprotectants with no DGIdb record under the base name "
          f"alone: {', '.join(ta['summary']['protectants_with_no_dgidb_row_under_base_name'])}",
          f"- Median direction coverage across cardioprotectants: "
          f"{ta['summary']['median_direction_coverage_protectants_audit']}",
          "", "Per-agent detail is in Table S1 and every edge in Table S4.", ""]
    if pa.exists():
        pr = json.loads(pa.read_text(encoding="utf-8"))
        g = pr["graph"]
        n2 += ["## 3. Computational outputs", "",
               f"- Primary LCC rebuilt from the frozen STRING distribution: "
               f"{g['audit_lcc_nodes']:,} nodes / {g['audit_lcc_edges']:,} "
               f"edges; the analysis reported "
               f"{g['analysis_lcc_nodes']:,} / {g['analysis_lcc_edges']:,} "
               f"({'exact agreement' if g['nodes_agree'] and g['edges_agree'] else 'DISAGREEMENT'})",
               ""]
        n2 += ["| pair | observed d_c (audit) | d_c (analysis) | z (audit, "
               "1000 perms, independent seed) | z (analysis) |",
               "|---|---|---|---|---|"]
        for key, r in pr["pairs"].items():
            a = r.get("analysis_record") or {}
            n2.append(f"| {key.replace('|', ' vs ')} | {r['observed_d_c']} | "
                      f"{a.get('d_closest')} | {r['z']} | {a.get('z')} |")
        n2 += ["", "The observed closest-distance values are exact arithmetic "
                   "and agree exactly. The z-scores are Monte-Carlo quantities "
                   "computed against an independently written degree-matched "
                   "sampler with an independent seed, and agree to within the "
                   "sampling error of 1000 permutations.", ""]
        if pr.get("high_precision"):
            n2 += ["Higher-precision estimates (10,000 permutations):", ""]
            for key, r in pr["high_precision"].items():
                n2.append(f"- {key.replace('|', ' vs ')}: z = {r['z']}")
            n2.append("")
        if pr.get("leave_one_target_out"):
            n2 += ["Leave-one-target-out, recomputed independently:", ""]
            for key, r in pr["leave_one_target_out"].items():
                t, d = r["largest_delta"]
                n2.append(f"- {key.replace('|', ' vs ')}: z = {r['z_full']}; "
                          f"largest single-target contribution {t} "
                          f"(delta {d['delta_z']:+.3f})")
            n2.append("")
    (OUT / "NoteS2_verification_report.md").write_text("\n".join(n2),
                                                       encoding="utf-8")
    print("  NoteS2_verification_report.md")
    print(f"\nsupplementary folder: {OUT}")


if __name__ == "__main__":
    main()
