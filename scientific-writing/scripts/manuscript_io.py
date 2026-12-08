"""Shared reader for the scientific-writing check scripts.

Reads .docx (standard library only: zipfile + XML), .md and .txt manuscripts
into an ordered list of paragraphs and tables, and splits them into parts
(title, abstract, main text, back matter, references).

No network access. Nothing is written to disk.
"""

from __future__ import annotations

import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

DASHES = "−–—‐‑"  # minus, en, em, hyphen variants


def norm_dashes(s: str) -> str:
    for d in DASHES:
        s = s.replace(d, "-")
    return s


@dataclass
class Para:
    text: str                      # plain text
    style: str = ""                # Word style id, or "md-heading"
    sup: list[str] = field(default_factory=list)  # superscript runs (docx) or ^..^ markers (md)
    sup_ctx: list[str] = field(default_factory=list)  # ~12 characters of text just before each sup
    in_table: bool = False


@dataclass
class Doc:
    path: Path
    paras: list[Para]
    tables: list[list[list[str]]]  # tables -> rows -> cells
    parts: dict[str, list[Para]] = field(default_factory=dict)
    title: str = ""


# ---------------------------------------------------------------- reading

def _docx_para(p) -> Para:
    texts, sups = [], []
    style_el = p.find(f"{W}pPr/{W}pStyle")
    style = style_el.get(f"{W}val") if style_el is not None else ""
    cur_sup, ctxs, cur_ctx = [], [], ""
    for r in p.iter(f"{W}r"):
        rpr = r.find(f"{W}rPr")
        is_sup = False
        if rpr is not None:
            va = rpr.find(f"{W}vertAlign")
            is_sup = va is not None and va.get(f"{W}val") == "superscript"
        chunk = []
        for child in r:
            if child.tag == f"{W}t":
                chunk.append(child.text or "")
            elif child.tag in (f"{W}tab", f"{W}br", f"{W}cr"):
                chunk.append(" ")
        t = "".join(chunk)
        if is_sup:
            if not cur_sup:
                cur_ctx = "".join(texts)[-12:]
            cur_sup.append(t)
        elif cur_sup:
            sups.append("".join(cur_sup))
            ctxs.append(cur_ctx)
            cur_sup = []
        texts.append(t)
    if cur_sup:
        sups.append("".join(cur_sup))
        ctxs.append(cur_ctx)
    keep = [i for i, x in enumerate(sups) if x.strip()]
    return Para(text="".join(texts).strip(), style=style, sup=[sups[i] for i in keep],
                sup_ctx=[ctxs[i] for i in keep])


def read_docx(path: Path) -> Doc:
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    body = root.find(f"{W}body")
    paras, tables = [], []
    for el in body:
        if el.tag == f"{W}p":
            paras.append(_docx_para(el))
        elif el.tag == f"{W}tbl":
            rows = []
            for tr in el.iter(f"{W}tr"):
                cells = []
                for tc in tr.findall(f"{W}tc"):
                    cells.append(" ".join(_docx_para(p).text for p in tc.iter(f"{W}p")).strip())
                rows.append(cells)
            tables.append(rows)
            for row in rows:
                paras.append(Para(text=" | ".join(row), style="table", in_table=True))
    return Doc(path=path, paras=paras, tables=tables)


_MD_SUP = re.compile(r"<sup>(.*?)</sup>|\^([0-9][0-9,\s\-−–]*)\^?")


