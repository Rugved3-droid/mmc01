Pre-registered interactome analysis of four cancer-therapy cardiotoxicity mechanisms recovers the dexrazoxane–topoisomerase-2β axis

**Article type:** Research Article

Rugved Parmar¹, Md Fahim¹, Adam Budzikowski¹

¹ SUNY Downstate Health Sciences University, Brooklyn, New York, USA

**Corresponding author:** Rugved Parmar, SUNY Downstate Health Sciences University, Brooklyn, New York, USA. E-mail: rugved.parmar@downstate.edu

## Abstract

Cancer-therapy cardiotoxicity is mechanistically heterogeneous, yet cardioprotection has largely been attempted with the same neurohormonal agents across unrelated mechanisms. We asked whether protein-interaction network proximity between a drug's targets and the molecular module of a specific cardiotoxicity reflects that mechanism, under a protocol fixed entirely in advance. Four cardiotoxicity modules — anthracycline, anti-HER2, VEGF-pathway and proteasome-inhibitor — were assembled from 34 published mechanism reviews (35 module-source entries) under a two-source-per-gene rule by a builder blinded to all outcome information. Closest-distance proximity to the targets of 16 cardioprotectants was computed on STRING v12.0 against a 1000-permutation degree-matched null, at three confidence thresholds, with all parameters, the binary cutoff and four decision gates specified before any data were read. The pre-specified positive control passed: dexrazoxane against the anthracycline module reached z = −2.651 (4.7th percentile of 64 pairs), passing in five of six threshold-by-metric arms and strengthening with interactome confidence to the most proximal pair of all at STRING 900. Leave-one-target-out attributed this to TOP2B (Δz = +1.887), the established mediator of anthracycline cardiotoxicity. Cardioprotectants were significantly closer to cardiotoxicity modules than a 100-drug random background (median z −0.722 vs −0.361; p = 0.0022). However, levothyroxine, sharing no gene with either module, entered the top quartile against two of them, and the pre-specified negative-control gate failed. Interactome proximity carries genuine mechanistic signal in cardiotoxicity but lacks drug-level specificity, and quartile-threshold criteria are poorly calibrated as specificity tests.

**Graphical Abstract:** A three-panel summary is provided in the Graphical Abstract section: dexrazoxane's module-selective proximity profile; the TOP2B dependency of the anthracycline-module signal; and the proximity distribution of cardioprotectants against a random drug background.

**Keywords:** cardio-oncology; anthracycline cardiotoxicity; topoisomerase-2β; network pharmacology; dexrazoxane; pre-registration

**Abbreviations:** APC, article processing charge; CTRCD, cancer-therapy-related cardiac dysfunction; DGIdb, Drug–Gene Interaction Database; HGNC, HUGO Gene Nomenclature Committee; LCC, largest connected component; LVEF, left ventricular ejection fraction; PPI, protein–protein interaction; TOP2B, topoisomerase-2β.

## 1. Introduction

Cardiotoxicity from cancer therapy is not one disease. Anthracycline cardiomyopathy, anti-HER2 cardiac dysfunction, VEGF-pathway inhibitor cardiovascular toxicity and proteasome-inhibitor cardiac injury proceed through distinct molecular processes. Anthracycline injury is initiated in large part through topoisomerase-2β in cardiomyocytes [6]; anti-HER2 dysfunction follows interruption of neuregulin–ERBB signalling; VEGF-pathway toxicity is vascular and endothelial; proteasome-inhibitor toxicity is a proteostatic failure.

Cardioprotection trials have not respected these distinctions. The same renin–angiotensin blockers and beta-blockers have been tested across mechanisms, with inconsistent results. The one agent whose protective mechanism is molecularly matched to its target toxicity — dexrazoxane, acting on the topoisomerase-2β/iron axis of anthracycline injury — is also the one with the most consistent evidence of benefit [7].

This raises a question that is testable computationally. If a cardioprotectant's molecular targets sit close to the molecular machinery of a specific cardiotoxicity, does that proximity reflect the mechanism? Network proximity has become a standard instrument for such questions [1, 2], but it is normally applied without pre-specification and without negative controls, so its behaviour in a domain where the right answer is partly known has not been established.

We therefore fixed a protocol in advance — interactome, thresholds, metric, null model, drug list, cutoff and four decision gates — and executed it. Two gates were designed to be falsifying. A positive-control gate required dexrazoxane to be recovered against the anthracycline module; failure would mean the method cannot find the clearest case in its own domain. A negative-control gate required drugs with no cardioprotective rationale to stay out of the top quartile.

Electrical endpoints, including QT prolongation, were excluded by design: an undirected, unsigned PPI graph cannot represent state- and use-dependent ion-channel block, and including such endpoints would make the analysis indefensible.

## 2. Materials and Methods

### 2.1 Pre-specification and integrity controls

Every analytic parameter was fixed in a written protocol before any data were downloaded. Three controls enforced this in code rather than by intention.

