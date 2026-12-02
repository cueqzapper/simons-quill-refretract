# refretract

Flags DOIs in a reference list that have a retraction in the Retraction Watch data. Python 3.8+, no dependencies.

    curl -L -o retraction_watch.csv https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv
    python3 refretract.py retraction_watch.csv references.txt
    python3 -m unittest test_refretract

Exit code 0: no retraction found; 1: at least one; 2: input error or no DOI in the input.
`--before YYYY-MM-DD` ignores later notices. Corrections and expressions of concern are printed, not counted.

## Limits

- Only references that carry a DOI are checked. A clean result does not mean the list is clean.
- A DOI broken across lines is not recognised.
- Citing a retracted work can be intended (for example when discussing the retraction). Read before you act.
- Free tools such as Zotero's retraction notices cover the same need inside a reference manager.

## Measurement (2 December 2026)

`sample/` has the two scripts. 300 journals drawn at random (seed 20261202) from the 14,796 DOAJ journals with
APC=No; up to 60 Crossref `journal-article` records from 2025 per journal.

- 223 journals had 2025 articles at Crossref (median 23 per journal); 111 deposited at least one reference DOI.
- 2,758 sampled articles had at least one reference DOI. 22 of them (0.80 %, 95 % Wilson 0.53-1.20 %) cite a work
  retracted at least 180 days before the article's publication date.
- 13 of the 111 journals (11.7 %, 95 % Wilson 7.0-19.0 %) had at least one such article.

Not covered: references without DOI, journals that deposit no references, intentional citations (not read by hand).
Articles are clustered by journal, so the article interval is too narrow. 23 journals were cut at 60 records.
The data sources change daily; a rerun will differ.

Data: DOAJ journal CSV (https://doaj.org/csv), Crossref REST API, Retraction Watch data distributed by Crossref.