def read_text(path: Path) -> Doc:
    raw = path.read_text(encoding="utf-8", errors="replace")
    paras, tables, cur_table = [], [], []
    buf: list[str] = []

    def flush():
        if buf:
            line = " ".join(s.strip() for s in buf).strip()
            sups, ctxs = [], []
            for m in _MD_SUP.finditer(line):
                v = m.group(1) or m.group(2)
                if v and v.strip():
                    sups.append(v)
                    ctxs.append(line[max(0, m.start() - 12):m.start()])
            text = re.sub(r"<sup>(.*?)</sup>", r"\1", line)
            paras.append(Para(text=text, sup=sups, sup_ctx=ctxs))
            buf.clear()

    for line in raw.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            flush()
            cells = [c.strip() for c in s.strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                cur_table.append(cells)
                paras.append(Para(text=" | ".join(cells), style="table", in_table=True))
            continue
        if cur_table:
            tables.append(cur_table)
            cur_table = []
        if not s:
            flush()
            continue
        if re.match(r"^(\(\d+\)|\[\d+\]|\d+\.)\s+\S", s) and buf:
            flush()  # numbered list item, e.g. a reference "(12) Author, A. ..."
        if s.startswith("#"):
            flush()
            paras.append(Para(text=s.lstrip("#").strip(), style="md-heading"))
            continue
        buf.append(s)
    flush()
    if cur_table:
        tables.append(cur_table)
    for p in paras:
        p.text = re.sub(r"[*_]{1,3}([^*_]+)[*_]{1,3}", r"\1", p.text)  # strip md emphasis
    return Doc(path=path, paras=paras, tables=tables)


def load(path_str: str) -> Doc:
    path = Path(path_str)
    if not path.exists():
        sys.exit(f"File not found: {path}")
    if path.suffix.lower() == ".docx":
        doc = read_docx(path)
    elif path.suffix.lower() in (".md", ".txt", ".markdown"):
        doc = read_text(path)
    else:
        sys.exit("Unsupported file type. Use .docx, .md or .txt (save .doc as .docx first).")
    split_parts(doc)
    return doc


# ---------------------------------------------------------------- parts

HEADINGS = {
    "abstract": r"abstract",
    "toc": r"toc graphic|table of contents graphic|for table of contents only",
    "keywords": r"keywords",
    "main": r"(\d+\.\s*)?(introduction|experimental section|experimental|materials and methods|methods"
            r"|results and discussion|results|discussion|computational methods)",
    "conclusions": r"(\d+\.\s*)?conclusions?",
    "back": r"associated content|supporting information|author information|acknowledge?ments?"
            r"|abbreviations|notes|data availability( statement)?",
    "references": r"references( and notes)?|notes and references",
}


def heading_kind(p: Para) -> str | None:
    t = p.text.strip().rstrip(":").strip()
    if not t or len(t) > 60 or p.in_table:
        return None
    t = re.sub(r"^[■▪•#\s]+", "", t).lower()
    for kind, pat in HEADINGS.items():
        if re.fullmatch(pat, t):
            return kind
    return None


def split_parts(doc: Doc) -> None:
    parts = {k: [] for k in ("front", "abstract", "main", "conclusions", "back", "references")}
    state = "front"
    for p in doc.paras:
        if not p.text:
            continue
        kind = heading_kind(p)
        m = re.match(r"^\W*abstract\W*[:.]\s+(.{40,})", p.text, flags=re.I)
        if m and state in ("front",):
            parts["abstract"].append(Para(text=m.group(1), sup=p.sup))
            state = "abstract"
            continue
        if kind:
            if kind in ("toc", "keywords"):
                state = "skip"
            elif kind == "back" and state == "references":
                pass
            else:
                state = kind
            continue
        # ACS template styles, when present, override text cues
        if p.style.startswith("BDAbstract"):
            state = "abstract"
        elif p.style.startswith("TAMainText") and state in ("front", "abstract", "skip"):
            state = "main"
        if state == "skip":
            continue
        parts.setdefault(state, []).append(p)
    # Communication without headings: first abstract paragraph is the abstract
    if not parts["main"] and not parts["conclusions"] and len(parts["abstract"]) > 1:
        parts["main"] = parts["abstract"][1:]
        parts["abstract"] = parts["abstract"][:1]
    doc.parts = parts
    front = [p for p in parts["front"] if p.text and not p.in_table]
    doc.title = front[0].text if front else ""


def words(text: str) -> int:
    return len(re.findall(r"[\wͰ-Ͽ°%]+(?:[\-'.−/][\w%]+)*", text))


def is_caption(text: str) -> re.Match | None:
    return re.match(r"^\W*(Figure|Table|Scheme|Chart)\s+(S?\d+)\s*[.:]", text)


# ---------------------------------------------------------------- citations

UNIT_TOKENS = {"m", "cm", "nm", "mm", "dm", "km", "μm", "µm", "Å", "s", "g", "h", "L", "mL", "K", "mol",
               "min", "kg", "mg", "J", "kJ", "eV", "W", "V", "A", "Pa"}


def parse_cites(s: str) -> list[int]:
    s = norm_dashes(s).replace(" ", "")
    if not re.fullmatch(r"\d+(?:[,\-]\d+)*", s):
        return []
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-", 1)
            if a.isdigit() and b.isdigit() and int(a) <= int(b) <= int(a) + 200:
                out += list(range(int(a), int(b) + 1))
        elif part.isdigit():
            out.append(int(part))
    return out


def looks_like_unit(ctx: str) -> bool:
    ctx = ctx.rstrip()
    if not ctx or ctx[-1].isdigit() or ctx.endswith(("×", "^", "10")):
        return True
    tok = re.split(r"[\s(\[/·]", ctx)[-1]
    return tok in UNIT_TOKENS or tok.endswith(tuple(f"{u}" for u in ("cm", "nm", "mm"))) and len(tok) <= 4



def citation_numbers(p: Para) -> list[int]:
    """Citation numbers in a paragraph, in order: superscripts (skipping unit exponents
    such as m2 or h-1) and bracketed [1], [2,3], [4-6]."""
    seq = []
    ctxs = p.sup_ctx or [""] * len(p.sup)
    for s, ctx in zip(p.sup, ctxs):
        if s.strip().startswith(("-", "+", "\u2212")) or looks_like_unit(ctx):
            continue
        seq += parse_cites(s)
    for mm in re.finditer(r"\[(\d+(?:\s*[,\-\u2013\u2212]\s*\d+)*)\]", p.text):
        seq += parse_cites(mm.group(1))
    return seq
