# Supplementary Note S2. Verification report

Three programs, none of which uses a language model, were written and executed against the three AI-assisted steps of this study. Each reads only the frozen input data and the frozen analysis outputs. The programs are `src/audit_fetch_fulltext.py`, `src/audit_extraction.py`, `src/audit_targets.py`, `src/audit_proximity.py` and `src/audit_sensitivity.py`; their raw outputs are the JSON files in `audit/`.

## 1. Extracted gene lists

Seed articles whose publisher full text was retrieved from Europe PMC: 34 of 34.

- Declared gene-source citations: 269
- Citations confirmed as textual facts: 269 (100.0%)
- Confirmed with the therapy, prevention, diagnosis, biomarker and imaging sections removed: 269
- Confirmed using only symbols HGNC does not also list for another gene: 267
- Module genes retaining two or more confirmed naming sources: 78 of 78

Where the scanner initially failed to confirm a citation the cause was traced in every case to a spelling its lexicon did not hold rather than to an absent gene: PGC-1beta for PPARGC1B, typographic hyphens in NF-kappaB, and list items concatenated without whitespace by the XML parser. The lexicon and the parser were corrected and no declared citation was altered or removed. Two findings survive and are reported in the manuscript: M3 PDGFRB is named by a beta-specific spelling in only one of its four sources, the other three writing the family token PDGFR; and M4 MAP3K7 is supported only by the token TAK1, which HGNC also lists for NR2C2, although both sources define it as transforming growth factor-beta-activated kinase 1, i.e. MAP3K7.

The scanner audits precision, not completeness. Between 131 and 168 further HGNC symbols are token-present in two or more of each module's sources without entering that module; the builder's contextual rejections are listed individually in Note S1.

## 1b. Human re-extraction

Alongside the mechanical scan, the second author (M.F.) re-read all 34 seed articles and re-derived the module genes under the construction rules of Methods 2.3, then compared his result with the frozen lists. He concurred: no gene was added, removed or reassigned between modules, and config/modules.yaml is unchanged from the file committed before any proximity value existed (sha256 95f84b7b...). He was not blinded - the frozen lists and their per-gene provenance were available to him beforehand - so this is a human confirmation of the extraction and not a blinded replication of it. See Methods 2.9 and limitation 9.

## 2. Drug-target assignments

- Agents re-derived from the frozen DGIdb distribution: 22
- Target sets in the primary largest connected component reproduced exactly: 22
- Cardioprotectants with targets in the primary LCC: 16 of 16
- Cardioprotectants with no DGIdb record under the base name alone: atorvastatin, candesartan, dapagliflozin, enalapril, lisinopril, nebivolol
- Median direction coverage across cardioprotectants: 0.42

Per-agent detail is in Table S1 and every edge in Table S4.

## 3. Computational outputs

- Primary LCC rebuilt from the frozen STRING distribution: 15,726 nodes / 234,156 edges; the analysis reported 15,726 / 234,156 (exact agreement)

| pair | observed d_c (audit) | d_c (analysis) | z (audit, 1000 perms, independent seed) | z (analysis) |
|---|---|---|---|---|
| dexrazoxane vs M1 | 1.2 | 1.2 | -2.674 | -2.6511 |
| levothyroxine vs M2 | 1.5625 | 1.5625 | -2.636 | -2.645 |
| levothyroxine vs M3 | 1.6875 | 1.6875 | -3.037 | -3.1253 |
| dexrazoxane vs M2 | 2.0 | 2.0 | 0.478 | 0.4561 |
| dexrazoxane vs M3 | 2.2 | 2.2 | 0.298 | 0.2902 |
| dexrazoxane vs M4 | 2.0 | 2.0 | 0.289 | 0.2042 |

The observed closest-distance values are exact arithmetic and agree exactly. The z-scores are Monte-Carlo quantities computed against an independently written degree-matched sampler with an independent seed, and agree to within the sampling error of 1000 permutations.

Higher-precision estimates (10,000 permutations):

- dexrazoxane vs M1: z = -2.603
- levothyroxine vs M3: z = -3.179

Leave-one-target-out, recomputed independently:

- dexrazoxane vs M1: z = -2.674; largest single-target contribution TOP2B (delta +1.872)
- levothyroxine vs M2: z = -2.636; largest single-target contribution NOX3 (delta +0.399)
- levothyroxine vs M3: z = -3.037; largest single-target contribution AHR (delta +0.525)
