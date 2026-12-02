# refretract

Flags DOIs in a reference list that have a retraction in the Retraction Watch data. Python 3.8+, no dependencies.

    curl -L -o retraction_watch.csv https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv
    python3 refretract.py retraction_watch.csv references.txt
    python3 -m unittest test_refretract

Exit code 0: no retraction found; 1: at least one; 2: input error or no DOI in the input.
`--before YYYY-MM-DD` ignores later notices. Corrections and expressions of concern are printed, not counted.

## Limits

- Only references that carry a DOI are checked. A clean result does not mean the list is clean.
- A DOI broken across lines or glued to following text without a space is not recognised.
- Citing a retracted work can be intended (for example when discussing the retraction). Read before you act.
- Free tools such as Zotero's retraction notices cover the same need inside a reference manager.

## Measurement (2 December 2026)

`sample/` has the two scripts. 300 journals drawn at random (seed 20261202) from the 14,796 DOAJ journals with
APC=No; up to 60 Crossref `journal-article` records from 2025 per journal.

- 223 journals had 2025 records at Crossref. In 111 of them at least one of the inspected records (at most 60) had a
  reference DOI. The other 112 had none among those inspected; 9 of these have more than 60 records, so nothing is
  claimed about their remaining records.
- 2,758 sampled articles had at least one reference DOI. 22 of them (0.80 %, 95 % Wilson 0.53-1.20 %) cite a work
  that stood retracted at least 180 days before the article's publication date (reinstatements applied).
- 13 of those 111 journals (11.7 %, 95 % Wilson 7.0-19.0 %) had at least one such article.
- The 111 journals have a median of 28 records in 2025. As a what-if only: 28 articles at 0.8 % each would be about
  0.2 flagged articles a year. This is not an observed frequency per journal; hits are clustered in few journals.

Not covered: references without DOI, records beyond the first 60, intentional citations (not read by hand).
Articles are clustered by journal, so the article interval is too narrow. 14 of the 111 journals were cut at 60.
The data sources change daily; a rerun will differ.

Data: DOAJ journal CSV (https://doaj.org/csv), Crossref REST API, Retraction Watch data distributed by Crossref.
