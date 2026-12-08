#!/usr/bin/env python3
"""Audit a JACS manuscript draft (.docx, .md or .txt) before submission.

Checks
  - title rules (no "Novel"/"First", no series numbers, uncommon abbreviations)
  - abstract length (about 250 words) and citations in the abstract
  - length: Communication limit (2200 words incl. captions) or a rough Article page estimate
  - leftover flags: [MISSING], [CHECK], [CITE-CHECK], TODO, TBD, XXX, ??, broken Word cross-references
  - figures, tables, schemes and charts: captions never cited, citations with no caption,
    numbering gaps, first-mention order
  - abbreviations: used before definition, never defined, defined twice
  - back matter: Associated Content, competing interests, funding, AI-use disclosure,
    separate abbreviation list (not allowed in JACS)
  - unit style: missing space before units, "hr", "wt%"

Usage
  python audit_manuscript.py manuscript.docx [--type article|communication] [--json]

Runs offline with the Python standard library. The page estimate is rough; the
journal's own typesetting decides.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manuscript_io import Para, citation_numbers, is_caption, load, norm_dashes, words  # noqa: E402

ELEMENTS = set("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge
As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy
Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu""".split())

# Abbreviations that JACS readers in all fields know. Extend with --allow.
COMMON = {"NMR", "IR", "UV", "DNA", "RNA", "pH", "SI", "ACS", "JACS", "USA", "UK", "EU", "II", "III",
          "IV", "VI", "VII", "VIII", "IX", "XI", "XII", "OK", "PDF", "XLSX", "CSV", "DOI", "ORCID",
          "CAS", "ID", "PhD", "CEO", "TOC", "AI",
          # units
          # section words often typed in capitals
          "ABSTRACT", "TEXT", "TITLE", "FIGURE", "FIGURES", "TABLE", "TABLES", "SCHEMES", "SCHEME", "CHARTS",
          "CHART", "NOTE", "NOTES", "RESULTS", "METHODS", "INTRODUCTION", "CONCLUSIONS", "REFERENCES",
          "AUTHOR", "AUTHORS", "KEYWORDS", "DISCUSSION", "EXPERIMENTAL", "SECTION", "AND",
          "MPa", "kPa", "GPa", "MHz", "GHz", "keV", "MeV", "kJ", "mM", "kDa", "TW", "GW", "MW", "kW"}

FLAG_PATTERNS = [
    (r"\[(MISSING|CHECK|CITE-CHECK|TODO|TBD)[^\]]*\]", "placeholder flag"),
    (r"\b(TODO|TBD|XXX+)\b", "to-do marker"),
    (r"\?\?+", "question marks"),
    (r"Error! Reference source not found|Error! Bookmark not defined", "broken Word cross-reference"),
    (r"\[citation needed\]|\[ref\]|\[refs?\?\]", "missing citation"),
]


def is_formula(tok: str) -> bool:
    """True if tok is a chemical formula such as CO2, ZrO2, CeO2, H2O, Fe3O4, C5."""
    t = re.sub(r"[0-9]+", "", tok)
    if not t:
        return False
    parts = re.findall(r"[A-Z][a-z]?", t)
    return "".join(parts) == t and all(p in ELEMENTS for p in parts)


def mention_numbers(spec: str) -> list[str]:
    """'1b,c and 3-5' -> ['1','3','4','5'];  'S4' -> ['S4']."""
    spec = norm_dashes(spec)
    out = []
    for a, b in re.findall(r"(S?\d+)[a-z]*(?:\s*-\s*(S?\d+)[a-z]*)?", spec):
        if b and a.lstrip("S").isdigit() and b.lstrip("S").isdigit():
            pre = "S" if a.startswith("S") else ""
            out += [f"{pre}{i}" for i in range(int(a.lstrip("S")), int(b.lstrip("S")) + 1)]
        else:
            out.append(a)
    return out


MENTION = re.compile(
    r"\b(Figures?|Figs?\.|Tables?|Schemes?|Charts?)\s+"
    r"((?:S?\d+[a-z]?(?:\s*,\s*[a-z](?![a-z]))*)(?:\s*(?:,|and|&|[-−–])\s*S?\d+[a-z]?(?:\s*,\s*[a-z](?![a-z]))*)*)")


def kind_of(word: str) -> str:
    w = word.lower()
    return "Figure" if w.startswith("fig") else "Table" if w.startswith("tab") else \
        "Scheme" if w.startswith("sch") else "Chart"


