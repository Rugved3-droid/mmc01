# MMC-01 — Mechanism-Matched Cardioprotection

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25547575.svg)](https://doi.org/10.5281/zenodo.25547575)

Pre-registered network-proximity analysis of four cancer-therapy cardiotoxicity
mechanisms. This repository is the complete record of the study: protocol,
configuration, code, results, figures, every protocol deviation, and the sealed
ground truth that was never opened.

**Paper:** *Pre-registered interactome analysis of four cancer-therapy
cardiotoxicity mechanisms, with deterministic verification of an AI-assisted
pipeline.* Parmar R, Fahim M, Budzikowski A. SUNY Downstate Health Sciences
University. Submission package in `paper/comptox/`.

## Headline results

| Finding | Value |
|---|---|
| Positive control (dexrazoxane vs anthracycline module) | z = −2.651, 4.7th percentile of 64 pairs |
| Driver of that signal | **TOP2B** (Δz = +1.887 on removal) |
| Cardioprotectants vs 100-drug random background | median z −0.722 vs −0.361, p = 0.0022 |
| Negative-control gate | FAIL (levothyroxine), subsequently shown to be mis-calibrated |

The method recovers the one cardioprotection pair the field agrees on, through
the gene that actually mediates the toxicity, and separates cardioprotectants
from drugs in general. It does **not** achieve drug-level specificity.

## Verification of the AI-assisted steps

Parts of this study were AI-assisted: the pipeline code, the blinded extraction
of module genes from the seed literature, and portions of the manuscript draft.
Three programs re-derive that work **without using a language model**. Each
reads only the frozen inputs and the frozen analysis outputs, and each reports
its disagreements as well as its agreements.

| Programme | What it re-derives | Result |
|---|---|---|
| `src/audit_extraction.py` | every declared gene–source citation, against publisher full text fetched by `src/audit_fetch_fulltext.py` | 269/269 citations confirmed; 78/78 module genes keep two or more confirmed sources |
| `src/audit_targets.py` | every drug–target set, from the frozen DGIdb and HGNC files | 22/22 agents reproduced exactly, median `direction_coverage` included |
| `src/audit_proximity.py` | the primary interactome and the headline proximity values, by a different code path | LCC 15,726 / 234,156 identical; all six observed distances identical; z within 0.09 |

Separately from the programs, the second author re-read all 34 seed articles
and re-derived the module genes under the construction rules, concurring with
the frozen lists; no gene was added, removed or reassigned. He was not blinded
to those lists, so this is a human confirmation of the extraction and not a
blinded replication, and the paper says so.

Two findings survived the audit and are reported in the paper rather than
repaired: **M3 PDGFRB** is named by a β-specific spelling in only one of its
four seed sources, the other three writing the receptor-family token `PDGFR`;
and **M4 MAP3K7** is supported only by `TAK1`, which HGNC also lists for NR2C2,
though both sources define it as TGF-β-activated kinase 1. Raw outputs are the
JSON files in `audit/`.

`src/audit_sensitivity.py` adds three exploratory analyses: restricting to
drug–target edges with a recorded direction (which strengthens the positive
control and attenuates the false positive), Gate 4 under alternative
negative-control sets, and M3 without PDGFRB. No recorded gate verdict was
revised by any of them.

Retrieved publisher full text is **not** redistributed here; it is retrievable
by the PMCIDs in `paper/comptox/supplementary/TableS3_seed_sources.tsv`.

## Integrity design

Three controls were enforced in code rather than by intention.

1. **Sealed ground truth.** Cardioprotection trial outcomes were coded and hashed
   *before* the interactome was built. `sealed/outcomes.json` appears in this
   history exactly once, in the initial commit `334709b`, and was never modified
   or read. Verify with `git log --oneline -- sealed/outcomes.json`.
2. **Hash commitment.** All 64 proximity predictions were written and hashed into
   `results/COMMITMENT.txt` before any gate could permit unsealing.
3. **Blinded module construction.** The four cardiotoxicity modules were built by
   an agent given only the construction rules, with no access to `sealed/`, to
   `RUNLOG.md`, or to the analysis.

The study stopped at Gate 4 by pre-specification, so the sealed outcomes were
never used and no proximity-versus-trial-outcome association is reported.

`RUNLOG.md` records every run, including abandoned ones, every protocol
deviation, and the withdrawal of the first manuscript draft whose headline was
wrong.

## Reproducing

Requires Python 3.12 with `numpy`, `scipy`, `pyyaml`, `matplotlib`, `python-docx`.

```bash
powershell -File src/fetch_sources.ps1   # download + hash STRING, DGIdb, HGNC
python -I src/build_graph.py             # graphs at confidence 400/700/900
python -I src/build_targets.py           # DGIdb target sets with provenance
python -I src/build_modules.py           # validate and freeze modules
python -I src/precompute_distances.py    # BFS distance matrices (~15 min)
python -I src/run_precommit.py 700       # proximity, Gates 0/1/3/4, commitment
python -I src/run_precommit.py 400 900   # sensitivity arms
python -I src/report_arms.py             # all arms, both metrics
python -I src/explore_robustness.py      # exploratory leave-one-target-out
python -I src/explore_gate4_calibration.py
python -I src/explore_random_background.py
python -I src/make_figures.py
python -I src/verify_numbers.py          # audits 49 claims + seal integrity
```

Verification and the Computational Toxicology package:

```bash
python -I src/audit_fetch_fulltext.py        # 34 seed articles from Europe PMC
python -I src/audit_extraction.py            # deterministic re-extraction
python -I src/audit_targets.py               # independent drug-target re-derivation
python -I src/audit_proximity.py 700         # independent graph rebuild (~20 min)
python -I src/audit_sensitivity.py           # three sensitivity analyses
python -I src/make_figure4.py
python -I src/build_references_comptox.py --write
python -I src/build_supplementary.py
python -I src/build_comptox.py               # paper/comptox/submission/
python -I src/verify_comptox.py              # 69 checks, 0 failures
```

Shortest-path distance matrices (~716 MB) are regenerable and not redistributed.

`src/analyze.py` is the post-unsealing analysis. It refuses to run without a
verifying `COMMITMENT.txt` and was never executed, because Gate 4 failed.

## Data sources

STRING v12.0 (human, 9606), DGIdb, HGNC. Exact files are identified by SHA-256 in
`data/raw/PROVENANCE.json`. DrugBank was specified in the protocol as a target
backfill but requires a licensed download and was not used; the resulting
coverage gap is reported in the paper.

## Declaration

A large language model (Claude, Anthropic) was used as a computational assistant:
it implemented the pipeline, performed the blinded literature extraction for
module construction, and drafted portions of the manuscript. No language model is
an author. All analytic decisions and the final interpretation are the authors'.
That assistance is verified rather than merely disclosed — see **Verification of
the AI-assisted steps** above. No figure was generated or altered by an AI tool;
all figures are plotted from the analysis outputs by the code in `src/`.

## Archive

Every release is archived on Zenodo. Concept DOI
[10.5281/zenodo.25547575](https://doi.org/10.5281/zenodo.25547575)
always resolves to the newest version; the snapshot accompanying the
Computational Toxicology submission is `v1.0-comptox`
([10.5281/zenodo.25547576](https://doi.org/10.5281/zenodo.25547576)).

## Licence

MIT (see `LICENSE`).
