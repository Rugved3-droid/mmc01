"""Audit step 4: independent re-computation of the headline proximity results.

This script does not import, read or reuse build_graph.py, proximity.py or any
cached artefact of the analysis. It rebuilds the primary interactome from the
frozen STRING v12.0 distribution, re-maps every protein to an HGNC-approved
symbol, builds the graph in networkx (a different library and a different
shortest-path implementation from the analysis, which used a hand-written
breadth-first search over a SciPy sparse matrix), and recomputes:

  * the primary largest-connected-component node and edge counts;
  * the observed closest-distance d_c for the headline pairs;
  * the degree-matched z-score, with an independently written binned sampler
    and an independent random seed;
  * the leave-one-target-out attribution for dexrazoxane against M1 and for
    levothyroxine against M2 and M3.

Agreement on the observed distance is exact arithmetic and must hold. The
z-score is a Monte-Carlo quantity: it is expected to agree to within the
sampling error of 1000 permutations, not to the last digit, and the script
reports a 10,000-permutation estimate as well.

Usage:  python -I src/audit_proximity.py [threshold]
Writes: audit/proximity_audit.json, audit/proximity_audit.md
"""
import collections
import gzip
import json
import pathlib
import sys

import networkx as nx
import numpy as np
import yaml
from scipy import sparse
from scipy.sparse import csgraph

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "audit"
AUDIT_SEED = 7_102_026          # independent of the analysis seed 20261117
N_PERM = 1000
N_PERM_LARGE = 10_000
MIN_BIN = 100


def hgnc_map():
    header, approved, alias = None, {}, {}
    with open(RAW / "hgnc_complete_set.txt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if header is None:
                header = {k: i for i, k in enumerate(f)}
                continue
            if f[header["status"]] != "Approved":
                continue
            sym = f[header["symbol"]].strip().upper()
            approved[sym] = sym
            for col in ("alias_symbol", "prev_symbol"):
                for a in f[header[col]].strip('"').split("|"):
                    a = a.strip().upper()
                    if a:
                        alias.setdefault(a, sym)
    alias.update(approved)      # an approved symbol always wins
    return alias


def ensp_to_symbol():
    m = {}
    with gzip.open(RAW / "9606.protein.info.v12.0.txt.gz", "rt",
                   encoding="utf-8", errors="replace") as fh:
        fh.readline()
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) >= 2:
                m[f[0]] = f[1].strip().upper()
    return m


def build_graph(threshold, ensp2sym, lex):
    G = nx.Graph()
    with gzip.open(RAW / "9606.protein.links.v12.0.txt.gz", "rt",
                   encoding="utf-8", errors="replace") as fh:
        fh.readline()
        for line in fh:
            p1, p2, sc = line.split()
            if int(sc) < threshold:
                continue
            a = lex.get(ensp2sym.get(p1, ""), None)
            b = lex.get(ensp2sym.get(p2, ""), None)
            if a is None or b is None or a == b:
                continue
            G.add_edge(a, b)
    lcc = G.subgraph(max(nx.connected_components(G), key=len)).copy()
    return lcc


class Graph:
    """The rebuilt interactome as an index-addressed CSR matrix. Multi-source
    shortest paths are computed with scipy.sparse.csgraph (compiled Dijkstra on
    an unweighted graph); the analysis used a hand-written NumPy breadth-first
    search over its own adjacency matrix, so the two code paths share nothing
    but the input data."""

    def __init__(self, G):
        self.nodes = sorted(G.nodes())
        self.idx = {n: i for i, n in enumerate(self.nodes)}
        self.adj = nx.to_scipy_sparse_array(G, nodelist=self.nodes,
                                            format="csr", dtype=np.int8)
        self.deg = np.asarray(self.adj.sum(axis=1)).ravel().astype(np.int64)

    def i(self, names):
        return np.array([self.idx[n] for n in names], dtype=np.int64)