**Sealing.** Cardioprotection trial outcomes were extracted, coded and sealed by SHA-256 *before* the interactome was built, so that the outcome set could not be assembled after seeing which drug–module pairs scored well. Analysis code refuses to read the sealed file until a verifying commitment exists.

**Commitment.** After computing proximity for all 64 protectant–module pairs, every z-score and its binary class under the pre-specified cutoff were written to a predictions file, hashed (SHA-256 56018d73…), and committed to version control before any gate could permit unsealing.

**Blinded module construction.** Modules were built by a separate agent given only the construction rules of §2.3 and the index agents, with no access to the sealed outcomes, the run log, or the analysis. It never queried any cardioprotective drug. This was adopted because the protocol's ordering requires outcomes to be sealed first, leaving the analyst who then defines the modules already aware of them.

All three confidence thresholds and both proximity definitions are reported in every table; no arm was dropped.

### 2.2 Data sources

STRING v12.0 (*Homo sapiens*, 9606) protein links, protein information and aliases [3]; DGIdb interactions [4]; and the HGNC complete set [5] were each downloaded once, hashed, and frozen. DrugBank, specified in the protocol as a target backfill, requires a licensed download and was not used; the resulting coverage is reported in full and was tested by a pre-specified gate.

Undirected graphs were built from the combined score at thresholds 400, 700 (primary) and 900, with every symbol normalised to an HGNC-approved symbol before entering the graph. Analysis was restricted to the largest connected component (LCC): 19,221 nodes / 919,509 edges at 400; **15,726 nodes / 234,156 edges at 700**; 11,605 nodes / 99,615 edges at 900.

### 2.3 Cardiotoxicity modules

Four modules were seeded from named published mechanism reviews: M1 anthracycline cardiomyopathy [8–14], M2 anti-HER2 cardiac dysfunction [14–26], M3 VEGF-pathway inhibition [27–34], M4 proteasome-inhibitor cardiac dysfunction [35–41]. One review [14] addresses both anthracycline and anti-HER2 cardiotoxicity and seeded both modules, so the 35 module-source entries comprise 34 distinct articles. A gene entered a module only if named in at least two of that module's seed sources; symbols were HGNC-normalised; no gene could belong to two modules, overlaps being resolved by majority of seed sources with ties dropped from both.

Genes were extracted from review full text rather than from background knowledge, with sections concerning therapy, prevention, diagnosis, biomarkers or imaging removed before scanning, so that no cardioprotective agent could influence module membership. All 35 seed-source entries (34 distinct articles) were independently re-verified by PMID against Europe PMC; every one is a real, review-typed article with a matching year.

Final module sizes in the primary LCC were M1 = 34, M2 = 15, M3 = 13 and M4 = 15 genes, with zero HGNC mapping loss.

### 2.4 Cardioprotectant target sets

Sixteen agents tested as cardioprotection in prospective cardio-oncology trials were specified in advance: dexrazoxane, enalapril, lisinopril, candesartan, valsartan, carvedilol, metoprolol, nebivolol, bisoprolol, spironolactone, eplerenone, atorvastatin, rosuvastatin, sacubitril/valsartan, dapagliflozin and empagliflozin.

Targets were taken from DGIdb using an explicit per-drug allow-list of spellings rather than fuzzy matching, because DGIdb files drugs under salt forms, metabolites and fixed-dose combinations. Six of the sixteen agents return no DGIdb record under their base name alone; each was mapped through the pre-specified allow-list of accepted spellings for that agent, so all sixteen have mapped targets in the largest connected component (Gate 1, §3.1). Fuzzy matching was not used, as it would wrongly incorporate metabolites and combination products, and the DrugBank backfill specified in the protocol was unavailable (§2.2). The accepted spellings for every agent, the exclusions, and the resulting per-agent target counts, source databases and interaction types are given in Supplementary Table S1 and recorded in the accompanying code.

direction_coverage — the fraction of a drug's targets whose DGIdb interaction type states a direction — was recorded per drug as an explicit measure of how much of the sign problem remains.

Five agents with no plausible cardioprotective mechanism and no cardio-oncology trial were specified as negative controls: loratadine, omeprazole, levothyroxine, montelukast and ranitidine.

### 2.5 Proximity metric

The primary metric was closest-distance proximity [1]: for target set *T* and module *M*, the mean over *t* ∈ *T* of the shortest-path distance to the nearest module gene. Because the interactome is study-biased, the analysed quantity is a z-score against 1000 random (*T′*, *M′*) pairs drawn by binned degree matching (≥100 nodes per bin), matching the degree distribution of the target set and of the module separately. Menche separation *S*AB [2] was reported as a secondary metric and never promoted. The binary cutoff was fixed at z < −1.0. Random seed 20261117 was frozen and is printed in every output.

### 2.6 Decision gates

