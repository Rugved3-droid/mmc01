# Pre-registered interactome analysis of four cancer-therapy cardiotoxicity mechanisms, with deterministic verification of an AI-assisted pipeline

**Article type:** Research Article

Rugved Parmar<sup>a,\*</sup>, Md Fahim<sup>a</sup>, Adam Budzikowski<sup>a</sup>

<sup>a</sup> SUNY Downstate Health Sciences University, 450 Clarkson Avenue, Brooklyn, NY 11203, USA

\* Corresponding author. SUNY Downstate Health Sciences University, 450 Clarkson Avenue, Brooklyn, NY 11203, USA. E-mail address: rugved.parmar@downstate.edu (R. Parmar).

## Abstract

Cancer-therapy cardiotoxicity is mechanistically heterogeneous, yet cardioprotection has largely used the same neurohormonal agents across unrelated mechanisms. We asked whether protein-interaction network proximity between a drug's targets and the molecular module of a specific cardiotoxicity reflects that mechanism, under a protocol fixed entirely in advance. Four cardiotoxicity modules — anthracycline, anti-HER2, VEGF-pathway and proteasome-inhibitor — were built from 34 mechanism reviews under a two-source-per-gene rule by a builder blinded to all outcome information. Closest-distance proximity to the targets of 16 cardioprotectants was computed on STRING v12.0 against a 1000-permutation degree-matched null at three confidence thresholds, with every parameter, the cutoff and five decision gates fixed before any data were read. The pre-specified positive control passed: dexrazoxane against the anthracycline module reached z = -2.651, the 4.7th percentile of 64 pairs, and leave-one-target-out attributed the signal to TOP2B. Restricting the analysis to drug-target edges whose direction is recorded strengthened that pair further while attenuating the leading false positive. Cardioprotectants were closer to the modules than a 100-drug background (median z -0.722 versus -0.361; p = 0.0022). However, levothyroxine, sharing no gene with either module, entered the top quartile against two and the negative-control gate failed. Because the pipeline, the literature extraction and part of the drafting were AI-assisted, each was re-verified without a language model: programs reproduced 269 of 269 gene-source citations, 22 of 22 drug-target sets and the interactome itself, and a co-author's re-extraction from all 34 seed articles concurred. Interactome proximity carries mechanistic signal but lacks drug-level specificity.

**Keywords:** network proximity; cardio-oncology; anthracycline cardiotoxicity; topoisomerase-2beta; pre-registration; model verification; AI-assisted analysis

## 1. Introduction

Cardiotoxicity from cancer therapy is not one disease. Anthracycline cardiomyopathy, anti-HER2 cardiac dysfunction, VEGF-pathway inhibitor cardiovascular toxicity and proteasome-inhibitor cardiac injury proceed through distinct molecular processes. Anthracycline injury is initiated in large part through topoisomerase-2beta in cardiomyocytes [1]; anti-HER2 dysfunction follows interruption of neuregulin-ERBB signalling; VEGF-pathway toxicity is vascular and endothelial; proteasome-inhibitor toxicity is a proteostatic failure.

Cardioprotection trials have not respected these distinctions. The same renin-angiotensin blockers and beta-blockers have been tested across mechanisms, with inconsistent results. The one agent whose protective mechanism is molecularly matched to its target toxicity — dexrazoxane, acting on the topoisomerase-2beta/iron axis of anthracycline injury — is also the one with the most consistent evidence of benefit [2].

This raises a question that is testable computationally. If a cardioprotectant's molecular targets sit close to the molecular machinery of a specific cardiotoxicity, does that proximity reflect the mechanism? Network proximity has become a standard instrument for such questions [3,4], but it is normally applied without pre-specification and without negative controls, so its behaviour in a domain where the right answer is partly known has not been established. The question is one of model verification rather than of discovery: what a proximity model can and cannot establish about a toxicity mechanism, measured against a case where the mechanism is known.

We therefore fixed a protocol in advance — interactome, thresholds, metric, null model, drug list, cutoff and five decision gates — and executed it. Two gates were designed to be falsifying. A positive-control gate required dexrazoxane to be recovered against the anthracycline module; failure would mean the method cannot find the clearest case in its own domain. A negative-control gate required drugs with no cardioprotective rationale to stay out of the top quartile.

Parts of the work were carried out with the assistance of a large language model, in the implementation of the analysis code, in the extraction of candidate genes from the seed literature, and in drafting. Because AI-generated material cannot be taken on trust, three verification programs that use no language model were written and executed against the three AI-assisted steps, and their results are reported as part of the study rather than as an assurance about it (Sections 2.9 and 3.6).

Electrical endpoints, including QT prolongation, were excluded by design: an undirected, unsigned protein-protein interaction graph cannot represent state- and use-dependent ion-channel block, and including such endpoints would make the analysis indefensible.

## 2. Materials and methods

### 2.1 Pre-specification and integrity controls

Every analytic parameter was fixed in a written protocol before any data were downloaded. Three controls enforced this in code rather than by intention.

**Sealing.** Cardioprotection trial outcomes were extracted, coded and sealed by SHA-256 *before* the interactome was built, so that the outcome set could not be assembled after seeing which drug-module pairs scored well. Analysis code refuses to read the sealed file until a verifying commitment exists.

**Commitment.** After computing proximity for all 64 protectant-module pairs, every z-score and its binary class under the pre-specified cutoff were written to a predictions file, hashed (SHA-256 56018d73...), and committed to version control before any gate could permit unsealing.

**Blinded module construction.** Modules were built by a separate agent given only the construction rules of Section 2.3 and the index of seed articles, with no access to the sealed outcomes, the run log, or the analysis. It never queried any cardioprotective drug. This was adopted because the protocol's ordering requires outcomes to be sealed first, which leaves the analyst who then defines the modules already aware of them.

All three confidence thresholds and both proximity definitions are reported in every table; no arm was dropped.

### 2.2 Data sources

STRING v12.0 (*Homo sapiens*, 9606) protein links, protein information and aliases [5]; Drug-Gene Interaction Database (DGIdb) interactions [6]; and the HGNC complete set [7] were each downloaded once, hashed, and frozen. DrugBank, specified in the protocol as a target backfill, requires a licensed download and was not used; the resulting coverage is reported in full and was tested by a pre-specified gate.

Undirected graphs were built from the combined score at thresholds 400, 700 (primary) and 900, with every symbol normalised to an HGNC-approved symbol before entering the graph. The primary threshold is STRING's own high-confidence cutoff. Analysis was restricted to the largest connected component (LCC): 19,221 nodes / 919,509 edges at 400; **15,726 nodes / 234,156 edges at 700**; 11,605 nodes / 99,615 edges at 900.

### 2.3 Cardiotoxicity modules

