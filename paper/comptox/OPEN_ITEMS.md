# Open items before uploading to Computational Toxicology

Everything in `submission/` is built and internally verified
(`python -I src/verify_comptox.py` — 69 checks, 0 failures). The items below
need a human decision or an account the pipeline does not have.

## Must be done before submitting

1. **Archive DOI.** The journal applies research-data Option C: the data must
   be deposited in a repository and the link given during submission. The
   manuscript's Data availability section carries the placeholder
   `[DATA REPOSITORY DOI TO BE INSERTED AT SUBMISSION]`.

   Prepared: `.zenodo.json` and `CITATION.cff` are in the repository, so the
   deposit will carry the right title, authors, licence and keywords with no
   manual metadata entry. The MIT `LICENSE` is already there.

   **Only you can do this, and the order matters.** Zenodo archives a GitHub
   release only if the integration was switched on *before* the release was
   created, so the repository has deliberately been left untagged:

   1. Sign in at zenodo.org with GitHub and authorise the account.
   2. Under *GitHub*, find `Rugved3-droid/mmc01` and flip its switch to **On**.
   3. Tell me, and I will cut release `v1.0-comptox` with `gh`; or run
      `gh release create v1.0-comptox --title "MMC-01 v1.0 (Computational
      Toxicology submission)" --notes-file paper/comptox/OPEN_ITEMS.md`.
   4. Zenodo mints a DOI within a minute or two. Take the **concept DOI** (the
      one that always resolves to the newest version), put it in the manuscript
      in place of the placeholder, and re-run `python -I src/build_comptox.py`.

   Alternative if you would rather not link GitHub: download the repository as a
   zip and upload it to Zenodo by hand as a new *Software* record. Same DOI,
   more clicks, and it will not update itself on later releases.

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