Five gates were specified in advance, each returning PASS, CONDITIONAL or FAIL with the numbers producing the call; a FAIL stops the study. **Gate 0** required every module to reach 15 genes after HGNC mapping and LCC filtering, returning CONDITIONAL if a module fell below that size while at least three modules survived, and FAIL if fewer than three survived. **Gate 1** required ≥12 of 16 protectants to have mapped targets, and returned CONDITIONAL if median direction_coverage fell below 0.5. **Gate 2** required at least eight protectant–module pairs with extractable trial evidence; below that the trial-outcome analysis was to be abandoned and the proximity landscape reported descriptively. **Gate 3** required dexrazoxane–M1 to fall within the top quartile of all computed z-scores. **Gate 4** required that no negative-control drug reach that quartile, one violation returning CONDITIONAL and two or more FAIL. Gates 0, 1, 3 and 4 were evaluated before unsealing; Gate 2 is reported in §3.5.

### 2.7 Exploratory analyses

Analyses not pre-specified are labelled exploratory throughout and cannot alter any recorded gate verdict: leave-one-target-out attribution; a module-selectivity index (z for one module minus the mean z for the other three); a calibration check on the Gate 4 criterion; and a random-drug background of 100 DGIdb drugs with 3–60 LCC targets, sampled excluding all study drugs.

### 2.8 Software and declaration of AI assistance

Analyses used Python 3.12 with NumPy, SciPy and Matplotlib. All code, configuration files, hashes and a complete run log — including abandoned runs and every protocol deviation — accompany this article.

In accordance with publisher policy, the authors declare that a large language model (Claude, Anthropic) was used as a computational assistant at three stages of this work, under a protocol fixed by the authors before any data were downloaded.

**Implementation.** The assistant wrote the analysis code to the authors' written specification. The interactome and its thresholds, the proximity metric, the null model, the binary cutoff, the gate criteria and the statistical tests were all fixed by the authors in the protocol and were not delegated.

**Literature extraction.** The assistant acted as the blinded module builder described in §2.1, extracting candidate genes from the seed reviews under the two-source rule with the naming sources recorded for each gene. It had no access to the sealed outcomes, the run log or the analysis, and queried no cardioprotective drug.

**Drafting.** The assistant drafted portions of the manuscript text, which the authors revised and approved. No large language model is an author.

All analytic decisions, the protocol, the gate definitions and the final interpretation are the responsibility of the authors. R.P. verified the numerical results against the output files and confirmed every cited reference by PMID against Europe PMC. [State here exactly what was checked in the extracted gene lists and drug–target assignments: for example, that every gene in the final module lists was read back against its named seed reviews, or that a random sample of n genes was, or that the per-agent target assignments in Supplementary Table S1 were checked directly against DGIdb.] An independent re-extraction by a second reader, blinded to the first, was not performed (§4.1, limitation 8). The frozen module definitions with per-gene source provenance, the drug–target assignments with per-edge provenance, the configuration files, the integrity hashes and the complete run log are archived (Data availability), so every result can be regenerated and every extracted gene traced to the review that named it without re-running the assistant.

## 3. Results

### 3.1 Gate outcomes

| **Gate** | **Verdict** | **Numbers** |
| --- | --- | --- |
| 0 module viability | CONDITIONAL | M3 = 13 genes (<15); 3 of 4 modules met the minimum |
| 1 target coverage | CONDITIONAL | 16/16 protectants mapped; median direction_coverage 0.42 |
| 2 evaluable pairs | not recorded | 13 evaluable pairs identified, 7 after the pre-specified exclusion of discordant evidence; trial-outcome analysis stopped at Gate 4 (§3.5) |
| 3 positive control | **PASS** | dexrazoxane–M1 z = −2.651; cutoff −1.602; 4.7th percentile |
| 4 negative control | **FAIL** | 2 violations, both levothyroxine: M2 −2.645, M3 −3.125 |

Gate 1's CONDITIONAL verdict is a substantive limitation: for most of these drugs DGIdb does not record whether the interaction is inhibition or activation, so the analysis locates where a drug acts, not whether it opposes the mechanism.

### 3.2 The positive control was recovered, through TOP2B

Dexrazoxane against the anthracycline module reached the 4.7th percentile of all 64 protectant–module z-scores (Fig. 2). The result strengthened monotonically with interactome confidence — 12.5th percentile at STRING 400, 4.7th at 700, and 0.0th at 900, where it was the single most proximal pair in the study — and passed in five of six threshold-by-metric arms, failing only under the secondary *S*AB metric at the lowest threshold (Table 1).

Dexrazoxane was also the most module-*selective* agent in the panel (Fig. 1): z = −2.65 against the anthracycline module but +0.46, +0.29 and +0.20 against the anti-HER2, VEGF and proteasome modules. Its exploratory selectivity index (−2.97) was the most extreme of all 64 pairs.

Exploratory leave-one-target-out attributed the signal to a single gene. Removing TOP2B from dexrazoxane's five-target set moved z from −2.651 to −0.764 (Δ = +1.887); no other target shifted it by more than 0.66. TOP2B has degree 15 in the primary graph, so this is not an artefact of hub connectivity. The method therefore recovered the correct pair through the gene that mediates the toxicity [6].

