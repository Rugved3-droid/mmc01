# Open items before uploading to Computational Toxicology

Everything in `submission/` is built and internally verified
(`python -I src/verify_comptox.py` — 69 checks, 0 failures). The items below
need a human decision or an account the pipeline does not have.

## Must be done before submitting

1. **Archive DOI.** The journal applies research-data Option C: the data must
   be deposited in a repository and the link given during submission. The
   manuscript's Data availability section carries the placeholder
   `[DATA REPOSITORY DOI TO BE INSERTED AT SUBMISSION]`. Create a Zenodo
   deposit from the GitHub repository (Zenodo → GitHub integration, then cut a
   release), and replace the placeholder with the concept DOI. The repository
   needs a tagged release and the MIT LICENSE it already has.
   Re-run `python -I src/build_comptox.py` afterwards.

2. **Co-author approval.** Md Fahim and Adam Budzikowski must approve the
   submission, the author order, the CRediT statement and the competing-interest
   declaration. The journal does not allow authorship changes after acceptance.

3. **Elsevier declarations tool.** The competing-interest declaration must be
   completed in the submission system's declarations tool as well; the generated
   `DeclarationOfCompetingInterest.docx` is the document to upload at the
   "attach/upload files" step. Confirm that no author holds an editorial or
   advisory-board role at Computational Toxicology (the document asserts this).

4. **Corresponding-author details.** Confirm that rugved.parmar@downstate.edu
   and the 450 Clarkson Avenue address are current, since the email is published
   with the article.

## Worth deciding

5. **Prior submission.** The study was declined by Cardiovascular Toxicology and
   is submitted here as a de novo manuscript, as that journal's editor
   suggested. The cover letter says so explicitly. Confirm you want that
   disclosed in the letter; we recommend keeping it.

6. **Preprint.** None exists. Elsevier permits preprint sharing and it would not
   count as prior publication.

7. **Co-submission.** The verification programs would make a plausible MethodsX
   co-submission (a reusable protocol for auditing AI-extracted gene sets). This
   carries an article publishing charge and is entirely optional.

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
