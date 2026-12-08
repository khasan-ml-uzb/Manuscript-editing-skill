#!/usr/bin/env python3
"""Check that numbers in the abstract and conclusions match the main text, tables and SI.

For every quantity in the abstract, conclusions (and TOC text), the script looks for the
same value with the same unit in the Results/Methods text, the tables, the captions and,
if given, the Supporting Information. It reports:
  - MISMATCH   a close but different value with the same unit and similar wording
               (e.g. abstract 61.2% C5+ selectivity, Table 1 61.7%), likely a typo
  - NOT FOUND  the value does not appear anywhere else (check that it is supported)
It also compares numbers in the main text with table values that share the same unit and
wording, to catch text-table disagreements.

Quantities are numbers followed by a unit (%, °C, MPa, mmol gcat−1 h−1, ...), counts
(555 catalysts, 24 iterations) and metric values (R2 = 0.85, RMSE = 6.1).

Usage
  python check_numbers.py manuscript.docx [--si si.docx] [--tolerance 0.1] [--json]

Offline, standard library only. It cannot know which numbers should match: read each
flag and decide.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manuscript_io import is_caption, load, norm_dashes  # noqa: E402

UNIT_TOKEN = (r"(?:[μµnmckMG]?(?:mol|g|L|Pa|bar|eV|J|W|Hz|m|s|h|min|A|V)"
              r"|°C|K|Å|wt|vol|ppm|atm|gcat|g_cat|g_\{cat\}|kgcat|cat|day|days|ms|ns|fs|ps)"
              r"(?:\s?-?\d)?")
UNIT_RE = re.compile(r"\s?(%|" + UNIT_TOKEN + r"(?:[\s·/]+" + UNIT_TOKEN + r"){0,4})(?![A-Za-z\-])")
NUM_RE = re.compile(r"(?<![\w.^/])(-?\d+(?:[.,]\d+)?)(\s*±\s*\d+(?:[.,]\d+)?)?")
STOP = set("""a an the of at in on for to with and or by from was were is are be been as that this these
those which we our its it than over under between into per after before during while than then
reached gave showed shows show achieved obtained gives give yielded value values about approximately
ca nearly around up down high higher highest low lower lowest best only also both each all""".split())
SKIP_BEFORE = re.compile(r"\b(Figures?|Figs?\.|Tables?|Schemes?|Charts?|Equations?|Eqs?\.|ref\.?|refs\.?"
                         r"|Section|iteration|run|entry|No\.|Proposal|version)\s*$", re.I)


@dataclass
class Q:
    value: float
    raw: str
    unit: str
    keys: frozenset
    where: str
    snippet: str


def norm_unit(u: str) -> str:
    u = norm_dashes(u).replace("g_{cat}", "gcat").replace("g_cat", "gcat")
    u = re.sub(r"\s+|·", " ", u).strip()
    return u.replace(" ", "")


def keywords(text: str) -> frozenset:
    toks = re.findall(r"[A-Za-z][A-Za-z0-9+]*", text.lower())
    return frozenset(t for t in toks if t not in STOP and len(t) > 1 and not t.isdigit())


def extract(text: str, where: str) -> list[Q]:
    t = norm_dashes(text)
    out = []
    for m in NUM_RE.finditer(t):
        raw = m.group(1)
        before = t[max(0, m.start() - 60): m.start()]
        if SKIP_BEFORE.search(before):
            continue
        after = t[m.end():]
        um = UNIT_RE.match(after)
        unit = ""
        if um:
            unit = norm_unit(um.group(1))
        else:
            cm = re.match(r"\s+([a-z][a-z\-]{2,})(?:\s+(points|sets?|catalysts))?", after)
            eq = re.search(r"(=|of|:)\s*$", before)
            if cm and "." not in raw and cm.group(1) not in STOP:
                unit = "count:" + cm.group(1) + (" " + cm.group(2) if cm.group(2) else "")
            elif eq and ("." in raw or "," in raw):
                unit = ""
            else:
                continue
        try:
            val = float(raw.replace(",", "."))
        except ValueError:
            continue
        if unit == "" and val > 1900 and val < 2100:
            continue
        ctx = before.split(". ")[-1][-50:]
        tail = after[um.end():] if um else after
        ctx_after = " ".join(re.split(r"[.;,(]", tail, maxsplit=1)[0].split()[:4])
        out.append(Q(val, raw, unit, keywords(ctx + " " + ctx_after + " "
                                              + (unit.split(":")[1] if unit.startswith("count:") else "")),
                     where, (before[-45:] + raw + after[:25]).replace("\n", " ").strip()))
    return out


def table_quantities(tables: list[list[list[str]]], label: str) -> list[Q]:
    out = []
    for ti, rows in enumerate(tables, 1):
        if not rows:
            continue
        header = rows[0]
        for row in rows[1:]:
            rlabel = row[0] if row else ""
            for ci, cell in enumerate(row):
                h = header[ci] if ci < len(header) else ""
                hu = re.search(r"[(\[]([^()\[\]]+)[)\]]\s*$", h)
                unit = norm_unit(hu.group(1)) if hu else ""
                hname = re.sub(r"[(\[][^()\[\]]+[)\]]\s*$", "", h)
                for m in NUM_RE.finditer(norm_dashes(cell)):
                    if ci == 0 and not hu:
                        continue
                    try:
                        val = float(m.group(1).replace(",", "."))
                    except ValueError:
                        continue
                    cu = UNIT_RE.match(norm_dashes(cell)[m.end():])
                    u = norm_unit(cu.group(1)) if cu else unit
                    out.append(Q(val, m.group(1), u, keywords(hname + " " + rlabel),
                                 f"{label} table {ti}", f"{rlabel} | {h}: {cell}"))
    return out


def close(a: float, b: float, tol: float) -> bool:
    if a == b:
        return False
    return abs(a - b) <= tol * max(abs(a), abs(b))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--si", help="Supporting Information file (.docx/.md/.txt)")
    ap.add_argument("--tolerance", type=float, default=0.10, help="relative difference for 'close' values")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    doc = load(a.file)
    P = doc.parts
    claims, evidence = [], []
    for part in ("abstract", "conclusions"):
        for p in P.get(part, []):
            if not p.in_table:
                claims += extract(p.text, part)
    for part in ("main", "back"):
        for p in P.get(part, []):
            if p.in_table:
                continue
            where = "caption" if is_caption(p.text) else part
            evidence += extract(p.text, where)
    tq = table_quantities(doc.tables, "main")
    evidence += tq
    if a.si:
        si = load(a.si)
        for p in si.paras:
            if not p.in_table:
                evidence += extract(p.text, "SI")
        evidence += table_quantities(si.tables, "SI")

    findings = []
    for c in claims:
        same = [e for e in evidence if e.value == c.value and (e.unit == c.unit or not e.unit or not c.unit)]
        if same:
            continue
        near = [e for e in evidence if e.unit == c.unit and close(e.value, c.value, a.tolerance)
                and (c.keys & e.keys)]
        if near:
            best = sorted(near, key=lambda e: (-len(c.keys & e.keys), abs(e.value - c.value)))[0]
            findings.append(("MISMATCH", f"{c.where} {c.raw} {c.unit} ('{c.snippet}') vs {best.where} "
                                         f"{best.raw} {best.unit} ('{best.snippet}')"))
        else:
            findings.append(("NOT FOUND", f"{c.where} {c.raw} {c.unit} ('{c.snippet}') does not appear in the main text, "
                                          f"tables{' or SI' if a.si else ''}."))
    # main text vs tables
    text_q = [e for e in evidence if e.where in ("main", "caption")]
    for q in text_q:
        if any(t.value == q.value and t.unit == q.unit for t in tq):
            continue
        near = [t for t in tq if t.unit == q.unit and q.unit and close(t.value, q.value, a.tolerance / 2)
                and len(q.keys & t.keys) >= 2]
        if near:
            best = sorted(near, key=lambda e: (-len(q.keys & e.keys), abs(e.value - q.value)))[0]
            findings.append(("MISMATCH", f"text {q.raw} {q.unit} ('{q.snippet}') vs {best.where} "
                                         f"{best.raw} {best.unit} ('{best.snippet}')"))

    findings = list(dict.fromkeys(findings))
    if a.json:
        print(json.dumps({"claims_checked": len(claims), "evidence_values": len(evidence),
                          "findings": [{"type": t, "message": m} for t, m in findings]},
                         ensure_ascii=False, indent=2))
        return
    print(f"Number consistency: {doc.path.name}  ({len(claims)} values in abstract/conclusions, "
          f"{len(evidence)} values in text, captions, tables{', SI' if a.si else ''})")
    print("-" * 60)
    if not findings:
        print("No mismatches found.")
    for t, m in sorted(findings, key=lambda x: x[0] != "MISMATCH"):
        print(f"[{t}] {m}")
    print("-" * 60)
    print("Read each flag in context: values can differ for good reasons (different catalyst, "
          "condition or data subset). Say so in the text if they do.")


if __name__ == "__main__":
    main()