### 3.3 Cardioprotectants are closer to cardiotoxicity modules than drugs in general

Because the pre-specified negative-control set contained only five agents, an exploratory random-drug background was constructed: 100 DGIdb drugs with 3–60 LCC targets, sampled at random with all study drugs excluded, giving 400 background drug–module pairs.

Cardioprotectants were significantly closer to the cardiotoxicity modules than this background (median z −0.722 vs −0.361; mean −0.855 vs −0.362; permutation two-sided *p* = 0.0022). Only 16.8% of background pairs fell inside the protectant top quartile, against the 25% expected if the two groups were exchangeable.

This test is conservative: the background drugs were not screened for cardiac activity, so any genuinely cardioactive drug among them works against the observed difference.

### 3.4 The negative-control gate failed, and the criterion was mis-calibrated

Levothyroxine reached z = −2.645 against the anti-HER2 module and −3.125 against the VEGF module, despite sharing **no gene** with either, and was negative against all four modules. Its DGIdb targets are dominated by broad transcriptional regulators — THRA, THRB, PPARG, NFE2L2, AHR — together with the cardiac transcription factor NKX2-5. Exploratory leave-one-target-out showed the effect was distributed rather than attributable to any one gene: the two largest single-target contributions were Δ = +0.508 (AHR) and Δ = +0.461 (NOX3), and every leave-one-out left z below −2.1.

An exploratory calibration check shows that the gate itself was poorly posed. A quartile contains 25% of values by construction, so if the five controls were exchangeable with the protectants one would expect five of the twenty control pairs inside it. Two were observed. Across arms, the negative controls were in fact *farther* from the modules than the cardioprotectants (permutation two-sided *p* = 0.0027 at STRING 400, *p* = 0.0168 at 700, *p* = 0.152 at 900). Gate 4 as written demanded zero overlap between two distributions that overlap by construction, a criterion almost no method could satisfy.

The recorded verdict is nevertheless retained as FAIL. It was pre-specified, it was executed, and it is reported as it fell; the calibration analysis is exploratory and changes the interpretation, not the result.

### 3.5 Why the trial-outcome analysis was not performed

The protocol's original question was whether proximity predicts cardioprotection trial success. That analysis was not run, for two reasons recorded before unsealing.

First, a FAIL at Gate 4 stops the study by pre-specification. The sealed outcome file was therefore never opened; it appears in version control only in the initial commit.

Second, and independently, assembling the sealed ground truth established that the evidence base cannot support the question. No completed prospective randomised cardioprotection trial was identified against VEGF-pathway or proteasome-inhibitor cardiac toxicity, so two of four modules can contribute no evaluable pairs at all. Among the thirteen evaluable pairs, the pre-specified exclusion of pairs with discordant trial evidence left a 4-versus-3 comparison, for which the two-sided exact Wilcoxon rank-sum has an attainable-*p* floor of 0.0571 and therefore cannot reach significance however strong the effect. Every trial-positive pair belonged to the anthracycline module and every trial-null pair to the anti-HER2 module, so outcome status was perfectly confounded with module identity — an identifiability failure that no increase in sample size within this design would remove.

These are properties of the published trial literature, established before the interactome was built, and are reported so that others do not repeat the design.

## 4. Discussion

A protocol fixed entirely in advance recovered the clearest known case of mechanism-matched cardioprotection, on a generic human interactome with no cardiac tissue context, and did so through topoisomerase-2β — the gene that actually mediates anthracycline cardiotoxicity [6]. Dexrazoxane was not merely proximal to the anthracycline module; it was proximal to that module and to no other, and the signal sharpened as low-confidence interactions were removed. That is a meaningful validation of network proximity as an instrument in cardiotoxicity, and it was obtained under conditions that make post-hoc tuning detectable.

The class-level finding extends this. Cardioprotectants sat closer to cardiotoxicity modules than a random drug background at *p* = 0.0022, under a test made conservative by not screening the background for cardiac activity. Interactome position therefore carries real information about which drugs engage cardiotoxicity biology.

The limits are equally clear. Levothyroxine — no cardioprotective indication, no cardio-oncology trial, and no gene shared with the modules it scored against — was among the most proximal agents examined. The explanation is mechanistic rather than statistical. Closest-distance proximity with a degree-matched null asks whether targets lie near a module more than chance allows given how well studied they are. It does not ask whether those targets *regulate* the module or merely sit adjacent to it in an undirected graph. Thyroid hormone receptors and the other broad transcriptional regulators in levothyroxine's target set are close to all cardiac biology without being specific to any of it. Group-level discrimination therefore coexists with drug-level false positives, and a proximity hit for an individual agent is not evidence of mechanism matching.