Four modules were seeded from named published mechanism reviews: M1 anthracycline cardiomyopathy [8-14], M2 anti-HER2 cardiac dysfunction [14-26], M3 VEGF-pathway inhibition [27-34], M4 proteasome-inhibitor cardiac dysfunction [35-41]. The 35 module-source entries comprise 34 distinct articles: one review [14] addresses both anthracycline and anti-HER2 cardiotoxicity and seeded both modules, its topoisomerase, oxidative, mitochondrial, iron and calcium sections feeding M1 and its HER2 and neuregulin sections feeding M2. No other article seeded more than one module, and no article was counted twice within a module, so the two-source rule is always a two-article rule. Three further sources were scanned only within named sections, to keep mechanism-specific text out of the wrong module; the restrictions are listed in Supplementary Note S1.

A gene entered a module only if named in at least two of that module's seed sources; symbols were HGNC-normalised; no gene could belong to two modules, overlaps being resolved by majority of seed sources with ties dropped from both.

Genes were extracted from review full text rather than from background knowledge, with sections concerning therapy, prevention, diagnosis, biomarkers or imaging removed before scanning, so that no cardioprotective agent could influence module membership. Every candidate gene the builder rejected, every symbol resolution, and every overlap tie is recorded verbatim in Supplementary Note S1, written at the time of extraction and frozen with the module definitions. All 35 seed-source entries were re-verified by PMID against Europe PMC; every one is a real, review-typed article with a matching year.

Final module sizes in the primary LCC were M1 = 34, M2 = 15, M3 = 13 and M4 = 15 genes, with zero HGNC mapping loss (Supplementary Table S2).

### 2.4 Cardioprotectant target sets

Sixteen agents tested as cardioprotection in prospective cardio-oncology trials were specified in advance: dexrazoxane, enalapril, lisinopril, candesartan, valsartan, carvedilol, metoprolol, nebivolol, bisoprolol, spironolactone, eplerenone, atorvastatin, rosuvastatin, sacubitril/valsartan, dapagliflozin and empagliflozin.

Targets were taken from DGIdb using an explicit per-drug allow-list of spellings rather than fuzzy matching, because DGIdb files drugs under salt forms, metabolites and fixed-dose combinations. Six of the sixteen agents — atorvastatin, candesartan, dapagliflozin, enalapril, lisinopril and nebivolol — return no DGIdb record under their base name alone, and each was mapped through the pre-specified allow-list of accepted spellings for that agent; this is why all sixteen have mapped targets in the largest connected component. Fuzzy matching was not used, as it would wrongly incorporate metabolites and combination products, and the DrugBank backfill specified in the protocol was unavailable (Section 2.2). The accepted spellings for every agent, the exclusions and the per-agent target counts are given in Supplementary Table S1, and every drug-target-database-interaction edge in Supplementary Table S4.

`direction_coverage` — the fraction of a drug's targets for which at least one DGIdb row states an interaction type, and so a direction of effect — was recorded per drug as an explicit measure of how much of the sign problem remains.

Five agents with no plausible cardioprotective mechanism and no cardio-oncology trial were specified as negative controls: loratadine, omeprazole, levothyroxine, montelukast and ranitidine, with finasteride named in the protocol as the fallback should ranitidine have no target in the LCC. The written selection criterion required the absence of a cardioprotective indication and of a cardio-oncology trial; it did not require the absence of cardiac pharmacology, a weakness addressed in Sections 3.4 and 4.1.

### 2.5 Proximity metric

The primary metric was closest-distance proximity [3]: for target set *T* and module *M*, the mean over *t* in *T* of the shortest-path distance to the nearest module gene. Because the interactome is study-biased, the analysed quantity is a z-score against 1000 random (*T'*, *M'*) pairs drawn by binned degree matching (at least 100 nodes per bin), matching the degree distribution of the target set and of the module separately. Menche separation *S*<sub>AB</sub> [4] was reported as a secondary metric and never promoted. The binary cutoff was fixed at z < -1.0. Random seed 20261117 was frozen and is printed in every output.

### 2.6 Decision gates

Five gates were specified in advance, each returning PASS, CONDITIONAL or FAIL with the numbers producing the call; a FAIL stops the study. **Gate 0** required every module to reach 15 genes after HGNC mapping and LCC filtering, returning CONDITIONAL if a module fell below that size while at least three modules survived, and FAIL if fewer than three survived. **Gate 1** required at least 12 of 16 protectants to have mapped targets, and returned CONDITIONAL if median `direction_coverage` fell below 0.5. **Gate 2** required at least eight protectant-module pairs with extractable trial evidence; below that the trial-outcome analysis was to be abandoned and the proximity landscape reported descriptively. **Gate 3** required dexrazoxane-M1 to fall within the top quartile of all computed z-scores. **Gate 4** required that no negative-control drug reach that quartile, one violation returning CONDITIONAL and two or more FAIL. Gates 0, 1, 3 and 4 were evaluated before unsealing; Gate 2 is reported in Section 3.5.

### 2.7 Exploratory analyses

Analyses not pre-specified are labelled exploratory throughout and cannot alter any recorded gate verdict: leave-one-target-out attribution; a module-selectivity index (z for one module minus the mean z for the other three); a calibration check on the Gate 4 criterion; a random-drug background of 100 DGIdb drugs with 3-60 LCC targets, sampled excluding all study drugs; and the three sensitivity analyses of Section 3.7, which were specified after the verification audit and are labelled accordingly.

### 2.8 Software

Analyses used Python 3.12 with NumPy, SciPy, networkx and Matplotlib. All code, configuration files, hashes and a complete run log — including abandoned runs and every protocol deviation — accompany this article.

### 2.9 Verification of the AI-assisted steps

A large language model (Claude, Anthropic) was used at three stages: it implemented the analysis code to the authors' written specification, it acted as the blinded module builder of Section 2.1, and it drafted portions of the text. The full declaration appears before the reference list. Because none of that output can be taken on trust, three verification programs were written and executed. Each uses no language model, each reads only the frozen input data and the frozen analysis outputs, and each is reported with the disagreements it found as well as the agreements.

**Verification of the extracted gene lists.** The publisher full text of all 34 seed articles was retrieved from Europe PMC and re-scanned by a deterministic dictionary scanner built from the frozen HGNC complete set. For every one of the 269 declared gene-source citations the scanner asks a purely mechanical question: does the approved symbol, a previous symbol or an HGNC alias of that gene occur as a token in the text of that article? Two passes were run — the whole article body except the reference list, and the same text with the therapy, prevention, diagnosis, biomarker and imaging sections removed — together with a strict pass that discards any token HGNC also lists for a different approved symbol. The scanner tests whether the declared citations are textual facts and whether the two-source rule survives on confirmed citations alone. It cannot distinguish a mechanistic mention from a biomarker or off-target mention, so it audits the precision of the declared lists and not their completeness; the builder's own contextual adjudications are in Supplementary Note S1.

**Verification of the drug-target assignments.** Every agent's target set was re-derived from the frozen DGIdb distribution and the frozen HGNC set by an independently written program that does not reuse the analysis code, and compared symbol by symbol with the target sets the analysis used, together with the per-agent direction coverage and the question of which agents have a DGIdb record under their base name.

