# What to upload, and as which item type

Everything below is in `paper/comptox/submission/`.

## The upload map

| Upload as item type | File | Notes |
|---|---|---|
| Manuscript | `Manuscript.docx` | editable Word, single column, double spaced, line numbered |
| Title Page | `TitlePage.docx` | only if the system offers a separate Title Page item; the manuscript already carries the same details |
| **Abstract** | `Abstract.docx` | **the abstract TEXT, not the image** — see below |
| Highlights | `Highlights.docx` | filename contains "highlights", as the journal requires |
| Graphical Abstract | `GraphicalAbstract.png` | 4069 × 1442 px, 300 dpi |
| Figure | `Fig1.png`, `Fig2.png`, `Fig3.png`, `Fig4.png` | upload as four separate figures, in order, not as one file |
| Supplementary Material | `SupplementaryTables.docx` | caption below |
| Supplementary Material | `SupplementaryNotes.docx` | caption below |
| Conflict of Interest / Declaration | `DeclarationOfCompetingInterest.docx` | upload **in addition to** completing the declarations tool |
| Cover Letter | `CoverLetter.docx` | |

## The research-data fields, verbatim

The portal asks for a link that "will be published verbatim" and must start
with `https://`, plus a dataset title. Paste exactly:

**Link to data repository**

    https://doi.org/10.5281/zenodo.25547575

**Title of the data set**

    MMC-01: pre-registered interactome analysis of four cancer-therapy cardiotoxicity mechanisms, with deterministic verification of an AI-assisted pipeline

Use the `doi.org/` form, not the `zenodo.org/records/25547576` URL the browser
shows after following it: the record URL pins to one snapshot, whereas the
concept DOI resolves to the newest version. Checked end to end:
`doi.org/10.5281/zenodo.25547575` → `zenodo.org/doi/...` →
`zenodo.org/records/25547576` (200).

The title is the Zenodo record's own title, copied exactly, so that a reader
following the link lands on a page whose heading matches. This field generates
the published Data availability statement; the manuscript's own Data
availability section names the same two DOIs, so the two agree.

## "Abstract" versus "Graphical Abstract"

If the item list shows an entry labelled only **Abstract**, it wants the
abstract text as a file: upload `Abstract.docx`. The picture is a different
item, always labelled **Graphical Abstract** explicitly. Putting the image
under the plain "Abstract" item is a common slip and the submission usually
comes back asking for a file-type correction.

If the system instead gives a text box and asks you to paste the abstract,
`Abstract.txt` holds the same text as plain text, ready to paste without Word's
smart quotes. Keywords are in both files; if a separate keywords box exists,
enter the seven keywords there and they can be left out of the pasted abstract.

## The two supplementary files, and their captions

The journal asks for "a concise caption for each supplementary file". Paste
these when prompted.

**`SupplementaryTables.docx`** — Supplementary Tables S1–S5.
> Supplementary Tables. Table S1, per-agent drug–target derivation: accepted
> spellings, whether the agent has a DGIdb record under its base name, mapped
> targets, targets in the primary largest connected component, direction
> coverage, and whether the independent audit reproduced the set. Table S2, the
> 78 module genes with their naming seed sources and verification status under
> each pass of the deterministic scanner. Table S3, the 35 module-source entries
> (34 distinct articles) with PMID, PMCID and DOI. Table S4, every
> drug–target–database–interaction edge used in the study. Table S5, the three
> exploratory sensitivity analyses: directed-edge restriction, negative-control
> composition, and M3 without PDGFRB.

**`SupplementaryNotes.docx`** — Supplementary Notes S1–S2.
> Supplementary Notes. Note S1, the blinded module builder's adjudication log,
> reproduced verbatim from the frozen configuration file written at the time of
> extraction: every candidate gene rejected and why, every symbol resolution,
> every source restricted to named sections, and the overlap ties that removed
> genes from both modules. Note S2, the verification report: the three programs
> that re-derive the study's AI-assisted steps without a language model, the
> second author's re-extraction, and their results in full, including the
> disagreements found.

## What not to upload, and why

The five `TableS*.tsv` files are the machine-readable form of the same tables
that are already in `SupplementaryTables.docx`. They are in the Zenodo deposit
and the GitHub repository, both cited in Data availability, so uploading them
as well only duplicates content in the published supplementary material — and
the journal warns that supplementary files "appear online exactly as received",
which raw TSV does not do gracefully.

Upload them only if a reviewer or the editor asks for machine-readable tables.
They are kept in the submission folder so they are to hand if that happens.

## Order of operations in the portal

1. Enter title, authors and affiliations, matching `TitlePage.docx` exactly —
   the author order in the system must match the manuscript.
2. Paste or upload the abstract, and enter the seven keywords.
3. Upload the files per the map above.
4. Complete the **declarations tool** — select "I have nothing to declare" —
   and upload the Word file it produces, alongside
   `DeclarationOfCompetingInterest.docx`.
5. Give the research-data link: `10.5281/zenodo.25547575`.
6. Check the built PDF the system generates before approving it, especially
   that the four figures appear in order and the tables have not been mangled.