Two methodological conclusions follow for network pharmacology generally. First, negative controls belong in proximity studies as a matter of routine; the cost of a handful of control drugs is negligible beside the cost of a false repurposing claim, and in this study the controls were the only thing that revealed the specificity ceiling. Second, quartile-threshold criteria are badly calibrated as specificity tests. A rule that no control may enter the top quartile is far stricter than it sounds, because the quartile is defined to contain a quarter of the data. A distributional comparison against a sampled background, as in §3.3, is the better instrument, and we would recommend it in place of threshold-crossing rules.

For cardio-oncology specifically, the most consequential finding may be the one in §3.5. Two of the four major cardiotoxicity mechanisms have no completed cardioprotection trial, and among the mechanisms that do, trial outcome is perfectly confounded with mechanism identity. Any study proposing to relate mechanism matching to trial success should establish this before building anything.

### 4.1 Limitations

Limitations 1–7 were written into the protocol before results existed and are reported with what the study subsequently showed.

1. **No direction of effect.** STRING edges are undirected and unsigned, and median direction_coverage was 0.42, so for most agents even the drug–target edge direction is unknown. The analysis locates where a drug acts, not whether it opposes the mechanism: a proximity hit is consistent with, but is not evidence of, a drug counteracting the mechanism it scores against. This is the limitation most directly responsible for the levothyroxine result.

2. **Literature-defined modules.** Gene sets derive from reviews, not from cardiac perturbation data. The two-source rule and pre-commitment constrain but do not remove this. Detection also requires a review to write a gene symbol: no proteasome subunit entered the proteasome module, because across all seven seed reviews only PSMB10 is written as a symbol, once. Adding PSMB5 would have been fabrication.

3. **A single positive control.** Gate 3 rests on one drug–module pair, because dexrazoxane is the only cardioprotection pair on which the field agrees. No second positive control exists to add.

4. **Interactome study bias.** The degree-matched null addresses edge count but neither module composition, drawn from the same biased literature, nor regulatory reach.

5. **Module construction rules.** M3 reached only 13 genes, below the pre-specified minimum. The overlap tie-break — majority of seed sources — is biased when modules have unequal numbers of sources: the anti-HER2 module had 13 reviews, one of which [14] also seeded the anthracycline module, and the VEGF module 8, so shared signalling nodes migrated systematically to the former, and NOS3 was removed from both on an exact tie despite being core VEGF biology. These were recorded and deliberately not repaired, since repair after inspecting module contents is precisely the degree of freedom pre-specification exists to prevent.

6. **Not cardiac-specific.** STRING is a generic human interactome; an interaction that does not occur in myocardium is weighted identically to one that does.

7. **Single-analyst adjudication.** Outcome coding was performed by one reader; no second independent coder was available.

8. **Verification of extracted information.** Module genes were extracted from the seed reviews by a blinded AI builder under the two-source rule, with the naming sources recorded for each gene, and the seed sources themselves were verified by PMID. An independent re-extraction by a second human reader was not performed, so systematic extraction error cannot be excluded. The frozen gene lists and their per-gene provenance are archived so that any reader can audit the extraction without repeating it.

Additionally, the negative-control set itself was flawed. Levothyroxine satisfied the written selection criterion — no cardioprotective indication and no cardio-oncology trial — but is not pharmacologically inert in the heart, and the criterion as written did not exclude agents with broad cardiovascular activity. It was not replaced, as substitution after seeing the result would invalidate the control. Future applications of this protocol will require negative controls to be free of known cardiac pharmacology as well as of cardioprotective indication.

## 5. Conclusion

Under full pre-specification, interactome proximity recovered the dexrazoxane–topoisomerase-2β axis from the anthracycline cardiotoxicity module, and separated cardioprotective drugs from a random drug background. It did not achieve drug-level specificity: an agent with no mechanistic relationship to the modules scored among the most proximal. Network proximity is usable as a screening instrument in cardio-oncology provided it is paired with negative controls and distributional rather than threshold-based criteria, and provided its hits are treated as hypotheses about where a drug acts rather than evidence that it helps.

## Statements and Declarations

**Funding.** No funding was received for conducting this study.

**Competing interests.** The authors have no competing interests to declare that are relevant to the content of this article.

**Ethics approval.** Not applicable. This study used only publicly available database and published-literature resources and involved no human participants, human material, human data or animals.

**Consent to participate / Consent to publish.** Not applicable.

**Data availability.** All data supporting this study are publicly available at https://github.com/Rugved3-droid/mmc01. STRING v12.0, DGIdb and HGNC were obtained from their public distributions; the exact files used are identified by SHA-256 in the provenance record in that repository. All derived data — module definitions with per-gene source provenance, drug–target assignments with per-edge provenance, proximity results for every arm, gate outputs, and the sealed outcome file with its hash — are included. Key integrity hashes: sealed outcomes 16a1bf84d9369805e773bf2cc0dc624db0816865fc906c9d451826d2cf53fb50; committed predictions 56018d7324ebf2543f850f11e4669cab4124a2d35f03349a3c55e0f2a34ee63a; frozen modules 95f84b7b46e8d3ae08afe8d0b03ba1913c7c3906f315b5e2f060d8ccf8ba2c65. The commit history shows that the sealed outcome file was added once and never subsequently modified or read.