**Human re-extraction of the gene lists.** Alongside the three programs, the second author (M.F.) re-read all 34 seed articles and re-derived the module genes from them under the construction rules of Section 2.3, then compared his result with the frozen lists. He was not blinded: the frozen lists and their per-gene provenance were available to him before he began. This check therefore establishes that a human reader working from the same articles arrives at the same genes, but it is a confirmation of the extraction rather than a replication of it free of confirmation bias (Section 4.1, limitation 9).

**Verification of the computational outputs.** The primary interactome was rebuilt from the frozen STRING distribution by a separate program, with its own protein-to-symbol mapping and its own largest-connected-component extraction in networkx, and the headline proximity values recomputed with compiled multi-source shortest paths from SciPy — a different algorithm from the hand-written breadth-first search over a sparse adjacency matrix used in the analysis — against an independently written degree-matched sampler seeded independently of the analysis. Node and edge counts and observed closest-distance values are exact arithmetic and must agree; z-scores are Monte-Carlo quantities and are expected to agree only to within the sampling error of 1000 permutations, so a 10,000-permutation estimate is also reported.

## 3. Results

### 3.1 Gate outcomes

| Gate | Verdict | Numbers |
|---|---|---|
| 0 module viability | CONDITIONAL | M3 = 13 genes (<15); 3 of 4 modules met the minimum |
| 1 target coverage | CONDITIONAL | 16/16 protectants mapped; median `direction_coverage` 0.42 |
| 2 evaluable pairs | not recorded | 13 evaluable pairs identified, 7 after the pre-specified exclusion of discordant evidence; trial-outcome analysis stopped at Gate 4 (Section 3.5) |
| 3 positive control | **PASS** | dexrazoxane-M1 z = -2.651; cutoff -1.602; 4.7th percentile |
| 4 negative control | **FAIL** | 2 violations, both levothyroxine: M2 -2.645, M3 -3.125 |

Gate 1's CONDITIONAL verdict is a substantive limitation: for most of these drugs DGIdb does not record whether the interaction is inhibition or activation, so the analysis locates where a drug acts, not whether it opposes the mechanism.

### 3.2 The positive control was recovered, through TOP2B

Dexrazoxane against the anthracycline module reached the 4.7th percentile of all 64 protectant-module z-scores (Fig. 2). The result strengthened monotonically with interactome confidence — 12.5th percentile at STRING 400, 4.7th at 700, and 0.0th at 900, where it was the single most proximal pair in the study — and passed in five of six threshold-by-metric arms, failing only under the secondary *S*<sub>AB</sub> metric at the lowest threshold (Table 1).

Dexrazoxane was also the most module-*selective* agent in the panel (Fig. 1): z = -2.65 against the anthracycline module but +0.46, +0.29 and +0.20 against the anti-HER2, VEGF and proteasome modules. Its exploratory selectivity index (-2.97) was the most extreme of all 64 pairs.

Exploratory leave-one-target-out attributed the signal to a single gene. Removing TOP2B from dexrazoxane's five-target set moved z from -2.651 to -0.764 (delta = +1.887); no other target shifted it by more than 0.66. TOP2B has degree 15 in the primary graph, so this is not an artefact of hub connectivity. The method therefore recovered the correct pair through the gene that mediates the toxicity [1].

### 3.3 Cardioprotectants are closer to cardiotoxicity modules than drugs in general

Because the pre-specified negative-control set contained only five agents, an exploratory random-drug background was constructed: 100 DGIdb drugs with 3-60 LCC targets, sampled at random with all study drugs excluded, giving 400 background drug-module pairs.

Cardioprotectants were significantly closer to the cardiotoxicity modules than this background (median z -0.722 versus -0.361; mean -0.855 versus -0.362; permutation two-sided *p* = 0.0022). Only 16.8% of background pairs fell inside the protectant top quartile, against the 25% expected if the two groups were exchangeable (Fig. 3).

This test is conservative: the background drugs were not screened for cardiac activity, so any genuinely cardioactive drug among them works against the observed difference.

### 3.4 The negative-control gate failed, and the criterion was mis-calibrated

Levothyroxine reached z = -2.645 against the anti-HER2 module and -3.125 against the VEGF module, despite sharing **no gene** with either, and was negative against all four modules. Its DGIdb targets are dominated by broad transcriptional regulators — THRA, THRB, PPARG, NFE2L2, AHR — together with the cardiac transcription factor NKX2-5. Exploratory leave-one-target-out showed the effect was distributed rather than attributable to any one gene: the two largest single-target contributions were delta = +0.508 (AHR) and delta = +0.461 (NOX3), and every leave-one-out left z below -2.1.

Two things were wrong, and they are separable. The first is the control itself. Levothyroxine satisfied the written selection criterion, which asked only for the absence of a cardioprotective indication and of a cardio-oncology trial; it does not satisfy the criterion the study needed, which is the absence of cardiac pharmacology. Thyroid hormone acts on the myocardium through thyroid hormone receptors, and a negative control for a cardiotoxicity proximity analysis should not have been an agent with a recognised cardiac action. Exploratory re-evaluation shows how much of the verdict this one choice carries: with levothyroxine removed from the control set, and with levothyroxine replaced by finasteride — the fallback control named in the protocol itself — Gate 4 returns PASS in both cases, because no other control reaches the quartile at the primary threshold (Supplementary Table S5). This does not revise the verdict. It locates it.

The second is the criterion. A quartile contains 25% of values by construction, so if the five controls were exchangeable with the protectants one would expect five of the twenty control pairs inside it. Two were observed. Across arms, the negative controls were in fact *farther* from the modules than the cardioprotectants (permutation two-sided *p* = 0.0027 at STRING 400, *p* = 0.0168 at 700, *p* = 0.152 at 900; Table 2). Gate 4 as written demanded zero overlap between two distributions that overlap by construction, a criterion almost no method could satisfy.

The recorded verdict is nevertheless retained as FAIL. It was pre-specified, it was executed, and it is reported as it fell; the calibration and composition analyses are exploratory and change the interpretation, not the result.

### 3.5 Why the trial-outcome analysis was not performed

The protocol's original question was whether proximity predicts cardioprotection trial success. That analysis was not run, for two reasons recorded before unsealing.

First, a FAIL at Gate 4 stops the study by pre-specification. The sealed outcome file was therefore never opened; it appears in version control only in the initial commit.

Second, and independently, assembling the sealed ground truth established that the evidence base cannot support the question. No completed prospective randomised cardioprotection trial was identified against VEGF-pathway or proteasome-inhibitor cardiac toxicity, so two of four modules can contribute no evaluable pairs at all. Among the thirteen evaluable pairs, the pre-specified exclusion of pairs with discordant trial evidence left a 4-versus-3 comparison, for which the two-sided exact Wilcoxon rank-sum has an attainable-*p* floor of 0.0571 and therefore cannot reach significance however strong the effect. Every trial-positive pair belonged to the anthracycline module and every trial-null pair to the anti-HER2 module, so outcome status was perfectly confounded with module identity — an identifiability failure that no increase in sample size within this design would remove.

