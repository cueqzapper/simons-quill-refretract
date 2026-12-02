#!/usr/bin/env python3
"""Flag DOIs in a reference list that have a record in the Retraction Watch CSV.

usage: refretract.py retraction_watch.csv REFERENCES.txt [--before YYYY-MM-DD]
Exit code: 0 nothing retracted, 1 at least one retraction, 2 usage or input error.
"""
import argparse, csv, datetime, re, sys

DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"'<>\[\]{}]+", re.I)
DOI_FULL = re.compile(r"10\.\d{4,9}/\S+", re.I)


def clean(doi):
    """Lower-case a DOI and strip punctuation that belongs to the sentence, not the DOI."""
    doi = doi.lower()
    while doi and (doi[-1] in ".,;:" or (doi[-1] == ")" and doi.count(")") > doi.count("("))):
        doi = doi[:-1]
    return doi


def extract_dois(text):
    """All DOIs in the text, once each, in order of appearance."""
    return list(dict.fromkeys(clean(m) for m in DOI_RE.findall(text)))


def parse_date(value):
    try:
        return datetime.datetime.strptime(value.split()[0], "%m/%d/%Y").date()
    except (ValueError, IndexError):
        return None


def load(path, wanted):
    """{doi: [(date, nature, record id)]} for the wanted DOIs only."""
    csv.field_size_limit(10**7)
    found = {}
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        need = {"OriginalPaperDOI", "RetractionNature", "RetractionDate", "Record ID"}
        if not need <= set(reader.fieldnames or []):
            raise ValueError("not a Retraction Watch CSV (columns missing)")
        for row in reader:
            doi = (row["OriginalPaperDOI"] or "").strip().lower()
            if doi in wanted and DOI_FULL.fullmatch(doi):
                found.setdefault(doi, []).append(
                    (parse_date(row["RetractionDate"] or ""), row["RetractionNature"], row["Record ID"]))
    return found


def status(records, before=None):
    """Return (label, date). Records dated after `before` are ignored; undated ones are kept."""
    seen = [r for r in records if before is None or r[0] is None or r[0] <= before]
    if not seen:
        return None, None
    ordered = sorted(seen, key=lambda r: r[0] or datetime.date.min)
    state = [r for r in ordered if r[1] in ("Retraction", "Reinstatement")]
    if state:
        last = state[-1]
        return ("RETRACTED" if last[1] == "Retraction" else "REINSTATED"), last[0]
    return ordered[-1][1].upper(), ordered[-1][0]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv")
    ap.add_argument("references", help="text file with the reference list, or - for stdin")
    ap.add_argument("--before", type=datetime.date.fromisoformat, help="ignore notices dated after this day")
    args = ap.parse_args(argv)
    try:
        if args.references == "-":
            text = sys.stdin.read()
        else:
            with open(args.references, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        dois = extract_dois(text)
        if not dois:
            print("no DOI found in the input: nothing was checked", file=sys.stderr)
            return 2
        records = load(args.csv, set(dois))
    except (OSError, ValueError, csv.Error) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    retracted = 0
    for doi in dois:
        label, date = status(records.get(doi, []), args.before)
        if label:
            print(f"{label}\t{date or 'undated'}\t{doi}")
            retracted += label == "RETRACTED"
    print(f"checked {len(dois)} DOIs, retracted: {retracted}. References without a DOI were not checked.")
    return 1 if retracted else 0


if __name__ == "__main__":
    sys.exit(main())
