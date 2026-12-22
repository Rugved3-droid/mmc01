"""Audit step 5: three sensitivity analyses demanded by the review of this work.

All three are exploratory and cannot alter a recorded gate verdict. They run on
the independently rebuilt interactome of audit_proximity.py, not on the
analysis graph.

  A. Directed-edge restriction. Proximity is recomputed using only those
     drug-target edges for which DGIdb states an interaction type, i.e. the
     subset of the evidence for which the direction of the pharmacological
     effect is on record, to show how much of each headline result survives
     when the undirected-edge problem is removed from the drug side.

  B. Negative-control composition. Gate 4 is re-evaluated with levothyroxine
     removed from the control set, and with the pre-registered fallback control
     (finasteride) substituted, to show what the gate would have returned under
     a control set free of known cardiac pharmacology.

  C. Module-membership sensitivity. The verification audit found that the M3
     gene PDGFRB is named by a beta-specific spelling in only one of its four
     seed sources, the other three writing the family token "PDGFR". M3 is
     recomputed without PDGFRB. The module itself is NOT repaired: repair after
     inspecting module contents is the degree of freedom pre-specification
     exists to prevent.

Usage:  python -I src/audit_sensitivity.py
Writes: audit/sensitivity_audit.json, audit/sensitivity_audit.md
"""
import collections
import csv
import json
import pathlib
import sys

import numpy as np
import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audit_proximity import (AUDIT_SEED, N_PERM, Graph, build_graph,  # noqa: E402
                             degree_bins, ensp_to_symbol, hgnc_map, z_score)

import networkx as nx  # noqa: E402
from scipy import sparse  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "audit"
THRESHOLD = 700


def load_graph():
    cache = OUT / f"audit_graph_{THRESHOLD}.npz"
    if cache.exists():
        z = np.load(cache, allow_pickle=True)
        A = sparse.csr_matrix((z["data"], z["indices"], z["indptr"]),
                              shape=tuple(z["shape"]))
        G = nx.from_scipy_sparse_array(A)
        return nx.relabel_nodes(G, {i: n for i, n in enumerate(list(z["nodes"]))})
    lex, e2s = hgnc_map(), ensp_to_symbol()
    return build_graph(THRESHOLD, e2s, lex)


def directional_targets():
    """Per agent, the subset of LCC targets with at least one DGIdb row whose
    interaction_type states a direction."""
    ta = json.loads((OUT / "target_audit.json").read_text(encoding="utf-8"))["agents"]
    out = {}
    for drug, rec in ta.items():
        keep = []
        for sym, rows in rec["per_target_provenance"].items():
            if any((it or "NULL").strip().upper() not in ("", "NULL", "N/A")
                   for _, it in rows):
                keep.append(sym)
        out[drug] = sorted(keep)
    return out