These are properties of the published trial literature, established before the interactome was built, and are reported so that others do not repeat the design.

### 3.6 Verification of the AI-assisted steps

Three programs, none of which uses a language model, were run against the three AI-assisted steps. Their outputs are summarised in Table 3 and given in full in Supplementary Note S2.

**The extracted gene lists reproduced completely.** The publisher full text of all 34 seed articles was retrieved and re-scanned. All 269 declared gene-source citations were confirmed as textual facts, and all 78 module genes retain two or more confirmed naming sources, under the whole-body pass and under the section-restricted pass alike. Under the strict pass, which discards any token HGNC also lists for a different approved symbol, 267 citations are confirmed and 77 genes keep two sources. Six citations failed the first run of the scanner; each was traced to a spelling its lexicon did not hold — PGC-1beta for PPARGC1B, a typographic hyphen in NF-kappaB, and list items concatenated without whitespace by the XML parser — and not to an absent gene. The lexicon and the parser were corrected; no declared citation was altered or removed.

Two findings survive the audit and are reported rather than repaired. PDGFRB, one of the thirteen M3 genes, is named by a beta-specific spelling in only one of its four seed sources, the other three writing the receptor-family token PDGFR; under the builder's own rule that a family name is not a gene symbol, three of its four supports are weak. The sensitivity analysis in Section 3.7 shows that removing it changes nothing material. MAP3K7 is supported only by the token TAK1, which HGNC also lists as an alias of NR2C2; both sources define it as transforming growth factor-beta-activated kinase 1, so the assignment is correct, but it is the kind of ambiguity that a mechanical check surfaces and a disclosure statement does not.

What this audit does not establish is completeness. The scanner cannot tell a mechanistic mention from a biomarker, an off-target kinase or a different disease, and between 131 and 168 further HGNC symbols are token-present in two or more sources of each module without entering it. The builder's contextual rejections are listed individually, with the sentence that produced each, in Supplementary Note S1; under-inclusion remains a limitation (Section 4.1, limitations 8 and 9).

**A human re-extraction concurred.** The second author re-read all 34 seed articles and re-derived the module genes under the construction rules, independently of the scanner. He concurred with the frozen lists: no gene was added, removed or reassigned between modules, and the module definitions are unchanged from the frozen file committed before any proximity value existed. The extraction has therefore been checked both mechanically, against the words of the articles, and by a human reader against their meaning — the latter being the judgement the scanner explicitly cannot make. Because the frozen lists were available to him beforehand, this is a confirmation rather than a blinded replication, and we report it as such (Section 4.1, limitation 9).

**The drug-target assignments reproduced exactly.** All 22 agents — the 16 cardioprotectants, the 5 negative controls and the protocol's fallback control — were re-derived from the frozen DGIdb distribution by an independently written program, and every target set in the primary largest connected component matched the analysis symbol for symbol, as did the per-agent direction coverage and its median of 0.42. The audit confirms the coverage statement of Section 2.4 directly: 6 of the 16 cardioprotectants (atorvastatin, candesartan, dapagliflozin, enalapril, lisinopril, nebivolol) return no DGIdb record under the base name alone, and all 16 acquire targets through the pre-specified allow-list.

**The computational outputs reproduced exactly where arithmetic, and within Monte-Carlo error where sampled.** Rebuilding the primary interactome from the frozen STRING distribution through a different protein-to-symbol mapping and a different graph library gave 15,726 nodes and 234,156 edges, identical to the analysis, with module sizes unchanged. The observed closest-distance values agreed exactly for all six headline pairs, including d = 1.200 for dexrazoxane against M1. The z-scores, computed with compiled multi-source shortest paths against an independently written degree-matched sampler and an independent random seed, agreed to 0.09 or better; at 10,000 permutations dexrazoxane-M1 gives z = -2.603 against the recorded -2.651. Leave-one-target-out, recomputed from scratch, again attributed the anthracycline signal to TOP2B, with delta = +1.872 against the recorded +1.887 and no other target exceeding +0.66.

### 3.7 Sensitivity analyses

Three exploratory sensitivity analyses were run after the verification audit, on the independently rebuilt interactome.

**Direction of effect.** Restricting each drug's target set to those targets for which DGIdb records an interaction type, and therefore a direction, is the strongest available test of whether a proximity hit reflects pharmacology rather than adjacency. The positive control survives it and sharpens: dexrazoxane against M1 moves from z = -2.65 on all five targets to z = -3.36 on the two targets with a recorded direction, both of them recorded as inhibition of topoisomerase. The leading false positive attenuates: levothyroxine moves from -2.645 to -1.71 against M2 and from -3.125 to -1.30 against M3 on the three of its sixteen targets with a recorded direction, the latter no longer inside the primary top quartile. Dexrazoxane's three off-module z-scores remain near zero (Fig. 4). The comparison is confounded with target-set size and cannot be read as a formal test, but it points the same way as the rest of the study: what proximity measures well is where a drug with known pharmacology acts, and what inflates it is a large set of undirected associations with broad regulators.

**Negative-control composition.** Reported in Section 3.4.

**Module membership.** The verification audit found that PDGFRB, one of the thirteen M3 genes in the primary LCC, is named by a beta-specific spelling in only one of its four seed sources, the other three writing the receptor-family token PDGFR. Removing PDGFRB from M3 changes the M3 z-scores of dexrazoxane, levothyroxine, carvedilol and valsartan by 0.06 to 0.20 and alters no gate outcome or conclusion. M3 as built is retained for every recorded result; repair after inspecting module contents is the degree of freedom pre-specification exists to prevent.

## 4. Discussion

A protocol fixed entirely in advance recovered the clearest known case of mechanism-matched cardioprotection, on a generic human interactome with no cardiac tissue context, and did so through topoisomerase-2beta — the gene that actually mediates anthracycline cardiotoxicity [1]. Dexrazoxane was not merely proximal to the anthracycline module; it was proximal to that module and to no other, the signal sharpened as low-confidence interactions were removed, and it sharpened again when the analysis was restricted to the drug-target edges whose direction is on record. That is a meaningful validation of network proximity as an instrument in cardiotoxicity, and it was obtained under conditions that make post-hoc tuning detectable.

The class-level finding extends this. Cardioprotectants sat closer to cardiotoxicity modules than a random drug background at *p* = 0.0022, under a test made conservative by not screening the background for cardiac activity. Interactome position therefore carries real information about which drugs engage cardiotoxicity biology.

