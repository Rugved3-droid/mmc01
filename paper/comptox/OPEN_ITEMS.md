# Open items before uploading to Computational Toxicology

Everything in `submission/` is built and internally verified
(`python -I src/verify_comptox.py` — 71 checks, 0 failures). The items below
need a human decision or an account the pipeline does not have.

## Must be done before submitting

1. ~~**Archive DOI.**~~ **Done, 2026-12-22.** The repository is archived on
   Zenodo through its GitHub integration. Concept DOI
   **10.5281/zenodo.25547575** (resolves to the newest version); this
   submission's snapshot is `v1.0-comptox`, DOI 10.5281/zenodo.25547576.
   Both are in the manuscript's Data availability section. The record took
   its title, authors, licence and keywords from `.zenodo.json`.
   Give the concept DOI when the submission system asks for the data link.

2. **Co-author approval.** Md Fahim and Adam Budzikowski must approve the
   submission, the author order, the CRediT statement and the competing-interest
   declaration. The journal does not allow authorship changes after acceptance.
   A draft message covering all five confirmations is in
   `paper/comptox/coauthor_approval_email.md` — it has not been sent.

3. **Elsevier declarations tool.** This one is genuinely yours: the tool lives
   inside the submission system and needs your login and an open submission. It
   produces a Word file that you then upload at the "attach/upload files" step.
   Note the journal's wording — "the declarations tool should always be
   completed" — so the `DeclarationOfCompetingInterest.docx` built here does not
   substitute for it; upload both. Select "I have nothing to declare" unless
   something has changed. This is the same item that is still outstanding on the
   SAN anchor Computational Toxicology submission, so it may be worth doing both
   at once.

4. **Corresponding-author details.** `rugved.parmar@downstate.edu` and 450
   Clarkson Avenue are carried over from the previous submission and cannot be
   checked from here. The address is published with the article and is where
   every editorial message will go, so confirm the mailbox is live and that you
   will keep access to it after any change of institution. An earlier note on
   this project recorded the institutional e-mail as unresolved — if that is
   still the case, resolve it before submitting rather than at proof stage.

## Worth deciding

These three are decisions, not blockers. Each is already implemented the way we
recommend; change them only if you disagree.

5. **Prior submission — disclosed, and we recommend keeping it.** The cover
   letter states plainly that Cardiovascular Toxicology declined the work, what
   the objection was, and that this is the de novo manuscript that editor
   invited. Leading with the rejection and the evidence that answers it is
   stronger than having an editor discover it.

6. **Preprint — none, and none needed.** Elsevier permits preprint sharing and it
   would not count as prior publication, so this is purely your call on
   visibility.

7. **MethodsX co-submission — not prepared.** The three verification programs
   would make a reusable protocol for auditing AI-extracted gene sets, and that
   is arguably the most portable thing here. It carries its own article
   publishing charge, so it is left out unless you want it.

## Package contents

| File | Purpose |
|---|---|
| `Manuscript.docx` | main text, double-spaced, line-numbered, tables embedded |
| `Highlights.docx` | 5 bullets, each under 85 characters |
| `GraphicalAbstract.png` | 4069 x 1442 px, 300 dpi |
| `Fig1.png` – `Fig4.png` | 600 dpi |
| `CoverLetter.docx` | |
| `DeclarationOfCompetingInterest.docx` | |
| `SupplementaryTables.docx`, `TableS1`–`TableS5` (`.tsv`) | |
| `SupplementaryNotes.docx` | Note S1 adjudication log, Note S2 verification report |

## Regenerating

```
python -I src/audit_fetch_fulltext.py     # 34 seed articles from Europe PMC
python -I src/audit_extraction.py         # deterministic re-extraction
python -I src/audit_targets.py            # independent drug-target re-derivation
python -I src/audit_proximity.py 700      # independent graph rebuild + proximity
python -I src/audit_sensitivity.py        # three sensitivity analyses
python -I src/make_figure4.py
python -I src/build_references_comptox.py --write
python -I src/build_supplementary.py
python -I src/build_comptox.py
python -I src/verify_comptox.py
```

`audit_proximity.py` takes roughly 20 minutes; it caches the rebuilt graph in
`audit/audit_graph_700.npz`, so later runs skip the STRING rebuild.