def check_floats(paras: list[Para]) -> list[tuple[str, str]]:
    issues = []
    captions: dict[str, dict[str, int]] = {}
    first_mention: dict[str, dict[str, int]] = {}
    si_mentions: set[str] = set()
    for i, p in enumerate(paras):
        m = is_caption(p.text)
        if m and not p.in_table:
            if m.group(2) in captions.get(m.group(1), {}):
                issues.append(("MAJOR", f"{m.group(1)} {m.group(2)} has more than one caption."))
            if m.group(0).rstrip().endswith(":"):
                issues.append(("MINOR", f"Caption '{m.group(1)} {m.group(2)}:' should use a period "
                                        f"('{m.group(1)} {m.group(2)}.') in ACS style."))
            captions.setdefault(m.group(1), {}).setdefault(m.group(2), i)
            body = p.text[m.end():]
        else:
            body = p.text
        for word, spec in MENTION.findall(body):
            k = kind_of(word)
            for n in mention_numbers(spec):
                if n.startswith("S"):
                    si_mentions.add(f"{k} {n}")
                else:
                    first_mention.setdefault(k, {}).setdefault(n, i)
    for k in ("Figure", "Table", "Scheme", "Chart"):
        caps = captions.get(k, {})
        ments = first_mention.get(k, {})
        main_caps = {n: i for n, i in caps.items() if not n.startswith("S")}
        for n in sorted(set(main_caps) - set(ments), key=int):
            issues.append(("MAJOR", f"{k} {n} has a caption but is never cited in the text."))
        for n in sorted(set(ments) - set(main_caps), key=int):
            if main_caps or caps:
                issues.append(("MAJOR", f"{k} {n} is cited but no caption '{k} {n}.' was found."))
            else:
                issues.append(("INFO", f"{k} {n} is cited; no {k.lower()} captions found in this file "
                                       f"(fine if graphics are in a separate file)."))
        nums = sorted(int(n) for n in main_caps)
        if nums and nums != list(range(1, nums[-1] + 1)):
            issues.append(("MAJOR", f"{k} numbering has gaps or does not start at 1: {nums}."))
        order = sorted(ments.items(), key=lambda kv: kv[1])
        seen_max = 0
        for n, _ in order:
            if int(n) < seen_max:
                continue
            if int(n) > seen_max + 1:
                issues.append(("MINOR", f"{k} {n} is first cited before {k} {seen_max + 1}; "
                                        f"number {k.lower()}s in order of first mention."))
            seen_max = max(seen_max, int(n))
        for n, ci in main_caps.items():
            if n in ments and ci < ments[n] and abs(ci - ments[n]) > 3:
                issues.append(("MINOR", f"{k} {n} caption appears well before its first citation; "
                                        f"JACS wants graphics near the first mention."))
    if si_mentions:
        issues.append(("INFO", f"{len(si_mentions)} Supporting Information items cited "
                               f"(check they exist in the SI): " + ", ".join(sorted(si_mentions)[:15])
                       + (" ..." if len(si_mentions) > 15 else "")))
    return issues


ABBR_DEF = re.compile(r"\(([A-Za-z][A-Za-z0-9\-+]*)\)")
ABBR_USE = re.compile(r"(?<![\w\-])([A-Z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*s?)(?![\w])")