The limits are equally clear, and they are limits on what the quantity means rather than on how precisely it was computed. Levothyroxine — no cardioprotective indication, no cardio-oncology trial, and no gene shared with the modules it scored against — was among the most proximal agents examined. Closest-distance proximity with a degree-matched null asks whether targets lie near a module more than chance allows given how well studied they are. It does not ask whether those targets *regulate* the module, or in which direction, or whether the drug's effect on them opposes the mechanism or reinforces it. With median direction coverage of 0.42, the sign of the drug-target edge is unknown for most agents, and the STRING edge is unsigned in every case. A proximity result is therefore evidence about location, not about counteraction, and no statement in this paper should be read as showing that any compound opposes a cardiotoxicity mechanism. Thyroid hormone receptors and the other broad transcriptional regulators in levothyroxine's target set are close to all cardiac biology without being specific to any of it. Group-level discrimination coexists with drug-level false positives.

Three methodological conclusions follow for network pharmacology generally. First, negative controls belong in proximity studies as a matter of routine, and they must be selected for the absence of pharmacology in the target tissue, not merely for the absence of an indication; in this study the controls were the only thing that revealed the specificity ceiling, and the one badly chosen control was also the one that failed the gate. Second, quartile-threshold criteria are badly calibrated as specificity tests. A rule that no control may enter the top quartile is far stricter than it sounds, because the quartile is defined to contain a quarter of the data. A distributional comparison against a sampled background, as in Section 3.3, is the better instrument, and we would recommend it in place of threshold-crossing rules. Third, where the drug-target evidence records a direction, restricting to that subset is informative about how much of a proximity signal is pharmacology; here it separated the true positive from the false one.

A fourth conclusion concerns the use of AI assistants in computational toxicology. An assistant that writes pipeline code and extracts information from literature produces exactly the kind of output that is cheap to generate and expensive to trust, and disclosure alone does nothing to make it trustworthy. What makes it checkable is that the artefacts it produces are themselves mechanical claims: that a gene is named in a particular article, that a database row assigns a target to a drug, that a graph has a given number of edges. Each of those can be re-derived by a program that uses no language model, and in this study each was. What a program cannot re-derive is the judgement of whether a sentence is about a mechanism at all, which is why the mechanical audit here is paired with a co-author's re-reading of the same 34 articles. We would suggest that AI-assisted analyses in this field be expected to ship with such verification, and that the verification report its disagreements; ours found a real one, in the receptor-family token supporting PDGFRB, which a disclosure statement would never have surfaced.

For cardio-oncology specifically, the most consequential finding may be the one in Section 3.5. Two of the four major cardiotoxicity mechanisms have no completed cardioprotection trial, and among the mechanisms that do, trial outcome is perfectly confounded with mechanism identity. Any study proposing to relate mechanism matching to trial success should establish this before building anything.

### 4.1 Limitations

Limitations 1-7 were written into the protocol before results existed and are reported with what the study subsequently showed. Limitations 8 and 9 arise from the verification audit.

1. **No direction of effect.** STRING edges are undirected and unsigned, and median `direction_coverage` was 0.42, so for most agents even the drug-target edge direction is unknown. The analysis locates where a drug acts, not whether it opposes the mechanism: a proximity hit is consistent with, but is not evidence of, a drug counteracting the mechanism it scores against. This is the limitation most directly responsible for the levothyroxine result, and the directed-edge sensitivity analysis of Section 3.7 measures but does not remove it.
2. **Literature-defined modules.** Gene sets derive from reviews, not from cardiac perturbation data. The two-source rule and pre-commitment constrain but do not remove this. Detection also requires a review to write a gene symbol: no proteasome subunit entered the proteasome module, because across all seven seed reviews only PSMB10 is written as a symbol, once. Adding PSMB5 would have been fabrication.
3. **A single positive control.** Gate 3 rests on one drug-module pair, because dexrazoxane is the only cardioprotection pair on which the field agrees. No second positive control exists to add.
4. **Interactome study bias.** The degree-matched null addresses edge count but neither module composition, drawn from the same biased literature, nor regulatory reach.
5. **Module construction rules.** M3 reached only 13 genes, below the pre-specified minimum. The overlap tie-break — majority of seed sources — is biased when modules have unequal numbers of sources: the anti-HER2 module had 13 seed entries and the VEGF module 8, so shared signalling nodes migrated systematically to the former, and NOS3 was removed from both on an exact tie despite being core VEGF biology. These were recorded and deliberately not repaired.
6. **Not cardiac-specific.** STRING is a generic human interactome; an interaction that does not occur in myocardium is weighted identically to one that does.
7. **Single-analyst adjudication.** Outcome coding was performed by one reader; no second independent coder was available.

8. **Verification establishes precision, not completeness.** The deterministic scanner confirmed every declared gene-source citation and the two-source rule for every module gene, and it identified one gene supported in three of four sources only by a receptor-family token. It cannot establish that the modules are complete. A symbol can be token-present in two of a module's sources and still belong in none of them — as a biomarker, an off-target kinase, or a mention of a different disease — and between 131 and 168 further HGNC symbols are token-present in two or more sources of each module. The builder's contextual rejections are documented individually in Supplementary Note S1, and the second author's re-extraction (limitation 9) addressed this directly by working from the articles rather than from the lists, but under-inclusion is bounded by neither the audit nor the protocol.
9. **The human re-extraction was not blinded.** The second author re-read all 34 seed articles and re-derived the module genes under the construction rules, concurring with the frozen lists, so the extraction has been checked by a human reader and not only mechanically. He was not blinded: the frozen lists and their per-gene provenance were available before he began, so confirmation bias cannot be excluded and the check is a confirmation rather than an independent replication. A blinded re-extraction, in which a second reader derives the lists with no sight of the first, remains the stronger design and was not performed. The frozen gene lists, their per-gene provenance and the PMCIDs of the full texts are archived so that any reader can repeat the extraction blind.

## 5. Conclusion

Under full pre-specification, interactome proximity recovered the dexrazoxane-topoisomerase-2beta axis from the anthracycline cardiotoxicity module, and separated cardioprotective drugs from a random drug background. It did not achieve drug-level specificity: an agent with no mechanistic relationship to the modules, but with real cardiac pharmacology, scored among the most proximal. Network proximity is usable as a screening instrument in cardio-oncology provided it is paired with negative controls chosen for the absence of pharmacology in the target tissue, with distributional rather than threshold-based criteria, and with the understanding that its hits are hypotheses about where a drug acts rather than evidence that it helps. Where parts of such a pipeline are AI-assisted, the mechanical claims that assistance produces can and should be re-derived by programs that use no language model; here that verification reproduced the extracted literature, the drug-target assignments and the interactome, and found one error that disclosure alone would have hidden.

## Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the authors used Claude (Anthropic) in three capacities. First, as a programming assistant, it implemented the analysis code to a written specification fixed by the authors before any data were downloaded; the interactome and its thresholds, the proximity metric, the null model, the binary cutoff, the gate criteria and the statistical tests were specified by the authors and were not delegated. Second, as the blinded module builder described in Section 2.1, it extracted candidate genes from the seed reviews under the two-source rule, recording the naming sources for each gene; it had no access to the sealed outcomes, the run log or the analysis, and queried no cardioprotective drug. Third, it drafted portions of the manuscript text. After using this tool the authors reviewed and edited the content as needed and take full responsibility for the content of the published article. No large language model is an author.

