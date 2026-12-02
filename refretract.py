#!/usr/bin/env python3
"""Flag DOIs in a reference list that have a record in the Retraction Watch CSV.

usage: refretract.py retraction_watch.csv REFERENCES.txt [--before YYYY-MM-DD]
Exit code: 0 nothing retracted, 1 at least one retraction, 2 usage or input error.
"""
import argparse, csv, datetime, html, re, sys, urllib.parse

# A DOI may contain ( ) [ ] < > ; (old SICI DOIs do), so a token runs to the next space or quote.
# Where it really ends is decided against the data in match().
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"']+", re.I)
DOI_FULL = re.compile(r"10\.\d{4,9}/\S+", re.I)
TAIL = re.compile(r"[.,;:)\]}>]*(<.*)?")  # sentence punctuation, closing brackets, following markup


def clean(doi):
    """Strip punctuation that belongs to the sentence, not the DOI (used when the DOI is not in the data)."""
    doi = re.split(r"</|<(?=[a-z]+[ >])", doi.lower())[0]
    pairs = {")": "(", "]": "[", ">": "<", "}": "{"}
    while doi and (doi[-1] in ".,;:" or (doi[-1] in pairs and doi.count(doi[-1]) > doi.count(pairs[doi[-1]]))):
        doi = doi[:-1]
    return doi


def extract_tokens(text):
    """All raw DOI tokens in the text (lower case, HTML entities and %xx decoded)."""
    return [m.lower() for m in DOI_RE.findall(urllib.parse.unquote(html.unescape(text)))]


def match(token, known):
    """The longest known DOI that the token starts with, if only punctuation or markup follows it."""
    for end in range(len(token), 7, -1):
        if token[:end] in known and TAIL.fullmatch(token[end:]):
            return token[:end]
    return clean(token)


def parse_date(value):
    try:
        return datetime.datetime.strptime(value.split()[0], "%m/%d/%Y").date()
    except (ValueError, IndexError):
        return None


def load(path, tokens):
    """{doi: [(date, nature, record id)]} for DOIs that one of the tokens starts with."""
    csv.field_size_limit(10**7)
    found = {}
    wanted = {t[:end] for t in tokens for end in range(8, len(t) + 1) if TAIL.fullmatch(t[end:])}
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        need = {"OriginalPaperDOI", "RetractionNature", "RetractionDate", "Record ID"}
        if not need <= set(reader.fieldnames or []):
            raise ValueError("not a Retraction Watch CSV (columns missing)")
        for row in reader:
            doi = urllib.parse.unquote((row["OriginalPaperDOI"] or "").strip()).lower()  # some rows hold %3C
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
        tokens = extract_tokens(text)
        if not tokens:
            print("no DOI found in the input: nothing was checked", file=sys.stderr)
            return 2
        records = load(args.csv, tokens)
        dois = list(dict.fromkeys(match(t, records) for t in tokens))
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