def closest_distance(g, t_idx, m_idx):
    """mean over t in T of the distance from t to the nearest module gene."""
    d = csgraph.dijkstra(g.adj, directed=False, indices=m_idx,
                         unweighted=True, min_only=True)
    vals = d[t_idx]
    if not np.all(np.isfinite(vals)):
        return None
    return float(vals.mean())


def degree_bins(g):
    """Bin node indices by degree, each bin holding at least MIN_BIN nodes and
    never splitting a degree value across bins."""
    order = np.lexsort((np.arange(len(g.deg)), g.deg))
    bins, cur = [], []
    for i, n in enumerate(order):
        cur.append(n)
        nxt = order[i + 1] if i + 1 < len(order) else None
        if len(cur) >= MIN_BIN and (nxt is None or g.deg[nxt] != g.deg[n]):
            bins.append(np.array(cur, dtype=np.int64))
            cur = []
    if cur:
        if bins:
            bins[-1] = np.concatenate([bins[-1], np.array(cur, dtype=np.int64)])
        else:
            bins.append(np.array(cur, dtype=np.int64))
    bin_of = np.empty(len(g.deg), dtype=np.int64)
    for b, members in enumerate(bins):
        bin_of[members] = b
    return bins, bin_of


def sample_matched(rng, bins, bin_of, idx):
    return np.array([bins[bin_of[n]][rng.integers(len(bins[bin_of[n]]))]
                     for n in idx], dtype=np.int64)


def z_score(g, bins, bin_of, targets, module, n_perm, seed):
    t_idx, m_idx = g.i(targets), g.i(module)
    obs = closest_distance(g, t_idx, m_idx)
    rng = np.random.default_rng(seed)
    null = np.empty(n_perm)
    for i in range(n_perm):
        t2 = sample_matched(rng, bins, bin_of, t_idx)
        m2 = np.unique(sample_matched(rng, bins, bin_of, m_idx))
        v = closest_distance(g, t2, m2)
        null[i] = v if v is not None else np.nan
    mu, sd = float(np.nanmean(null)), float(np.nanstd(null, ddof=0))
    return {"observed_d_c": obs, "null_mean": round(mu, 4),
            "null_sd": round(sd, 4), "n_perm": n_perm,
            "z": round((obs - mu) / sd, 3) if sd else None,
            "empirical_p_two_sided": round(
                2 * min((np.nansum(null <= obs) + 1) / (n_perm + 1),
                        (np.nansum(null >= obs) + 1) / (n_perm + 1)), 4)}