**Code availability.** All analysis code, configuration files and the complete run log — including abandoned runs, protocol deviations and the superseded first draft — are available at https://github.com/Rugved3-droid/mmc01. Precomputed shortest-path distance matrices are regenerable from the supplied code and are not redistributed.

**Author contributions.** R.P. conceived the study, wrote the pre-registration protocol, defined the decision gates, implemented and executed all analyses, verified the numerical results against the output files, and drafted the manuscript. M.F. contributed to interpretation of the results and critically revised the manuscript for important intellectual content. A.B. supervised the work, contributed to interpretation, and critically revised the manuscript for important intellectual content. All authors read and approved the final manuscript. Use of an AI computational assistant is declared in Section 2.8.

## Figures

**Fig. 1** Proximity landscape. Sixteen cardioprotectants and five negative-control drugs against four cardiotoxicity modules, degree-matched proximity z at STRING 700 on a shared colour scale. Negative values indicate closer-than-null proximity. Dexrazoxane shows the most module-selective profile in the panel.

**Fig. 2** Gate 3 positive control. All 64 protectant–module z-scores plotted individually at each STRING threshold, with dexrazoxane–M1 marked against the pre-specified top-quartile cutoff. The positive control strengthens as interactome confidence increases.

**Fig. 3** Specificity. Cardioprotectant versus negative-control proximity z by threshold arm, with gate violations ringed, alongside the 100-drug random background distribution.

## Tables

**Table 1** Gate 3 and Gate 4 outcomes at every STRING threshold under both the primary closest-distance z and the secondary *S*AB metric. All arms are reported; none was dropped. Gate 4 is shown under both readings of the protocol's ambiguous "violation" unit (drug–module pair, and distinct drug).

| **Arm** | **Top-quartile cutoff** | **dexrazoxane–M1** | **Percentile** | **Gate 3** | **Gate 4 (by pair)** | **Gate 4 (by drug)** | **Violating controls** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 400 / z | −1.299 | −1.689 | 12.5% | PASS | CONDITIONAL | CONDITIONAL | levothyroxine |
| 400 / *S*AB | 0.192 | 0.198 | 28.1% | FAIL | FAIL | FAIL | levothyroxine, loratadine, omeprazole |
| **700 / z (primary)** | **−1.602** | **−2.651** | **4.7%** | **PASS** | **FAIL** | CONDITIONAL | levothyroxine |
| 700 / *S*AB | 0.284 | 0.234 | 15.6% | PASS | FAIL | CONDITIONAL | loratadine |
| 900 / z | −1.170 | −3.432 | 0.0% | PASS | FAIL | FAIL | levothyroxine, loratadine, ranitidine |
| 900 / *S*AB | 0.377 | 0.117 | 7.8% | PASS | CONDITIONAL | CONDITIONAL | levothyroxine |

**Table 2** Exploratory calibration of the Gate 4 criterion. A top quartile contains 25% of values by construction, so five of the twenty negative-control pairs would be expected inside it if controls and cardioprotectants were exchangeable.

| **Arm** | **Controls in top quartile** | **Expected by chance** | **Protectant median z** | **Control median z** | **Permutation *****p*** |
| --- | --- | --- | --- | --- | --- |
| 400 / z | 1 | 5.0 | −0.359 | +0.545 | 0.0027 |
| 700 / z | 2 | 5.0 | −0.722 | −0.052 | 0.0168 |
| 900 / z | 6 | 5.0 | −0.560 | −0.058 | 0.1518 |

## Graphical Abstract

**Graphical abstract.** Three panels: (i) dexrazoxane's module-selective proximity profile across the four cardiotoxicity modules; (ii) the TOP2B dependency of the anthracycline-module signal under leave-one-target-out; and (iii) the proximity distribution of the sixteen cardioprotectants against the 100-drug random background. [Image file to be supplied at submission.]

## References

1. Guney, E., Menche, J., Vidal, M., & Barabasi, A. L. (2016). Network-based in silico drug efficacy screening. *Nature Communications*, 7, 10331. https://doi.org/10.1038/ncomms10331

2. Menche, J., Sharma, A., Kitsak, M., Ghiassian, S. D., Vidal, M., Loscalzo, J., & Barabasi, A. L. (2015). Uncovering disease-disease relationships through the incomplete interactome. *Science*, 347(6224), 1257601. https://doi.org/10.1126/science.1257601

3. Szklarczyk, D., Kirsch, R., Koutrouli, M., Nastou, K., Mehryary, F., Hachilif, R., Gable, A. L., Fang, T., Doncheva, N. T., Pyysalo, S., Bork, P., Jensen, L. J., & von Mering, C. (2023). The STRING database in 2023: protein-protein association networks and functional enrichment analyses for any sequenced genome of interest. *Nucleic Acids Research*, 51(D1), D638-D646. https://doi.org/10.1093/nar/gkac1000

