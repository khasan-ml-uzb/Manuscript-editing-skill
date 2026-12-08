#!/usr/bin/env python3
"""Check the reference list and in-text citations of a manuscript against ACS style.

Offline checks (default)
  - in-text citation numbers (Word superscripts, ^1,2^, <sup>1</sup> or [1]) appear in
    order of first citation, every reference is cited, no citation points past the list
  - reference list numbering is 1..N
  - each entry: year, volume and pages/article number, semicolon-separated authors,
    no "and"/"&" between authors, CASSI-style journal abbreviation for common journals
  - duplicate DOIs and near-duplicate titles

Online checks (opt-in, Crossref only)
  --crossref   look up each DOI on api.crossref.org and compare year, first author,
               title, volume and first page. Sends only the DOI.
  --find-doi   for entries without a DOI, search Crossref with that reference's text
               (published bibliographic details only) and suggest a DOI.
Never sends manuscript text.

Usage
  python check_references.py manuscript.docx [--refs refs.txt] [--crossref] [--find-doi] [--json]
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manuscript_io import citation_numbers, load, norm_dashes  # noqa: E402

# Full journal names that should be abbreviated (CASSI). Extend as needed; always confirm in CASSI.
CASSI = {
    "journal of the american chemical society": "J. Am. Chem. Soc.",
    "acs catalysis": "ACS Catal.",
    "angewandte chemie international edition": "Angew. Chem., Int. Ed.",
    "angewandte chemie": "Angew. Chem., Int. Ed.",
    "nature communications": "Nat. Commun.",
    "nature catalysis": "Nat. Catal.",
    "nature chemistry": "Nat. Chem.",
    "nature materials": "Nat. Mater.",
    "nature energy": "Nat. Energy",
    "journal of catalysis": "J. Catal.",
    "applied catalysis b: environmental": "Appl. Catal., B",
    "applied catalysis b: environment and energy": "Appl. Catal., B",
    "applied catalysis a: general": "Appl. Catal., A",
    "chemical science": "Chem. Sci.",
    "chemical reviews": "Chem. Rev.",
    "chemical society reviews": "Chem. Soc. Rev.",
    "accounts of chemical research": "Acc. Chem. Res.",
    "journal of physical chemistry c": "J. Phys. Chem. C",
    "the journal of physical chemistry c": "J. Phys. Chem. C",
    "journal of physical chemistry letters": "J. Phys. Chem. Lett.",
    "journal of chemical physics": "J. Chem. Phys.",
    "the journal of chemical physics": "J. Chem. Phys.",
    "physical review letters": "Phys. Rev. Lett.",
    "physical review b": "Phys. Rev. B",
    "journal of machine learning research": "J. Mach. Learn. Res.",
    "journal of chemical information and modeling": "J. Chem. Inf. Model.",
    "chemistry of materials": "Chem. Mater.",
    "acs sustainable chemistry & engineering": "ACS Sustainable Chem. Eng.",
    "energy & environmental science": "Energy Environ. Sci.",
    "green chemistry": "Green Chem.",
    "catalysis today": "Catal. Today",
    "chemcatchem": "ChemCatChem",
    "fuel": "Fuel",
    "science advances": "Sci. Adv.",
    "proceedings of the national academy of sciences": "Proc. Natl. Acad. Sci. U.S.A.",
    "rsc advances": "RSC Adv.",
    "journal of co2 utilization": "J. CO2 Util.",
    "journal of energy chemistry": "J. Energy Chem.",
    "npj computational materials": "npj Comput. Mater.",
}

DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>]+[^\s\"<>.,;])", re.I)


def collect_citations(doc) -> list[int]:
    seq = []
    for part in ("abstract", "main", "conclusions", "back"):
        for p in doc.parts.get(part, []):
            seq += citation_numbers(p)
    return seq


def split_entry(text: str) -> tuple[int | None, str]:
    m = re.match(r"^\s*(?:\((\d+)\)|\[(\d+)\]|(\d+)\.)\s*(.*)$", text)
    if m:
        n = m.group(1) or m.group(2) or m.group(3)
        return int(n), m.group(4).strip()
    return None, text.strip()


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def guess_title(body: str) -> str:
    """ACS: 'Authors. Title. Journal Year, ...' -> second sentence-like segment."""
    b = re.sub(DOI_RE, "", body)
    # authors end at the first '. ' that follows an initial-pattern block
    m = re.match(r"^((?:[^.;]+?,\s*(?:[A-Z][a-z]?\.\s*-?\s*)+;?\s*)+)(.*)$", b)
    rest = m.group(2) if m else b
    seg = re.split(r"\.\s+(?=[A-Z])", rest, maxsplit=1)
    return seg[0].strip() if seg else ""


def check_entry(n: int, body: str) -> list[tuple[str, str]]:
    iss = []
    b = norm_dashes(body)
    if not re.search(r"\b(1[89]\d\d|20[0-3]\d)\b", b):
        iss.append(("MAJOR", f"Ref {n}: no year found."))
    if re.search(r"\bet al\b", b):
        iss.append(("MINOR", f"Ref {n}: 'et al.' in the list; ACS lists all authors."))
    authors = b.split(". ", 1)[0] if ". " in b else b
    if re.search(r",\s+(and|&)\s+|\s&\s", authors):
        iss.append(("MINOR", f"Ref {n}: use semicolons between authors, not 'and'/'&'."))
    is_book = bool(re.search(r"\b(Ed\.|Eds\.|Press|Publisher|Wiley|Springer|Elsevier|pp\b|Chapter)", b))
    is_web = bool(re.search(r"https?://(?!doi\.org)", b)) and not DOI_RE.search(b)
    is_preprint = bool(re.search(r"ChemRxiv|arXiv|bioRxiv", b, re.I))
    is_asap = "ASAP" in b or "early access" in b.lower()
    if not (is_book or is_web or is_preprint or is_asap):
        if not re.search(r"(1[89]\d\d|20[0-3]\d)\s*,\s*\d+", b):
            iss.append(("MAJOR", f"Ref {n}: volume missing (ACS: Journal Year, Volume, Pages)."))
        elif not re.search(r"(1[89]\d\d|20[0-3]\d)\s*,\s*\d+\s*(\(\s*[\w\-]+\s*\))?\s*,\s*(No\.\s*)?[A-Za-z]*\d+",
                           b):
            iss.append(("MAJOR", f"Ref {n}: pages or article number missing."))
    if is_asap and not DOI_RE.search(b):
        iss.append(("MAJOR", f"Ref {n}: ASAP/online-only item needs a DOI."))
    low = b.lower()
    for full, abbr in CASSI.items():
        if re.search(r"(?<![a-z])" + re.escape(full) + r"(?![a-z])", low):
            iss.append(("MINOR", f"Ref {n}: use the CASSI abbreviation '{abbr}' instead of the full journal name."))
            break
    if not DOI_RE.search(b) and not is_book:
        iss.append(("INFO", f"Ref {n}: no DOI (optional in ACS style but helps checking)."))
    if len(guess_title(b)) < 8 and not is_web:
        iss.append(("MINOR", f"Ref {n}: article title may be missing (JACS requires titles)."))
    return iss


def crossref_get(url: str) -> dict | None:
    req = urllib.request.Request(url, headers={"User-Agent": "scientific-writing-skill/1.1 (reference checker)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {"_error": "404 not found"}
        raise OfflineError(f"HTTP {e.code}") from e
    except Exception as e:  # noqa: BLE001  network, proxy, timeout
        raise OfflineError(str(e)) from e


class OfflineError(Exception):
    pass


def crossref_compare(n: int, body: str, doi: str) -> list[tuple[str, str]]:
    data = crossref_get("https://api.crossref.org/works/" + urllib.parse.quote(doi))
    time.sleep(0.2)
    if not data or "_error" in data:
        return [("MAJOR", f"Ref {n}: DOI {doi} not found on Crossref ({(data or {}).get('_error', 'no data')}).")]
    msg = data.get("message", {})
    iss = []
    b = norm_dashes(body)
    year = None
    for k in ("published-print", "published-online", "issued"):
        dp = msg.get(k, {}).get("date-parts", [[None]])
        if dp and dp[0] and dp[0][0]:
            year = dp[0][0]
            break
    years_in_ref = re.findall(r"\b(1[89]\d\d|20[0-3]\d)\b", b)
    if year and str(year) not in years_in_ref:
        iss.append(("MAJOR", f"Ref {n}: Crossref year {year} not in the reference ({', '.join(years_in_ref) or 'none'})."))
    au = msg.get("author", [])
    if au and au[0].get("family"):
        fam = au[0]["family"]
        if fam.lower() not in b.lower():
            iss.append(("MAJOR", f"Ref {n}: Crossref first author '{fam}' not found in the reference."))
    title = (msg.get("title") or [""])[0]
    if title:
        ratio = difflib.SequenceMatcher(None, norm_title(title), norm_title(guess_title(b))).ratio()
        if ratio < 0.75 and norm_title(title) not in norm_title(b):
            iss.append(("MAJOR", f"Ref {n}: title differs from Crossref: '{title}'."))
    vol = msg.get("volume")
    if vol and not re.search(r",\s*" + re.escape(str(vol)) + r"\b", b):
        iss.append(("MINOR", f"Ref {n}: Crossref volume {vol} not found in the reference."))
    page = (msg.get("page") or msg.get("article-number") or "").split("-")[0]
    if page and page not in b:
        iss.append(("MINOR", f"Ref {n}: Crossref first page/article number {page} not found in the reference."))
    if not iss:
        iss.append(("OK", f"Ref {n}: matches Crossref record for {doi}."))
    return iss


def crossref_find(n: int, body: str) -> list[tuple[str, str]]:
    q = urllib.parse.quote(re.sub(r"\s+", " ", body)[:400])
    data = crossref_get(f"https://api.crossref.org/works?query.bibliographic={q}&rows=1")
    time.sleep(0.2)
    items = (data or {}).get("message", {}).get("items", []) if data and "_error" not in data else []
    if not items:
        return [("INFO", f"Ref {n}: no Crossref match found.")]
    it = items[0]
    title = (it.get("title") or [""])[0]
    ratio = difflib.SequenceMatcher(None, norm_title(title), norm_title(guess_title(body))).ratio()
    if ratio >= 0.85:
        return [("INFO", f"Ref {n}: likely DOI {it.get('DOI')} ('{title}'). Confirm before adding.")]
    return [("INFO", f"Ref {n}: no confident Crossref match (best: '{title}', similarity {ratio:.2f}).")]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="manuscript (.docx/.md/.txt)")
    ap.add_argument("--refs", help="separate reference list file (one numbered entry per paragraph/line)")
    ap.add_argument("--crossref", action="store_true", help="verify DOIs on Crossref (sends DOIs only)")
    ap.add_argument("--find-doi", action="store_true",
                    help="search Crossref for entries without DOI (sends that reference's text)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    doc = load(a.file)
    ref_paras = load(a.refs).paras if a.refs else doc.parts.get("references", [])
    entries = []
    for p in ref_paras:
        if not p.text.strip():
            continue
        n, body = split_entry(p.text)
        entries.append((n, body))
    issues: list[tuple[str, str]] = []
    if not entries:
        issues.append(("CRITICAL", "No reference list found (heading 'REFERENCES', or pass --refs)."))

    # numbering
    nums = [n for n, _ in entries]
    if entries and all(n is None for n in nums):
        nums = list(range(1, len(entries) + 1))
        entries = [(i, b) for i, (_, b) in zip(nums, entries)]
        issues.append(("INFO", "Reference entries are unnumbered; assumed list order 1..N."))
    elif any(n is None for n in nums):
        issues.append(("MINOR", "Some reference entries have no number: "
                       + "; ".join(b[:50] for n, b in entries if n is None)))
    numbered = [n for n in nums if n is not None]
    if numbered and numbered != list(range(1, len(numbered) + 1)):
        issues.append(("MAJOR", f"Reference list is not numbered 1..{len(numbered)} in sequence."))
    N = max(numbered) if numbered else 0

    # citation order
    seq = collect_citations(doc)
    if not seq:
        issues.append(("MAJOR", "No in-text citations detected (Word superscripts, ^1^, <sup>1</sup> or [1])."))
    else:
        seen, mx, bad = set(), 0, []
        for c in seq:
            if c in seen:
                continue
            seen.add(c)
            if c != mx + 1:
                bad.append(c)
            mx = max(mx, c)
        if bad:
            issues.append(("MAJOR", "Citations not in order of first appearance; first out-of-order numbers: "
                                    + ", ".join(map(str, bad[:15]))))
        beyond = sorted(c for c in seen if c > N)
        if beyond:
            issues.append(("CRITICAL", "Cited numbers with no reference entry: " + ", ".join(map(str, beyond))))
        uncited = sorted(set(range(1, N + 1)) - seen)
        if uncited:
            issues.append(("MAJOR", "References never cited in the text: " + ", ".join(map(str, uncited))))

    # entries
    dois: dict[str, int] = {}
    titles: list[tuple[int, str]] = []
    for n, body in entries:
        issues += check_entry(n, body)
        m = DOI_RE.search(body)
        if m:
            d = m.group(1).lower()
            if d in dois:
                issues.append(("MAJOR", f"Ref {n} duplicates ref {dois[d]} (same DOI)."))
            dois.setdefault(d, n)
        t = norm_title(guess_title(body))
        for n2, t2 in titles:
            if len(t) > 20 and difflib.SequenceMatcher(None, t, t2).ratio() > 0.92:
                issues.append(("MAJOR", f"Ref {n} may duplicate ref {n2} (same title)."))
        titles.append((n, t))

    if a.crossref or a.find_doi:
        print("Contacting api.crossref.org (DOIs/reference details only)...", file=sys.stderr)
        try:
            for n, body in entries:
                m = DOI_RE.search(body)
                if m and a.crossref:
                    issues += crossref_compare(n, body, m.group(1))
                elif not m and a.find_doi:
                    issues += crossref_find(n, body)
        except OfflineError as e:
            issues.append(("INFO", f"Could not reach api.crossref.org ({e}); online checks skipped."))

    order = {"CRITICAL": 0, "MAJOR": 1, "MINOR": 2, "INFO": 3, "OK": 4}
    issues = sorted(dict.fromkeys(issues), key=lambda x: order[x[0]])
    if a.json:
        print(json.dumps({"references": len(entries), "citations_found": len(seq),
                          "issues": [{"severity": s, "message": m} for s, m in issues]},
                         ensure_ascii=False, indent=2))
        return
    print(f"Reference check: {doc.path.name}  ({len(entries)} entries, {len(set(seq))} distinct numbers cited)")
    print("-" * 60)
    for s, m in issues:
        print(f"[{s}] {m}")
    print("-" * 60)
    print("Summary: " + ", ".join(f"{sum(1 for x, _ in issues if x == k)} {k}" for k in order))
    print("Reminder: confirm every reference against the publisher page; this script cannot prove a citation "
          "supports the claim it is attached to.")


if __name__ == "__main__":
    main()