The verification of this assistance is reported as part of the study, in Sections 2.9 and 3.6 and in Supplementary Note S2, rather than being asserted here: the extracted gene lists, the drug-target assignments and the computed outputs were each re-derived by programs that use no language model, and the disagreements those programs found are reported with the agreements. No figure in this article was generated or altered by an AI tool; all figures are plotted directly from the analysis outputs by the accompanying code.

## CRediT authorship contribution statement

**Rugved Parmar:** Conceptualization, Methodology, Software, Formal analysis, Investigation, Data curation, Validation, Visualization, Writing - original draft, Writing - review and editing. **Md Fahim:** Investigation, Validation, Writing - review and editing. **Adam Budzikowski:** Supervision, Validation, Writing - review and editing.

## Declaration of competing interest

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

## Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

## Ethics

Not applicable. This study used only publicly available database and published-literature resources and involved no human participants, human material, human data or animals. Sex and gender are not applicable to the units of analysis, which are genes, drug-target assignments and protein-interaction edges; the seed literature from which the modules derive does not report sex-stratified mechanism data, and no sex- or gender-based analysis was therefore possible.

## Data availability

All data, code and derived results supporting this study are publicly available at https://github.com/Rugved3-droid/mmc01 and are archived immutably at https://doi.org/10.5281/zenodo.25547575, the concept DOI, which resolves to the most recent version; the snapshot accompanying this submission is v1.0-comptox (https://doi.org/10.5281/zenodo.25547576). STRING v12.0, DGIdb and the HGNC complete set were obtained from their public distributions; the exact files used are identified by SHA-256 in the provenance record of that archive. The archive contains the frozen module definitions with per-gene source provenance, the drug-target assignments with per-edge provenance, proximity results for every arm, the gate outputs, the sealed outcome file with its hash, the three verification programs and their outputs, and the complete run log. Key integrity hashes: sealed outcomes 16a1bf84d9369805e773bf2cc0dc624db0816865fc906c9d451826d2cf53fb50; committed predictions 56018d7324ebf2543f850f11e4669cab4124a2d35f03349a3c55e0f2a34ee63a; frozen modules 95f84b7b46e8d3ae08afe8d0b03ba1913c7c3906f315b5e2f060d8ccf8ba2c65. The commit history shows that the sealed outcome file was added once and never subsequently modified or read; because a repository history is under its owner's control, that record is also fixed in the deposited snapshot, which cannot be altered after deposit. Precomputed shortest-path distance matrices are regenerable from the supplied code and are not redistributed. Full texts of the 34 seed articles are not redistributed; they are retrievable by the PMCIDs listed in Supplementary Table S3 and the retrieval script is included.

## References