4. Cannon, M., Stevenson, J., Stahl, K., Basu, R., Coffman, A., Kiwala, S., McMichael, J. F., Kuzma, K., Morrissey, D., Cotto, K., Mardis, E. R., Griffith, O. L., Griffith, M., & Wagner, A. H. (2024). DGIdb 5.0: rebuilding the drug-gene interaction database for precision medicine and drug discovery platforms. *Nucleic Acids Research*, 52(D1), D1227-D1235. https://doi.org/10.1093/nar/gkad1040

5. Seal, R. L., Braschi, B., Gray, K., McClay, J., Tweedie, S., & Bruford, E. A. (2026). Genenames.org: the HGNC and PGNC resources in 2026. *Nucleic Acids Research*, 54(D1), D1098-D1107. https://doi.org/10.1093/nar/gkaf1229

6. Zhang, S., Liu, X., Bawa-Khalfe, T., Lu, L. S., Lyu, Y. L., Liu, L. F., & Yeh, E. T. (2012). Identification of the molecular basis of doxorubicin-induced cardiotoxicity. *Nature Medicine*, 18(11), 1639-1642. https://doi.org/10.1038/nm.2919

7. de Baat, E. C., Mulder, R. L., Armenian, S., Feijen, E. A., Grotenhuis, H., Hudson, M. M., Mavinkurve-Groothuis, A. M., Kremer, L. C., & van Dalen, E. C. (2022). Dexrazoxane for preventing or reducing cardiotoxicity in adults and children with cancer receiving anthracyclines. *Cochrane Database of Systematic Reviews*, 9, CD014638. https://doi.org/10.1002/14651858.CD014638.pub2

8. Arrigoni R, et al. Pathophysiology of Doxorubicin-Mediated Cardiotoxicity. Toxics. 2025;13:277. https://doi.org/10.3390/toxics13040277

9. Bhutani V, et al. Doxorubicin-Induced Cardiotoxicity: A Comprehensive Update. J Cardiovasc Dev Dis. 2025;12:207. https://doi.org/10.3390/jcdd12060207

10. Li W, et al. New insights into mitochondrial quality control in anthracycline-induced cardiotoxicity: molecular mechanisms, therapeutic targets, and natural products. Int J Biol Sci. 2025;21:507-523. https://doi.org/10.7150/ijbs.103810

11. Qing G, et al. Alteration of cardiac energetics and mitochondrial function in doxorubicin‑induced cardiotoxicity: Molecular mechanism and prospective implications (Review). Int J Mol Med. 2025;56:183. https://doi.org/10.3892/ijmm.2025.5624

12. Goswami Y, et al. Doxorubicin-induced cardiotoxicity: Is ferroptosis the primary driver or a downstream amplifier?. EXCLI J. 2026;25:974-990. https://doi.org/10.17179/excli2026-9516

13. Zhang P, et al. Ferroptosis in Doxorubicin-Induced Cardiotoxicity: From Molecular Mechanisms to Therapeutic Strategies and Clinical Management Paradigms. Rev Cardiovasc Med. 2026;27:46166. https://doi.org/10.31083/rcm46166

14. Saeed HA, et al. Anthracycline- and HER2-induced cardiotoxicity: mechanisms, current strategies, and the emerging role of dapagliflozin as a targeted cardioprotective agent. Cardiooncology. 2025;11:100. https://doi.org/10.1186/s40959-025-00386-7

15. Eaton H, et al. Mechanisms of trastuzumab induced cardiotoxicity - is exercise a potential treatment?. Cardiooncology. 2023;9:22. https://doi.org/10.1186/s40959-023-00172-3

16. Lin M, et al. The Research Progress of Trastuzumab-Induced Cardiotoxicity in HER-2-Positive Breast Cancer Treatment. Front Cardiovasc Med. 2021;8:821663. https://doi.org/10.3389/fcvm.2021.821663

17. Pondé NF, et al. Twenty years of anti-HER2 therapy-associated cardiotoxicity. ESMO Open. 2016;1:e000073. https://doi.org/10.1136/esmoopen-2016-000073

18. Rupert CE, et al. The roles of neuregulin-1 in cardiac development, homeostasis, and disease. Biomark Insights. 2015;10:1-9. https://doi.org/10.4137/bmi.s20061

19. Wang Y, et al. Neuregulin-1, a potential therapeutic target for cardiac repair. Front Pharmacol. 2022;13:945206. https://doi.org/10.3389/fphar.2022.945206

20. Tana M, et al. Cardiotoxicity of Antitumor Agents: Therapeutic Challenges in Heart Failure with Reduced and Preserved Ejection Fraction. Int J Mol Sci. 2026;27:2973. https://doi.org/10.3390/ijms27072973

