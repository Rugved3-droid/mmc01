# Cover letter

Dear Editors,

We submit for consideration as a Research Article in *Computational Toxicology*
the manuscript "Pre-registered interactome analysis of four cancer-therapy
cardiotoxicity mechanisms, with deterministic verification of an AI-assisted
pipeline".

The work asks a methodological question that falls squarely within the journal's
scope of model evaluation, verification and validation: when protein-interaction
network proximity is used to relate a drug to the molecular module of a specific
toxicity, how much of the resulting signal is mechanism and how much is
artefact? We answer it by fixing every analytic parameter, the binary cutoff and
five decision gates in a written protocol before any data were downloaded, by
sealing the outcome set by SHA-256 before the interactome was built, and by
committing all 64 drug-module predictions to version control before any gate
could be opened.

The result is a calibration study rather than a discovery claim. The
pre-specified positive control passed: dexrazoxane against the anthracycline
module reached the 4.7th percentile of all 64 pairs, strengthened monotonically
with interactome confidence, and leave-one-target-out attributed the signal to
topoisomerase-2beta, the gene that mediates the toxicity. Cardioprotectants as a
class sat closer to the cardiotoxicity modules than a 100-drug random background.
But the pre-specified negative-control gate failed, on an agent sharing no gene
with the modules it scored against, and an exploratory calibration check shows
the gate criterion itself was mis-specified: a rule that no control may enter the
top quartile demands zero overlap between distributions that overlap by
construction. We report both the failure and the mis-calibration, and we identify
in the published trial literature an identifiability failure that makes the
protocol's original outcome question unanswerable in any study of this design.
Two of these findings are negative, and we think they are the most useful part
of the paper.

An earlier version of this work was submitted to another journal and declined,
principally on the ground that a large language model had been used as a
computational assistant for the pipeline, the literature extraction and part of
the drafting, and that no evidence of independent verification of the
AI-generated material had been supplied. We regard that as a fair objection, and
this manuscript is a de novo study that answers it with evidence rather than with
assurance. Three verification programs were written and executed, and the extraction was
additionally re-done by a co-author. All four are reported in the Methods, the
Results and the Supplementary material:

1. The full text of all 34 seed reviews was retrieved from Europe PMC and
   re-scanned by a deterministic dictionary scanner that uses no language model.
   All 269 declared gene-source citations were confirmed as textual facts, and
   all 78 module genes retain two or more confirmed naming sources. The audit
   also found, and we report, one gene whose support rests on a receptor-family
   token in three of its four sources, with a sensitivity analysis.
2. Every drug-target set was re-derived from the frozen database distribution by
   an independently written program; all 22 agents reproduced exactly, including
   the median direction coverage.
3. The primary interactome was rebuilt from the frozen STRING distribution by a
   different code path and the headline distances recomputed; the node and edge
   counts and the observed closest-distance values reproduced exactly.
4. Separately from the programs, the second author re-read all 34 seed articles
   and re-derived the module genes under the construction rules, concurring with
   the frozen lists; no gene was added, removed or reassigned. He was not
   blinded to those lists, and we say so in the limitations rather than claim
   more than the check supports.

We also now state explicitly what the earlier version left ambiguous: six of the
sixteen cardioprotectants return no record in DGIdb under their base name alone
and were mapped through the pre-specified allow-list of accepted spellings,
which is why all sixteen have mapped targets; the one review that seeds two
modules is identified; the proximity results are qualified throughout as
locating where a drug acts rather than showing that it opposes a mechanism, with
a directed-edge sensitivity analysis; and the weakness of the negative-control
selection criterion is addressed directly, with the gate re-evaluated under
alternative control sets as an exploratory analysis. The pre-registered verdicts
are reported exactly as they fell and none has been revised.

All code, configuration files, integrity hashes, the verification programs and
their outputs, and a complete run log including abandoned runs and every
protocol deviation, are publicly available. The manuscript has not been
published elsewhere and is not under consideration by another journal. All
authors approve the submission and declare no competing interests. The use of
generative AI is declared in a dedicated section before the reference list.

We have no preference as to reviewers and we exclude none.

Yours sincerely,

Rugved Parmar, on behalf of all authors
SUNY Downstate Health Sciences University, Brooklyn, New York, USA
