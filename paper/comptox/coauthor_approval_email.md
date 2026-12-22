# Draft email to co-authors (not sent)

**To:** Md Fahim; Adam Budzikowski
**Subject:** MMC-01 — approval needed before I submit to Computational Toxicology

---

Dear Fahim, Dr Budzikowski,

Cardiovascular Toxicology declined our network-proximity cardiotoxicity
manuscript. The handling editor's main objection was not the science but the AI
assistance: we disclosed that a language model implemented the pipeline, did the
blinded literature extraction and drafted parts of the text, and the editor's
position was that disclosure without evidence of independent verification leaves
the results unverifiable. Three further points were raised — an apparent
contradiction in how we described DGIdb coverage for six agents, how we handled a
review that seeds two modules, that proximity cannot establish directionality,
and that levothyroxine was a poor choice of negative control. The editor invited
a de novo submission if those were addressed.

I have rebuilt the study for Computational Toxicology (Elsevier) and I would like
your approval before submitting. What changed:

1. **Verification is now part of the study, not a claim about it.** Three
   programs that use no language model re-derive the AI-assisted work. The full
   text of all 34 seed articles was re-fetched and re-scanned by a deterministic
   dictionary scanner: all 269 gene–source citations are confirmed and all 78
   module genes keep two or more confirmed sources. All 22 drug–target sets were
   re-derived from the frozen database files and reproduce exactly. The
   interactome was rebuilt by a different code path and gives the identical
   15,726 nodes and 234,156 edges, with all six headline distances identical.

2. **The audit found two things and we report both.** One M3 gene, PDGFRB, turns
   out to rest on the receptor-family token "PDGFR" in three of its four sources.
   We did not repair the module — that would be exactly the post-hoc freedom the
   pre-registration exists to prevent — but we show that removing it changes
   nothing. I think this is the most credible paragraph in the paper.

3. **New analysis on directionality.** Restricting to drug–target edges where the
   database records a direction strengthens dexrazoxane against the anthracycline
   module (z −2.65 to −3.36) and weakens levothyroxine (−3.13 to −1.30). That is
   a new figure and it answers the editor's point squarely.

4. **Levothyroxine is addressed head-on.** We now say plainly that our written
   selection criterion asked for the absence of a cardioprotective indication
   when it should have asked for the absence of cardiac pharmacology, and we show
   that Gate 4 passes if levothyroxine is removed or replaced by our own
   pre-registered fallback control. The recorded verdict stays FAIL.

Please confirm, by reply:

- that you approve submission to Computational Toxicology;
- the author order as Parmar, Fahim, Budzikowski — the journal does not permit
  authorship changes after acceptance, so this needs to be right now;
- your CRediT roles as stated: Fahim — Validation, Writing (review and editing);
  Budzikowski — Supervision, Validation, Writing (review and editing). Tell me if
  either understates what you did;
- that you have no competing interests to declare, financial or non-financial,
  and that neither of you holds an editorial or advisory-board role at
  Computational Toxicology;
- that you are content with the cover letter stating openly that the work was
  declined by Cardiovascular Toxicology and is submitted here de novo. I
  recommend keeping it: the editor invited it, and concealing it would look worse
  than disclosing it.

The manuscript, the supplementary material and the full verification report are
attached. All code and data are public at github.com/Rugved3-droid/mmc01.

Thanks,
Rugved