21. Szubińska-Bałaban P, et al. Genetic and Molecular Determinants of Cancer Therapy-Related Cardiovascular Toxicity. Cardiovasc Toxicol. 2026;26:113. https://doi.org/10.1007/s12012-026-10191-y

22. Yang Z, et al. Cardiotoxicity of Epidermal Growth Factor Receptor 2-Targeted Drugs for Breast Cancer. Front Pharmacol. 2021;12:741451. https://doi.org/10.3389/fphar.2021.741451

23. Santos Nussbaum ACA, et al. Cardiotoxicity of monoclonal antibody-based therapies in breast cancer: a contemporary narrative review. Cardiooncology. 2026;12:82. https://doi.org/10.1186/s40959-026-00490-2

24. Vermeulen Z, et al. ErbB2 signaling at the crossing between heart failure and cancer. Basic Res Cardiol. 2016;111:60. https://doi.org/10.1007/s00395-016-0576-z

25. Hervent AS, et al. Molecular mechanisms of cardiotoxicity induced by ErbB receptor inhibitor cancer therapeutics. Int J Mol Sci. 2012;13:12268-12286. https://doi.org/10.3390/ijms131012268

26. Zhang X, et al. Review of the clinical status of cardiotoxicity of HER-2 positive breast cancer targeted therapeutic drugs. Front Oncol. 2024;14:1492203. https://doi.org/10.3389/fonc.2024.1492203

27. Lee C, et al. Vascular endothelial growth factor signaling in health and disease: from molecular mechanisms to therapeutic perspectives. Signal Transduct Target Ther. 2025;10:170. https://doi.org/10.1038/s41392-025-02249-0

28. Florek K, et al. Vascular Endothelial Growth Factor (VEGF) and Its Role in the Cardiovascular System. Biomedicines. 2024;12:1055. https://doi.org/10.3390/biomedicines12051055

29. Salvatorelli E, et al. VEGF-A signalling at the vascular-immune interface: impact of anti-angiogenic agents on cardiovascular homeostasis and anthracycline-induced injury. Cardiooncology. 2026;12:136. https://doi.org/10.1186/s40959-026-00560-5

30. Palaskas NL, et al. Onco-hypertension: hypertension induced by VEGF pathway inhibition. Front Cardiovasc Med. 2026;13:1748445. https://doi.org/10.3389/fcvm.2026.1748445

31. Mishra A, et al. VEGF Signaling and Targeted Therapies in Cancer: Molecular Mechanisms, Clinical Applications, Resistance, and Cardiorenal Toxicities. Int J Mol Sci. 2026;27:9376. https://doi.org/10.3390/ijms27209376

32. Nihei S, et al. VEGF inhibitor-induced proteinuria: the role of hypertension and vascular endothelial dysfunction. J Pharm Health Care Sci. 2026;12:81. https://doi.org/10.1186/s40780-026-00586-y

33. Singh G, et al. Metabolomic Profiling of Tyrosine Kinase Inhibitor-Induced Endothelial Dysfunction and Cardiovascular Toxicity. Metabolites. 2026;16:200. https://doi.org/10.3390/metabo16030200

34. Li Y, et al. Hypertension associated with systemic therapy for hepatocellular carcinoma and management strategies. Front Pharmacol. 2026;17:1780200. https://doi.org/10.3389/fphar.2026.1780200

35. Qian X, et al. From cancer therapy to cardiac safety: the role of proteostasis in drug-induced cardiotoxicity. Front Pharmacol. 2024;15:1472387. https://doi.org/10.3389/fphar.2024.1472387

36. Gao Y, et al. Carfilzomib in multiple myeloma: unraveling cardiac toxicities - from mechanisms to diagnosis and management. Front Pharmacol. 2025;16:1570017. https://doi.org/10.3389/fphar.2025.1570017

37. Chatrathi AR, et al. Cardiotoxicity induced by multiple myeloma therapies: mechanistic convergence across proteasome inhibitors, CAR-T, and bispecific antibodies. Blood Cancer J. 2026;16:129. https://doi.org/10.1038/s41408-026-01481-3

38. Zhu J, et al. The ubiquitin system in heart and vessel pathobiology: From mechanisms to therapeutic strategies. Genes Dis. 2026;13:102023. https://doi.org/10.1016/j.gendis.2025.102023

39. García Torres JE, et al. Cardiovascular Diseases and Cancer: Convergent Proteostasis Networks at the Crossroads of Mechanisms and Therapeutic Opportunities. MedComm (2020). 2026;7:e70892. https://doi.org/10.1002/mco2.70892

40. Li J, et al. Role of Autophagy in Proteostasis: Friend and Foe in Cardiac Diseases. Cells. 2018;7:E279. https://doi.org/10.3390/cells7120279

41. Espitia-Corredor JA, et al. Beyond autophagic flux: selective autophagy adaptors and cargo prioritization in cardiac disease. Cardiol Plus. 2026;11:134-150. https://doi.org/10.1097/cp9.0000000000000161