def main():
    G = load_graph()
    g = Graph(G)
    bins, bin_of = degree_bins(g)
    cfg = yaml.safe_load((ROOT / "config" / "modules.yaml").read_text(encoding="utf-8"))
    modules = {mid: sorted(x.upper() for x in m["genes"] if x.upper() in g.idx)
               for mid, m in cfg["modules"].items()}
    tj = json.loads((ROOT / "results" / "targets.json").read_text(encoding="utf-8"))
    prox = json.loads((ROOT / "results" / "proximity.json").read_text(encoding="utf-8"))
    arm = prox["arms"][str(THRESHOLD)]

    def tset(drug):
        for grp in ("protectants", "negative_controls"):
            if drug in tj[grp]:
                return sorted(t for t in tj[grp][drug]["targets_in_lcc"] if t in g.idx)
        raise KeyError(drug)

    report = {"threshold": THRESHOLD, "audit_seed": AUDIT_SEED, "n_perm": N_PERM}

    # ---------------------------------------------------------------- A
    dirt = directional_targets()
    A_rows = {}
    for drug, mid in (("dexrazoxane", "M1"), ("levothyroxine", "M2"),
                      ("levothyroxine", "M3"), ("dexrazoxane", "M2"),
                      ("dexrazoxane", "M3"), ("dexrazoxane", "M4")):
        T = [t for t in dirt.get(drug, []) if t in g.idx]
        full = tset(drug)
        rec = {"n_targets_all": len(full), "n_targets_directional": len(T),
               "directional_targets": T,
               "z_all_targets_analysis": arm[drug]["modules"][mid]["z"]}
        if len(T) >= 1:
            r = z_score(g, bins, bin_of, T, modules[mid], N_PERM, AUDIT_SEED)
            rec.update({"z_directional_only": r["z"],
                        "d_c_directional_only": r["observed_d_c"]})
        else:
            rec["z_directional_only"] = None
        A_rows[f"{drug}|{mid}"] = rec
        print(f"A  {drug:14s} {mid}  all z={rec['z_all_targets_analysis']}  "
              f"directional-only z={rec['z_directional_only']} "
              f"({len(T)}/{len(full)} targets)")
    report["A_directed_edge_restriction"] = A_rows

    # ---------------------------------------------------------------- B
    protect = list(tj["protectants"])
    controls_used = tj["negative_controls_used"]
    allz = {(d, m): arm[d]["modules"][m]["z"]
            for d in protect for m in modules}
    cutoff = float(np.percentile(list(allz.values()), 25))
    ctrl_z = {(c, m): arm[c]["modules"][m]["z"]
              for c in list(tj["negative_controls"]) for m in modules
              if c in arm}

    def gate4(control_set):
        v = [(c, m, z) for (c, m), z in ctrl_z.items()
             if c in control_set and z <= cutoff]
        verdict = "PASS" if not v else ("CONDITIONAL" if len(v) == 1 else "FAIL")
        return {"controls": sorted(control_set), "cutoff_z": round(cutoff, 4),
                "violations": [{"drug": c, "module": m, "z": z} for c, m, z in v],
                "verdict": verdict}

    as_run = gate4(set(controls_used))
    no_levo = gate4(set(controls_used) - {"levothyroxine"})
    swapped = gate4((set(controls_used) - {"levothyroxine"}) | {"finasteride"})
    report["B_negative_control_composition"] = {
        "as_pre_registered": as_run, "levothyroxine_removed": no_levo,
        "levothyroxine_replaced_by_finasteride": swapped,
        "note": "exploratory; the recorded Gate 4 verdict is the pre-registered "
                "one and is not revised by this analysis",
    }
    for k in ("as_pre_registered", "levothyroxine_removed",
              "levothyroxine_replaced_by_finasteride"):
        r = report["B_negative_control_composition"][k]
        print(f"B  {k:40s} {r['verdict']:12s} "
              f"{[(x['drug'], x['module']) for x in r['violations']]}")

    # ---------------------------------------------------------------- C
    m3_full = modules["M3"]
    m3_cut = [x for x in m3_full if x != "PDGFRB"]
    C_rows = {}
    for drug in ("dexrazoxane", "levothyroxine", "carvedilol", "valsartan"):
        T = tset(drug)
        r_full = z_score(g, bins, bin_of, T, m3_full, N_PERM, AUDIT_SEED)
        r_cut = z_score(g, bins, bin_of, T, m3_cut, N_PERM, AUDIT_SEED)
        C_rows[drug] = {"z_M3_as_built": r_full["z"],
                        "z_M3_without_PDGFRB": r_cut["z"],
                        "delta": round(r_cut["z"] - r_full["z"], 3)}
        print(f"C  {drug:14s} M3 z={r_full['z']}  without PDGFRB z={r_cut['z']}")
    report["C_module_membership_PDGFRB"] = {
        "m3_size_as_built": len(m3_full), "m3_size_without_PDGFRB": len(m3_cut),
        "pairs": C_rows,
        "note": "exploratory; M3 as built is retained for every recorded result",
    }

    (OUT / "sensitivity_audit.json").write_text(json.dumps(report, indent=1),
                                                encoding="utf-8")
    print(f"\nwrote {OUT/'sensitivity_audit.json'}")


if __name__ == "__main__":
    main()