1. S. Zhang, X. Liu, T. Bawa-Khalfe, L.S. Lu, Y.L. Lyu, L.F. Liu, E.T.H. Yeh, Identification of the molecular basis of doxorubicin-induced cardiotoxicity, Nat. Med. 18 (2012) 1639-1642. https://doi.org/10.1038/nm.2919.
2. E.C. de Baat, R.L. Mulder, S. Armenian, E.A.M. Feijen, H. Grotenhuis, M.M. Hudson, A.M.C. Mavinkurve-Groothuis, L.C.M. Kremer, E.C. van Dalen, Dexrazoxane for preventing or reducing cardiotoxicity in adults and children with cancer receiving anthracyclines, Cochrane Database Syst. Rev. 9 (2022) CD014638. https://doi.org/10.1002/14651858.CD014638.pub2.
3. E. Guney, J. Menche, M. Vidal, A.L. Barabasi, Network-based in silico drug efficacy screening, Nat. Commun. 7 (2016) 10331. https://doi.org/10.1038/ncomms10331.
4. J. Menche, A. Sharma, M. Kitsak, S.D. Ghiassian, M. Vidal, J. Loscalzo, A.L. Barabasi, Uncovering disease-disease relationships through the incomplete interactome, Science 347 (2015) 1257601. https://doi.org/10.1126/science.1257601.
5. D. Szklarczyk, R. Kirsch, M. Koutrouli, K. Nastou, F. Mehryary, R. Hachilif, A.L. Gable, T. Fang, N.T. Doncheva, S. Pyysalo, P. Bork, L.J. Jensen, C. von Mering, The STRING database in 2023: protein-protein association networks and functional enrichment analyses for any sequenced genome of interest, Nucleic Acids Res. 51 (2023) D638-D646. https://doi.org/10.1093/nar/gkac1000.
6. M. Cannon, J. Stevenson, K. Stahl, R. Basu, A. Coffman, S. Kiwala, J.F. McMichael, K. Kuzma, D. Morrissey, K. Cotto, E.R. Mardis, O.L. Griffith, M. Griffith, A.H. Wagner, DGIdb 5.0: rebuilding the drug-gene interaction database for precision medicine and drug discovery platforms, Nucleic Acids Res. 52 (2024) D1227-D1235. https://doi.org/10.1093/nar/gkad1040.
7. R.L. Seal, B. Braschi, K. Gray, J. McClay, S. Tweedie, E.A. Bruford, Genenames.org: the HGNC and PGNC resources in 2026, Nucleic Acids Res. 54 (2026) D1098-D1107. https://doi.org/10.1093/nar/gkaf1229.
8. R. Arrigoni, E. Jirillo, C. Caiati, Pathophysiology of doxorubicin-mediated cardiotoxicity, Toxics 13 (2025) 277. https://doi.org/10.3390/toxics13040277.
9. V. Bhutani, F. Varzideh, S. Wilson, U. Kansakar, S.S. Jankauskas, G. Santulli, Doxorubicin-induced cardiotoxicity: a comprehensive update, J. Cardiovasc. Dev. Dis. 12 (2025) 207. https://doi.org/10.3390/jcdd12060207.
10. W. Li, Y. Zhang, Y. Wei, G. Ling, Y. Zhang, Y. Li, S. Guo, N. Tan, L. Ma, W. Li, Q. Sun, W. Wang, Y. Wang, New insights into mitochondrial quality control in anthracycline-induced cardiotoxicity: molecular mechanisms, therapeutic targets, and natural products, Int. J. Biol. Sci. 21 (2025) 507-523. https://doi.org/10.7150/ijbs.103810.
11. G. Qing, C. Huang, J. Pei, B. Peng, Alteration of cardiac energetics and mitochondrial function in doxorubicin-induced cardiotoxicity: molecular mechanism and prospective implications (Review), Int. J. Mol. Med. 56 (2025) 183. https://doi.org/10.3892/ijmm.2025.5624.
12. Y. Goswami, N. Sharma, U. Navik, Doxorubicin-induced cardiotoxicity: is ferroptosis the primary driver or a downstream amplifier?, EXCLI J. 25 (2026) 974-990. https://doi.org/10.17179/excli2026-9516.
13. P. Zhang, Z. Wu, X. Pan, X. Chen, W. Xia, Z. Peng, C. Zhou, J. Xiang, L. Wang, D. Li, K. Luo, C. Huang, Ferroptosis in doxorubicin-induced cardiotoxicity: from molecular mechanisms to therapeutic strategies and clinical management paradigms, Rev. Cardiovasc. Med. 27 (2026) 46166. https://doi.org/10.31083/rcm46166.
14. H.A. Saeed, N.A. Mohammed Ali, R.T. Othman, Anthracycline- and HER2-induced cardiotoxicity: mechanisms, current strategies, and the emerging role of dapagliflozin as a targeted cardioprotective agent, Cardiooncology 11 (2025) 100. https://doi.org/10.1186/s40959-025-00386-7.
15. H. Eaton, K.N. Timm, Mechanisms of trastuzumab induced cardiotoxicity - is exercise a potential treatment?, Cardiooncology 9 (2023) 22. https://doi.org/10.1186/s40959-023-00172-3.
16. M. Lin, W. Xiong, S. Wang, Y. Li, C. Hou, C. Li, G. Li, The research progress of trastuzumab-induced cardiotoxicity in HER-2-positive breast cancer treatment, Front. Cardiovasc. Med. 8 (2021) 821663. https://doi.org/10.3389/fcvm.2021.821663.
17. N.F. Ponde, M. Lambertini, E. de Azambuja, Twenty years of anti-HER2 therapy-associated cardiotoxicity, ESMO Open 1 (2016) e000073. https://doi.org/10.1136/esmoopen-2016-000073.
18. C.E. Rupert, K.L. Coulombe, The roles of neuregulin-1 in cardiac development, homeostasis, and disease, Biomark. Insights 10 (2015) 1-9. https://doi.org/10.4137/bmi.s20061.
19. Y. Wang, J. Wei, P. Zhang, X. Zhang, Y. Wang, W. Chen, Y. Zhao, X. Cui, Neuregulin-1, a potential therapeutic target for cardiac repair, Front. Pharmacol. 13 (2022) 945206. https://doi.org/10.3389/fphar.2022.945206.
20. M. Tana, R. Piccinini, G. Pinterpe, E. Porreca, R. Berardi, C. Tana, Cardiotoxicity of antitumor agents: therapeutic challenges in heart failure with reduced and preserved ejection fraction, Int. J. Mol. Sci. 27 (2026) 2973. https://doi.org/10.3390/ijms27072973.
21. P. Szubinska-Balaban, A. Klotzka, K. Ziolkowska, P. Marciniak-Stepak, J. Niedzielska, F. Russo, A.A. Suleiman, F. Glista, A. Kuczmarska, E. Bukowska-Olech, Genetic and molecular determinants of cancer therapy-related cardiovascular toxicity, Cardiovasc. Toxicol. 26 (2026) 113. https://doi.org/10.1007/s12012-026-10191-y.
22. Z. Yang, W. Wang, X. Wang, Z. Qin, Cardiotoxicity of epidermal growth factor receptor 2-targeted drugs for breast cancer, Front. Pharmacol. 12 (2021) 741451. https://doi.org/10.3389/fphar.2021.741451.
23. A.C.A. Santos Nussbaum, M. Antonini, A. Mattar, F. Bacal, J. Monte Real, Cardiotoxicity of monoclonal antibody-based therapies in breast cancer: a contemporary narrative review, Cardiooncology 12 (2026) 82. https://doi.org/10.1186/s40959-026-00490-2.
24. Z. Vermeulen, V.F. Segers, G.W. De Keulenaer, ErbB2 signaling at the crossing between heart failure and cancer, Basic Res. Cardiol. 111 (2016) 60. https://doi.org/10.1007/s00395-016-0576-z.
25. A.S. Hervent, G.W. De Keulenaer, Molecular mechanisms of cardiotoxicity induced by ErbB receptor inhibitor cancer therapeutics, Int. J. Mol. Sci. 13 (2012) 12268-12286. https://doi.org/10.3390/ijms131012268.
26. X. Zhang, Y. Yin, Q. Yu, X. Chen, Y. Cheng, Review of the clinical status of cardiotoxicity of HER-2 positive breast cancer targeted therapeutic drugs, Front. Oncol. 14 (2024) 1492203. https://doi.org/10.3389/fonc.2024.1492203.
27. C. Lee, M.J. Kim, A. Kumar, H.W. Lee, Y. Yang, Y. Kim, Vascular endothelial growth factor signaling in health and disease: from molecular mechanisms to therapeutic perspectives, Signal Transduct. Target. Ther. 10 (2025) 170. https://doi.org/10.1038/s41392-025-02249-0.
28. K. Florek, D. Mendyka, K. Gomulka, Vascular endothelial growth factor (VEGF) and its role in the cardiovascular system, Biomedicines 12 (2024) 1055. https://doi.org/10.3390/biomedicines12051055.
29. E. Salvatorelli, C. Ceci, P. Menna, G. Minotti, G. Graziani, O. Franzese, VEGF-a signalling at the vascular-immune interface: impact of anti-angiogenic agents on cardiovascular homeostasis and anthracycline-induced injury, Cardiooncology 12 (2026) 136. https://doi.org/10.1186/s40959-026-00560-5.
30. N.L. Palaskas, J.H. Kim, S.F.L. Moreno, B. Casso-Chapa, N.I. Beinart, N. Nnanna, K.C.O. Mendoza, A. Deswal, S.W. Yusuf, E. Koutroumpakis, J.I. Abe, M.S. Ewer, Onco-hypertension: hypertension induced by VEGF pathway inhibition, Front. Cardiovasc. Med. 13 (2026) 1748445. https://doi.org/10.3389/fcvm.2026.1748445.
31. A. Mishra, M.A.H. Khan, R. Jamal, I. Kadhim, J.D. Imig, VEGF signaling and targeted therapies in cancer: molecular mechanisms, clinical applications, resistance, and cardiorenal toxicities, Int. J. Mol. Sci. 27 (2026) 9376. https://doi.org/10.3390/ijms27209376.
32. S. Nihei, K. Saito, K. Kudo, VEGF inhibitor-induced proteinuria: the role of hypertension and vascular endothelial dysfunction, J. Pharm. Health Care Sci. 12 (2026) 81. https://doi.org/10.1186/s40780-026-00586-y.
33. G. Singh, I. Bharaj, J. Bettencourt, A.K. Sekhon, G. Singh, A. Sidhu, E.Z. Diaz, S. Paika, A. Leon, A. Brar, G. Brar, I. Padda, A. Andrade, Metabolomic profiling of tyrosine kinase inhibitor-induced endothelial dysfunction and cardiovascular toxicity, Metabolites 16 (2026) 200. https://doi.org/10.3390/metabo16030200.
34. Y. Li, B. Wang, D. Zhang, Y. Xin, X. Wang, Hypertension associated with systemic therapy for hepatocellular carcinoma and management strategies, Front. Pharmacol. 17 (2026) 1780200. https://doi.org/10.3389/fphar.2026.1780200.
35. X. Qian, M. Yao, J. Xu, N. Dong, S. Chen, From cancer therapy to cardiac safety: the role of proteostasis in drug-induced cardiotoxicity, Front. Pharmacol. 15 (2024) 1472387. https://doi.org/10.3389/fphar.2024.1472387.
36. Y. Gao, D. Zhou, X. Bai, Y. Wang, C. Wang, L. Bi, Carfilzomib in multiple myeloma: unraveling cardiac toxicities - from mechanisms to diagnosis and management, Front. Pharmacol. 16 (2025) 1570017. https://doi.org/10.3389/fphar.2025.1570017.
37. A.R. Chatrathi, K. Patel, N. Saini, N.L. Palaskas, Cardiotoxicity induced by multiple myeloma therapies: mechanistic convergence across proteasome inhibitors, CAR-t, and bispecific antibodies, Blood Cancer J. 16 (2026) 129. https://doi.org/10.1038/s41408-026-01481-3.
38. J. Zhu, Z. Qiu, Y. Xu, Q. Guo, S. Yang, Y. Zhao, B. Shi, The ubiquitin system in heart and vessel pathobiology: from mechanisms to therapeutic strategies, Genes Dis. 13 (2026) 102023. https://doi.org/10.1016/j.gendis.2025.102023.
39. J.E. Garcia Torres, N. Frey, A.Y. Rangrez, Cardiovascular diseases and cancer: convergent proteostasis networks at the crossroads of mechanisms and therapeutic opportunities, MedComm 7 (2026) e70892. https://doi.org/10.1002/mco2.70892.
40. J. Li, D. Zhang, M. Wiersma, B.J.J.M. Brundel, Role of autophagy in proteostasis: friend and foe in cardiac diseases, Cells 7 (2018) E279. https://doi.org/10.3390/cells7120279.
41. J.A. Espitia-Corredor, F. Olivares-Silva, C. Alanis-Cubillos, Y. Deng, Z.V. Wang, Beyond autophagic flux: selective autophagy adaptors and cargo prioritization in cardiac disease, Cardiol. Plus 11 (2026) 134-150. https://doi.org/10.1097/cp9.0000000000000161.