def check_abbreviations(paras: list[Para], label: str, allow: set[str]) -> list[tuple[str, str]]:
    issues, defined, first_def, used_before = [], {}, {}, {}
    for i, p in enumerate(paras):
        if p.in_table or is_caption(p.text):
            continue
        text = re.sub(r"\[[A-Z\-]+(:[^\]]*)?\]", " ", p.text)  # ignore [MISSING: ...] style flags
        defs_here = {(d[:-1] if d.endswith("s") and d[:-1].isupper() else d): m.start()
                     for m in ABBR_DEF.finditer(text) for d in [m.group(1)]
                     if sum(c.isupper() for c in d) >= 2 and d not in allow}
        for d, pos in defs_here.items():
            defined[d] = defined.get(d, 0) + 1
            first_def.setdefault(d, (i, pos))
        for m in ABBR_USE.finditer(text):
            tok = m.group(1)
            base = tok[:-1] if tok.endswith("s") and tok[:-1].isupper() else tok
            if base in allow or is_formula(base) or len(base) < 2 or re.fullmatch(r"[A-Z]\d+", base):
                continue
            if sum(c.isupper() for c in base) < 2:
                continue
            fd = first_def.get(base)
            if fd is None or (i, m.start()) < fd:
                if base not in defs_here or m.start() < defs_here.get(base, 10**9) - 1:
                    used_before.setdefault(base, i)
    never = sorted(b for b in used_before if b not in defined)
    early = sorted(b for b in used_before if b in defined)
    if never:
        issues.append(("MINOR", f"{label}: possible abbreviations never defined: " + ", ".join(never[:40])
                       + ". Define at first use, or ignore if they are formulas or names."))
    if early:
        issues.append(("MINOR", f"{label}: used before their definition: " + ", ".join(early[:40])))
    twice = sorted(d for d, n in defined.items() if n > 1)
    if twice:
        issues.append(("MINOR", f"{label}: defined more than once: " + ", ".join(twice)))
    return issues


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--type", choices=["article", "communication"], default="article")
    ap.add_argument("--abstract-limit", type=int, default=250)
    ap.add_argument("--allow", default="", help="comma-separated abbreviations to treat as common")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    doc = load(a.file)
    P = doc.parts
    allow = COMMON | {x.strip() for x in a.allow.split(",") if x.strip()}
    issues: list[tuple[str, str]] = []
    stats: dict[str, object] = {}

    # ---- title
    t = doc.title
    stats["title"] = t
    if not t:
        issues.append(("MAJOR", "No title found (expected as the first paragraph)."))
    else:
        if re.search(r"\b(novel|first)\b", t, re.I):
            issues.append(("CRITICAL", "Title contains 'Novel' or 'First', which JACS does not allow."))
        if re.search(r"\bpart\s+([0-9]+|[IVX]+)\b|\b[IVX]+\.\s", t, re.I):
            issues.append(("MAJOR", "Title seems to contain a part or series number (not allowed)."))
        abbr = [w for w in ABBR_USE.findall(t) if w not in allow and not is_formula(w)
                and sum(c.isupper() for c in w) >= 2]
        if abbr:
            issues.append(("MAJOR", "Title abbreviations (allowed only if known to all chemists): "
                                    + ", ".join(sorted(set(abbr)))))
        stats["title_words"] = words(t)

    # ---- abstract
    abs_paras = P.get("abstract", [])
    abs_text = " ".join(p.text for p in abs_paras)
    stats["abstract_words"] = words(abs_text)
    stats["abstract_paragraphs"] = len(abs_paras)
    if not abs_paras:
        issues.append(("CRITICAL", "No abstract found. Label it 'ABSTRACT' or use the BD_Abstract style."))
    else:
        if stats["abstract_words"] > a.abstract_limit:
            issues.append(("MAJOR", f"Abstract has {stats['abstract_words']} words; limit is about "
                                    f"{a.abstract_limit}."))
        if len(abs_paras) > 1:
            issues.append(("MINOR", f"Abstract has {len(abs_paras)} paragraphs; JACS expects one."))
        if any(citation_numbers(p) for p in abs_paras):
            issues.append(("MINOR", "Abstract seems to contain citations; avoid them."))
        issues += check_abbreviations(abs_paras, "Abstract", allow)

    # ---- length
    body = P.get("main", []) + P.get("conclusions", [])
    caps = [p for p in body + P.get("back", []) if is_caption(p.text) and not p.in_table]
    text_paras = [p for p in body if not p.in_table and not is_caption(p.text)]
    main_words = sum(words(p.text) for p in text_paras)
    cap_words = sum(words(p.text) for p in caps)
    n_fig = len({is_caption(p.text).group(2) for p in caps if is_caption(p.text).group(1) == "Figure"})
    n_tab = len({is_caption(p.text).group(2) for p in caps if is_caption(p.text).group(1) == "Table"})
    n_sch = len({is_caption(p.text).group(2) for p in caps if is_caption(p.text).group(1) in ("Scheme", "Chart")})
    n_refs = len([p for p in P.get("references", []) if p.text.strip()])
    stats.update(main_text_words=main_words, caption_words=cap_words, figures=n_fig, tables=n_tab,
                 schemes_charts=n_sch, reference_paragraphs=n_refs)
    if a.type == "communication":
        total = stats["abstract_words"] + main_words + cap_words
        stats["communication_word_count"] = total
        if total > 2200:
            issues.append(("CRITICAL", f"Communication word count {total} > 2200 "
                                       f"(abstract + main text + captions; references excluded)."))
        if P.get("conclusions") or any(p.style == "md-heading" for p in P.get("main", [])):
            issues.append(("MINOR", "Communications should not use section headings."))
        if n_fig + n_tab + n_sch > 5:
            issues.append(("MINOR", f"{n_fig + n_tab + n_sch} graphics; Communications usually have about 5."))
    else:
        # Rough estimate: ~1050 words per two-column JACS page of text, ~0.33 page per figure,
        # ~0.25 per table/scheme, ~45 references per page, + 0.5 page for title block and abstract.
        pages = (main_words + cap_words + stats["abstract_words"]) / 1050 + 0.33 * n_fig \
            + 0.25 * (n_tab + n_sch) + n_refs / 45 + 0.5
        stats["estimated_journal_pages"] = round(pages, 1)
        if pages > 10.5:
            issues.append(("MAJOR", f"Estimated length about {pages:.1f} journal pages; JACS Articles "
                                    f"normally run 8-10. Consider moving detail to the SI."))
        if not P.get("main"):
            issues.append(("MAJOR", "No labeled main sections found (Introduction, Methods/Experimental, "
                                    "Results and Discussion)."))
        if not P.get("conclusions"):
            issues.append(("MINOR", "No Conclusions section found (recommended for Articles)."))

    # ---- flags
    for i, p in enumerate(doc.paras):
        for pat, label in FLAG_PATTERNS:
            for m in re.finditer(pat, p.text):
                ctx = p.text[max(0, m.start() - 40): m.end() + 40].replace("\n", " ")
                issues.append(("CRITICAL" if "MISSING" in m.group(0) or "Error!" in m.group(0) else "MAJOR",
                               f"Leftover {label} '{m.group(0)}' ... {ctx} ..."))

    # ---- floats
    issues += check_floats([p for p in doc.paras if p.text])

    # ---- abbreviations in main text
    issues += check_abbreviations(body, "Main text", allow)

    # ---- back matter
    back_text = " ".join(p.text for p in P.get("back", []))
    all_text = " ".join(p.text for p in doc.paras)
    if any(heading.lower() == "abbreviations" for heading in (p.text.strip().rstrip(":").lower() for p in doc.paras)):
        issues.append(("MAJOR", "Separate ABBREVIATIONS list found; JACS does not allow one. Delete it."))
    if not re.search(r"supporting information", all_text, re.I):
        issues.append(("MINOR", "No 'Supporting Information' description found in Associated Content."))
    else:
        si = re.search(r"supporting information(.{0,600})", back_text, re.I | re.S)
        if si and not re.search(r"\((PDF|XLSX?|CSV|DOCX?|ZIP|CIF|MP4|TXT)\)", si.group(1), re.I):
            issues.append(("MINOR", "SI description should give each file's contents and type, e.g. "
                                    "'... ML hyperparameters and CV results (PDF)'."))
    if not re.search(r"competing (financial )?interest|conflicts? of interest", all_text, re.I):
        issues.append(("MAJOR", "No competing-interest statement found (Author Information > Notes)."))
    if not re.search(r"grant|fund|support(ed)? by|JSPS|NSF|NRF|KAKENHI|ERC|DOE", back_text or all_text, re.I):
        issues.append(("MINOR", "No funding statement with grant numbers found."))
    if not re.search(r"\b(AI|artificial intelligence|language model|ChatGPT|Claude|Gemini|Copilot)\b"
                     r"[^.]{0,120}(used|assist|tool|edit|writ)", back_text, re.I):
        issues.append(("INFO", "No AI-use disclosure found in the back matter. ACS requires one in the "
                               "Acknowledgments if AI tools helped write text or make images."))
    if not re.search(r"data (and code )?availab|repository|zenodo|figshare|github|doi\.org", all_text, re.I):
        issues.append(("MINOR", "No data/code availability statement or repository link found."))

    # ---- unit style
    unit_hits = set()
    for p in body:
        for m in re.finditer(r"(?<![\w.])(\d+(?:\.\d+)?)(°C|MPa|kPa|bar|mL|mmol|μmol|mg|nm|eV|h|min)\b", p.text):
            unit_hits.add(m.group(0))
        for m in re.finditer(r"\b\d+(?:\.\d+)?\s*hrs?\b|\b(wt|vol|mol)%", p.text):
            unit_hits.add(m.group(0))
    if unit_hits:
        issues.append(("MINOR", "Unit style (use a space before units; 'h' not 'hr'; 'wt %'): "
                                + ", ".join(sorted(unit_hits)[:20])))

    # ---- output
    order = {"CRITICAL": 0, "MAJOR": 1, "MINOR": 2, "INFO": 3}
    issues = sorted(dict.fromkeys(issues), key=lambda x: order[x[0]])
    if a.json:
        print(json.dumps({"stats": stats, "issues": [{"severity": s, "message": m} for s, m in issues]},
                         ensure_ascii=False, indent=2))
        return
    print(f"Manuscript audit: {doc.path.name} (type: {a.type})")
    print("-" * 60)
    for k, v in stats.items():
        print(f"{k:28s} {v}")
    print("-" * 60)
    if not issues:
        print("No issues found.")
    for s, m in issues:
        print(f"[{s}] {m}")
    counts = {s: sum(1 for x, _ in issues if x == s) for s in order}
    print("-" * 60)
    print("Summary: " + ", ".join(f"{v} {k}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