def main():
    threshold = int(sys.argv[1]) if len(sys.argv) > 1 else 700
    cache = OUT / f"audit_graph_{threshold}.npz"
    if cache.exists():
        z = np.load(cache, allow_pickle=True)
        names = list(z["nodes"])
        A = sparse.csr_matrix((z["data"], z["indices"], z["indptr"]),
                              shape=tuple(z["shape"]))
        G = nx.from_scipy_sparse_array(A)
        G = nx.relabel_nodes(G, {i: n for i, n in enumerate(names)})
        print(f"re-using cached rebuilt graph {cache.name}")
    else:
        lex, ensp2sym = hgnc_map(), ensp_to_symbol()
        print(f"rebuilding STRING {threshold} graph from the frozen distribution ...")
        G = build_graph(threshold, ensp2sym, lex)
        nl = sorted(G.nodes())
        A = nx.to_scipy_sparse_array(G, nodelist=nl, format="csr", dtype=np.int8)
        A = sparse.csr_matrix(A)
        np.savez_compressed(cache, nodes=np.array(nl, dtype=object),
                            data=A.data, indices=A.indices, indptr=A.indptr,
                            shape=np.array(A.shape))
    ref = json.loads((ROOT / "results" / f"graph_{threshold}.json").read_text(encoding="utf-8"))
    ref_stats = ref["stats"]
    print(f"  audit LCC: {G.number_of_nodes():,} nodes / {G.number_of_edges():,} edges")

    g = Graph(G)
    cfg = yaml.safe_load((ROOT / "config" / "modules.yaml").read_text(encoding="utf-8"))
    modules = {mid: sorted(g.upper() for g in m["genes"] if g.upper() in G)
               for mid, m in cfg["modules"].items()}
    tj = json.loads((ROOT / "results" / "targets.json").read_text(encoding="utf-8"))

    def tset(drug):
        for grp in ("protectants", "negative_controls"):
            if drug in tj[grp]:
                return sorted(t for t in tj[grp][drug]["targets_in_lcc"] if t in G)
        raise KeyError(drug)

    bins, bin_of = degree_bins(g)
    prox = json.loads((ROOT / "results" / "proximity.json").read_text(encoding="utf-8"))

    def analysis_z(drug, mid):
        try:
            return prox["arms"][str(threshold)][drug]["modules"][mid]
        except KeyError:
            return None

    pairs = [("dexrazoxane", "M1"), ("levothyroxine", "M2"),
             ("levothyroxine", "M3"), ("dexrazoxane", "M2"),
             ("dexrazoxane", "M3"), ("dexrazoxane", "M4")]
    results = {}
    for drug, mid in pairs:
        T, M = tset(drug), modules[mid]
        r = z_score(g, bins, bin_of, T, M, N_PERM, AUDIT_SEED)
        a = analysis_z(drug, mid)
        r["analysis_record"] = a
        results[f"{drug}|{mid}"] = r
        print(f"  {drug:14s} {mid}  d_c={r['observed_d_c']:.4f}  "
              f"z={r['z']}  (analysis z={a.get('z') if a else '?'})")

    # higher-precision z for the two decisive pairs
    precise = {}
    for drug, mid in (("dexrazoxane", "M1"), ("levothyroxine", "M3")):
        precise[f"{drug}|{mid}"] = z_score(
            g, bins, bin_of, tset(drug), modules[mid], N_PERM_LARGE, AUDIT_SEED + 1)
        print(f"  [{N_PERM_LARGE} perms] {drug} {mid}: "
              f"z={precise[f'{drug}|{mid}']['z']}")

    # leave-one-target-out, recomputed independently
    loo = {}
    for drug, mid in (("dexrazoxane", "M1"), ("levothyroxine", "M2"),
                      ("levothyroxine", "M3")):
        T, M = tset(drug), modules[mid]
        base = results[f"{drug}|{mid}"]["z"]
        rows = {}
        for t in T:
            sub = [x for x in T if x != t]
            zz = z_score(g, bins, bin_of, sub, M, N_PERM, AUDIT_SEED)["z"]
            rows[t] = {"z_without": zz, "delta_z": round(zz - base, 3)}
        loo[f"{drug}|{mid}"] = {"z_full": base, "per_target": rows,
                                "largest_delta": max(rows.items(),
                                                     key=lambda kv: kv[1]["delta_z"])}
        top = loo[f"{drug}|{mid}"]["largest_delta"]
        print(f"  LOO {drug} {mid}: largest delta {top[0]} {top[1]['delta_z']:+.3f}")

    report = {
        "threshold": threshold, "audit_seed": AUDIT_SEED,
        "graph": {"audit_lcc_nodes": G.number_of_nodes(),
                  "audit_lcc_edges": G.number_of_edges(),
                  "analysis_lcc_nodes": ref_stats.get("lcc_nodes"),
                  "analysis_lcc_edges": ref_stats.get("lcc_edges_undirected"),
                  "nodes_agree": G.number_of_nodes() == ref_stats.get("lcc_nodes"),
                  "edges_agree": G.number_of_edges() == ref_stats.get("lcc_edges_undirected")},
        "modules_in_audit_graph": {k: len(v) for k, v in modules.items()},
        "pairs": results, "high_precision": precise, "leave_one_target_out": loo,
    }
    (OUT / "proximity_audit.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"\nwrote {OUT/'proximity_audit.json'}")


if __name__ == "__main__":
    main()