## Figure captions

**Fig. 1.** Proximity landscape. Sixteen cardioprotectants and five negative-control drugs against four cardiotoxicity modules, degree-matched proximity z at STRING 700 on a shared colour scale. Negative values indicate closer-than-null proximity. Dexrazoxane shows the most module-selective profile in the panel.

**Fig. 2.** Gate 3 positive control. All 64 protectant-module z-scores plotted individually at each STRING threshold, with dexrazoxane-M1 marked against the pre-specified top-quartile cutoff. The positive control strengthens as interactome confidence increases.

**Fig. 3.** Specificity. Cardioprotectant versus negative-control proximity z by threshold arm, with gate violations ringed, alongside the 100-drug random background distribution.

**Fig. 4.** Exploratory directed-edge sensitivity. For each headline drug-module pair, the degree-matched proximity z computed on all of the drug's targets (filled symbols) and on the subset of targets for which DGIdb records an interaction type, and therefore a direction of effect (open symbols). Fractions give the number of targets retained. The dashed line is the pre-specified top-quartile cutoff at STRING 700. The positive control strengthens under the restriction; the negative control that failed Gate 4 attenuates, and against the VEGF module falls outside the quartile.

**Graphical abstract.** Three panels: dexrazoxane's module-selective proximity profile across the four cardiotoxicity modules; the TOP2B dependency of the anthracycline-module signal under leave-one-target-out; and the proximity distribution of the sixteen cardioprotectants against the 100-drug random background.

## Tables

**Table 1.** Gate 3 and Gate 4 outcomes at every STRING threshold under both the primary closest-distance z and the secondary *S*<sub>AB</sub> metric. All arms are reported; none was dropped. Gate 4 is shown under both readings of the protocol's ambiguous "violation" unit (drug-module pair, and distinct drug).

| Arm | Top-quartile cutoff | dexrazoxane-M1 | Percentile | Gate 3 | Gate 4 (by pair) | Gate 4 (by drug) | Violating controls |
|---|---|---|---|---|---|---|---|
| 400 / z | -1.299 | -1.689 | 12.5% | PASS | CONDITIONAL | CONDITIONAL | levothyroxine |
| 400 / *S*<sub>AB</sub> | 0.192 | 0.198 | 28.1% | FAIL | FAIL | FAIL | levothyroxine, loratadine, omeprazole |
| **700 / z (primary)** | **-1.602** | **-2.651** | **4.7%** | **PASS** | **FAIL** | CONDITIONAL | levothyroxine |
| 700 / *S*<sub>AB</sub> | 0.284 | 0.234 | 15.6% | PASS | FAIL | CONDITIONAL | loratadine |
| 900 / z | -1.170 | -3.432 | 0.0% | PASS | FAIL | FAIL | levothyroxine, loratadine, ranitidine |
| 900 / *S*<sub>AB</sub> | 0.377 | 0.117 | 7.8% | PASS | CONDITIONAL | CONDITIONAL | levothyroxine |

**Table 2.** Exploratory calibration of the Gate 4 criterion. A top quartile contains 25% of values by construction, so five of the twenty negative-control pairs would be expected inside it if controls and cardioprotectants were exchangeable.

| Arm | Controls in top quartile | Expected by chance | Protectant median z | Control median z | Permutation *p* |
|---|---|---|---|---|---|
| 400 / z | 1 | 5.0 | -0.359 | +0.545 | 0.0027 |
| 700 / z | 2 | 5.0 | -0.722 | -0.052 | 0.0168 |
| 900 / z | 6 | 5.0 | -0.560 | -0.058 | 0.1518 |

**Table 3.** Verification of the three AI-assisted steps. Every figure is produced by a program that uses no language model, reading only the frozen input data and the frozen analysis outputs.

| Step verified | Programme | What was re-derived | Result |
|---|---|---|---|
| Literature extraction | deterministic HGNC dictionary scanner over publisher full text | 269 gene-source citations across 34 articles | 269/269 confirmed; 78/78 genes keep two or more sources; 1 weak support reported (PDGFRB) |
| Drug-target assignment | independent re-derivation from the frozen DGIdb and HGNC files | target sets, direction coverage and base-name coverage for 22 agents | 22/22 target sets identical; median direction coverage 0.42 reproduced; 6 agents with no base-name record identified |
| Interactome and proximity | independent graph rebuild and compiled shortest paths, independent seed | primary LCC, six headline closest-distance values, their z-scores and leave-one-target-out | LCC 15,726 nodes / 234,156 edges identical; all six distances identical; z within 0.09; TOP2B again the dominant target |

## Supplementary material

Supplementary Table S1, per-agent drug-target derivation; Table S2, module genes with naming sources and verification status; Table S3, the 35 module-source entries; Table S4, every drug-target-database-interaction edge; Table S5, exploratory sensitivity analyses; Note S1, the blinded builder's recorded adjudications; Note S2, the verification report.
