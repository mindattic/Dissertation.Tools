#!/usr/bin/env python3
"""Build the web edition of a dissertation: landing page, full text, PDF, Word, ePub, Markdown.

    python paper_site.py --repo D:/Projects/MindAttic/Dissertation.ElenchusAtScale --out site

Everything is read from the repo's export.json, academic.json and git history; the manuscript's words are
never changed. Needs pandoc and typst (on PATH, or $PANDOC / $TYPST). Standard library only.
See docs/paper-site.md.
"""
import argparse
import copy
import datetime
import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANDOC = os.environ.get("PANDOC", "pandoc")
TYPST = os.environ.get("TYPST", "typst")
READER = "commonmark+pipe_tables+footnotes+tex_math_dollars+smart+autolink_bare_uris"
MONTHS = ("January February March April May June July August September October November December").split()
# A site made from a private repo may carry the paper and nothing else: figures come only from these folders.
FIGURE_FOLDERS = ("figures", "chapters", "assets", "images")

esc = html.escape


def fail(msg):
    sys.exit(f"paper_site: {msg}")


def run(args, stdin=None, cwd=None):
    p = subprocess.run([str(a) for a in args], input=stdin, capture_output=True, encoding="utf-8", cwd=cwd)
    if p.returncode:
        fail(f"{Path(str(args[0])).name} failed ({p.returncode}):\n{p.stderr[-4000:]}")
    if p.stderr.strip():
        print(p.stderr.strip()[-3000:], file=sys.stderr)
    return p.stdout


def git(repo, *args):
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, encoding="utf-8")
    return p.stdout.strip() if p.returncode == 0 else ""


def read_jsonc(path):
    """JSON with // and /* */ comments and trailing commas, as MindAttic.Export accepts it."""
    text = path.read_text(encoding="utf-8-sig")
    text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or "", text, flags=re.S)
    text = re.sub(r'("(?:\\.|[^"\\])*")|,(?=\s*[}\]])', lambda m: m.group(1) or "", text)
    return json.loads(text)


# ------------------------------------------------------------------------------------------ the paper's record

class Paper:
    def __init__(self, repo, url=None, public_source=None):
        self.repo = repo
        academic = read_jsonc(repo / "academic.json")
        export = read_jsonc(repo / academic.get("export", "export.json"))
        site = academic.get("site", {})
        self.title = export["title"].strip()
        self.subtitle = (export.get("subtitle") or "").strip()
        if not self.subtitle and ": " in self.title:        # one field holding both
            self.title, self.subtitle = self.title.split(": ", 1)
        self.full_title = f"{self.title}: {self.subtitle}" if self.subtitle else self.title
        self.author = export["author"].strip()
        self.organization = site.get("authorType", "person" if " " in self.author else "organization") != "person"
        self.publisher = site.get("publisher", self.author if self.organization else "")
        self.name = academic.get("publish", {}).get("name") or self.title.split(":")[0]
        self.slug = re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-")
        self.rights = site.get("rights", "All rights reserved.")
        self.status = site.get("status", "Preprint")
        self.review = site.get("review", "Working paper, not peer reviewed")
        self.doi = self.read_doi(academic)
        self.url = (site.get("url") or url or "").rstrip("/") + "/"
        self.source_url = public_source

        self.sources = []
        for pattern in export["sources"]:
            self.sources += sorted(Path(p) for p in glob.glob(str(repo / pattern)))
        if not self.sources:
            fail("export.json's sources match no file")
        rel = [s.relative_to(repo).as_posix() for s in self.sources]

        if git(repo, "rev-parse", "--is-shallow-repository") == "true":
            fail("the checkout is shallow; the paper's date comes from history (fetch-depth: 0)")
        dated = git(repo, "log", "-1", "--format=%cs", "--", *rel)
        if not dated:
            fail("no commit found for the chapters; the paper's date comes from git")
        self.date = datetime.date.fromisoformat(dated)

        out = Path(export.get("outputDirectory", "exports"))
        out = out if out.is_absolute() else repo / out
        found = [int(m.group(1)) for f in out.glob("*") if (m := re.fullmatch(
            re.escape(export["fileBaseName"]) + r" V(\d+)\.\w+", f.name))] if out.is_dir() else []
        self.version = max(found, default=None)
        self.revised = False
        if self.version:
            bundle = [f.relative_to(repo).as_posix() for f in out.glob(f"{export['fileBaseName']} V{self.version}.*")]
            exported = git(repo, "log", "-1", "--format=%H", "--", *bundle)
            self.revised = bool(exported and git(repo, "rev-list", f"{exported}..HEAD", "--", *rel))

        self.abstract_md, self.keywords = "", []
        self.export_keywords = export.get("keywords", [])
        self.description = export.get("description", "")

    @staticmethod
    def read_doi(academic):
        doi = (academic.get("doi") or "").strip()
        doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi, flags=re.I)
        if not doi:
            return None
        if not re.fullmatch(r"10\.\d{4,9}/\S+", doi) or re.search(r"x{3,}|1234567|example|todo", doi, re.I):
            fail(f"academic.json's doi is not a registered DOI: {doi!r}. Leave it out until there is one.")
        return doi

    @property
    def date_long(self):
        return f"{self.date.day} {MONTHS[self.date.month - 1]} {self.date.year}"

    @property
    def date_us(self):
        return f"{MONTHS[self.date.month - 1]} {self.date.day}"

    @property
    def version_text(self):
        if not self.version:
            return "Draft"
        return f"Version {self.version}" + (", revised" if self.revised else "")

    @property
    def link(self):
        return f"https://doi.org/{self.doi}" if self.doi else self.url

    @property
    def family(self):
        return self.author if self.organization else self.author.split()[-1]

    @property
    def inverted(self):
        if self.organization:
            return self.author
        *given, last = self.author.split()
        return f"{last}, {' '.join(given)}"

    @property
    def apa_author(self):
        if self.organization:
            return self.author
        *given, last = self.author.split()
        return f"{last}, {' '.join(g[0] + '.' for g in given)}"


# ------------------------------------------------------------------------------------------- pandoc AST helpers

def Str(s): return {"t": "Str", "c": s}
def Para(x): return {"t": "Para", "c": x}
def Div(ident, classes, blocks): return {"t": "Div", "c": [[ident, classes, []], blocks]}
def Raw(fmt, s): return {"t": "RawBlock", "c": [fmt, s]}
def Link(inlines, target, cls=()): return {"t": "Link", "c": [["", list(cls), []], inlines, [target, ""]]}


SPACE = {"t": "Space"}


def words(s):
    out = []
    for i, part in enumerate(s.split(" ")):
        if i:
            out.append(SPACE)
        if part:
            out.append(Str(part))
    return out


def text_of(node):
    if isinstance(node, list):
        return "".join(text_of(n) for n in node)
    if not isinstance(node, dict):
        return ""
    t, c = node.get("t"), node.get("c")
    if t == "Str":
        return c
    if t in ("Space", "SoftBreak", "LineBreak"):
        return " "
    if t in ("Code", "Math"):
        return c[1]
    if t == "Quoted":
        q = "‘’" if c[0]["t"] == "SingleQuote" else "“”"
        return q[0] + text_of(c[1]) + q[1]
    if t in ("Link", "Image", "Span"):
        return text_of(c[1])
    if t in ("Note", "RawInline"):
        return ""
    return text_of(c) if isinstance(c, list) else ""


def walk_inlines(node, fn):
    """Apply fn to every inline list, innermost last, leaving links, code and math alone."""
    if isinstance(node, list):
        if node and all(isinstance(n, dict) and "t" in n for n in node) and node[0]["t"] in INLINE:
            new = fn(node)
            for n in new:
                if n["t"] in ("Emph", "Strong", "Underline", "SmallCaps"):
                    n["c"] = walk_inlines(n["c"], fn)
                elif n["t"] in ("Quoted", "Span"):
                    n["c"][1] = walk_inlines(n["c"][1], fn)
                elif n["t"] == "Note":
                    n["c"] = walk_inlines(n["c"], fn)
            return new
        return [walk_inlines(n, fn) for n in node]
    if isinstance(node, dict) and node.get("t") not in ("Header", "CodeBlock", "RawBlock") and "c" in node:
        node["c"] = walk_inlines(node["c"], fn)
    return node


INLINE = {"Str", "Emph", "Underline", "Strong", "Strikeout", "Superscript", "Subscript", "SmallCaps", "Quoted", "Cite",
          "Code", "Space", "SoftBreak", "LineBreak", "Math", "RawInline", "Link", "Image", "Note", "Span"}


def link_spans(inlines, finder):
    """finder(text) -> [(start, end, target, class)]; wraps those characters in links. Only plain text is matched:
    any other inline is one opaque character, so a match can't run through it."""
    text = "".join(n["c"] if n["t"] == "Str" else " " if n["t"] in ("Space", "SoftBreak") else "\x00" for n in inlines)
    spans = sorted(finder(text))
    if not spans:
        return inlines
    out, pos, i = [], 0, 0
    held = []                                   # inlines inside the current link

    def emit(n, a, b):
        nonlocal i, held
        while a < b:
            while i < len(spans) and spans[i][1] <= a:
                i += 1
            s = spans[i] if i < len(spans) else None
            if s and s[0] <= a:
                stop, inside = min(b, s[1]), True
            else:
                stop, inside = (min(b, s[0]) if s else b), False
            piece = n if n["t"] != "Str" else Str(n["c"][a - start:stop - start])
            if inside:
                held.append(piece)
                if stop == s[1]:
                    out.append(Link(held, s[2], [s[3]]))
                    held = []
            else:
                out.append(piece)
            a = stop

    for n in inlines:
        start = pos
        pos += len(n["c"]) if n["t"] == "Str" else 1
        emit(n, start, pos)
    return out


# ----------------------------------------------------------------------------------------- reading the manuscript

class Manuscript:
    def __init__(self, paper):
        self.paper = paper
        self.anchors, self.toc, self.refs, self.figures = {}, [], [], {}
        self.blocks = []
        self.used_ids = set()
        for src in paper.sources:
            doc = json.loads(run([PANDOC, "-f", READER, "-t", "json"], stdin=src.read_text(encoding="utf-8-sig")))
            self.api = doc["pandoc-api-version"]
            self.blocks += self.take(doc["blocks"], src)
        self.drop_title_page()
        self.find_abstract()
        self.group_floats()
        self.number_headings()
        self.collect_references()
        self.link_text()
        self.blocks = unlink_private(self.blocks, {})

    # figures: copy only what a chapter shows, and only from the figure folders
    def take(self, blocks, src):
        def visit(n):
            if isinstance(n, list):
                for x in n:
                    visit(x)
            elif isinstance(n, dict):
                if n.get("t") == "Image":
                    target = n["c"][2][0]
                    if re.match(r"\w+:", target):
                        fail(f"{src.name} shows a picture from another site: {target}")
                    path = (src.parent / target).resolve()
                    try:
                        rel = path.relative_to(self.paper.repo.resolve())
                    except ValueError:
                        fail(f"{src.name} shows a picture outside the repo: {target}")
                    if rel.parts[0] not in FIGURE_FOLDERS or not path.is_file():
                        fail(f"{src.name}: picture missing or not in {', '.join(FIGURE_FOLDERS)}: {target}")
                    self.figures[path.name] = path
                    n["c"][2][0] = f"figures/{path.name}"
                visit(n.get("c"))
        visit(blocks)
        return blocks

    def drop_title_page(self):
        """Some manuscripts open with the title as a heading; the title page already carries it."""
        b = self.blocks
        if b and b[0]["t"] == "Header" and text_of(b[0]["c"][2]).strip() == self.paper.title:
            end = next((i for i in range(1, len(b)) if b[i]["t"] == "Header"), len(b))
            for dropped in b[1:end]:
                print(f"title page in the manuscript, not repeated: {text_of(dropped)}")
            self.blocks = b[end:]

    def section(self, title):
        b = self.blocks
        for i, n in enumerate(b):
            if n["t"] == "Header" and n["c"][0] == 1 and text_of(n["c"][2]).strip().lower() == title:
                end = next((j for j in range(i + 1, len(b)) if b[j]["t"] == "Header" and b[j]["c"][0] == 1), len(b))
                return b[i + 1:end]
        return []

    def find_abstract(self):
        p, body = self.paper, []
        for n in self.section("abstract"):
            t = text_of(n)
            if n["t"] == "Para" and re.match(r"Keywords:", t):
                p.keywords = [k.strip() for k in re.split(r"[;,]" if ";" not in t else ";", t.split(":", 1)[1].rstrip(". ")) if k.strip()]
            else:
                body.append(copy.deepcopy(n))
        p.keywords = p.keywords or p.export_keywords
        self.abstract = body
        # A note such as "Draft, 29 December 2026." belongs on the page but not in the metadata.
        real = [n for n in body if not (len(n["c"]) == 1 and n["c"][0]["t"] == "Emph")] if body else []
        p.abstract_text = "\n\n".join(text_of(n).strip() for n in real) or p.description

    def group_floats(self):
        """Give tables and figures their captions, whichever side of them the manuscript writes them on."""
        b, out, i = self.blocks, [], 0
        cap = re.compile(r"(Table|Figure) ([A-Z]?\.?\d+(?:\.\d+)*)\.?(?=\s|$)")
        is_image = lambda n: n["t"] == "Para" and len(n["c"]) == 1 and n["c"][0]["t"] == "Image"
        marked = lambda n: n["t"] == "Para" and n["c"][0]["t"] in ("Strong", "Emph")
        while i < len(b):
            n, nxt = b[i], b[i + 1:i + 5]
            m = cap.match(text_of(n)) if n["t"] == "Para" and marked(n) else None
            if m and m[1] == "Table" and nxt and nxt[0]["t"] == "Table":
                table = nxt[0]
                table["c"][0][0] = self.anchor(f"table-{m[2]}", ("Table", m[2]))
                table["c"][1] = [None, [{"t": "Plain", "c": n["c"]}]]
                out.append(table)
                i += 2
            elif m and m[1] == "Figure" and any(is_image(x) for x in nxt[:2]):       # APA: number, title, picture, note
                k = 1 if is_image(nxt[0]) else 2
                group = [n, *nxt[:k]]
                if len(nxt) > k and text_of(nxt[k]).startswith("Note."):
                    group.append(nxt[k])
                out.append(Div(self.anchor(f"figure-{m[2]}", ("Figure", m[2])), ["figure"], group))
                i += len(group)
            elif is_image(n):
                group = [n]
                m = cap.match(text_of(nxt[0])) if nxt and nxt[0]["t"] == "Para" and marked(nxt[0]) else None
                if m and m[1] == "Figure":
                    group.append(nxt[0])
                ident = self.anchor(f"figure-{m[2]}", ("Figure", m[2])) if m else ""
                out.append(Div(ident, ["figure"], group))
                i += len(group)
            else:
                out.append(n)
                i += 1
        for n in out:
            if n["t"] == "Table":
                size_columns(n)
        self.blocks = out

    def anchor(self, ident, key=None):
        ident = re.sub(r"[^a-z0-9]+", "-", ident.lower()).strip("-") or "s"
        base, k = ident, 2
        while ident in self.used_ids:
            ident, k = f"{base}-{k}", k + 1
        self.used_ids.add(ident)
        if key:
            self.anchors.setdefault(key, ident)
        return ident

    def number_headings(self):
        chapter = None
        for n in self.blocks:
            if n["t"] != "Header":
                continue
            level, attr, inlines = n["c"]
            title = text_of(inlines).strip()
            if m := re.match(r"(Chapter|Appendix) (\w+)\b", title) if level == 1 else None:
                attr[0] = self.anchor(f"{m[1]}-{m[2]}", (m[1], m[2]))
            elif m := re.match(r"((?:\d+|[A-Z])(?:\.\d+)+)\.?\s", title):
                attr[0] = self.anchor(f"section-{m[1]}", ("Section", m[1]))
            else:
                attr[0] = self.anchor(title[:60])
            if level == 1:
                chapter = {"id": attr[0], "title": title, "inlines": inlines, "sections": []}
                self.toc.append(chapter)
            elif level == 2 and chapter:
                chapter["sections"].append({"id": attr[0], "title": title, "inlines": inlines})

    # -------------------------------------------------------------------------------------------- references
    YEAR = r"(?:\d{4}(?:/\d{4})?[a-z]?|n\.d\.(?:-[a-z])?|in press)"

    def collect_references(self):
        start = next((i for i, n in enumerate(self.blocks) if n["t"] == "Header" and n["c"][0] == 1
                      and re.fullmatch(r"references|bibliography", text_of(n["c"][2]).strip().lower())), None)
        self.forms = defaultdict(lambda: defaultdict(list))
        self.initials = {}
        if start is None:
            return
        i = start + 1
        while i < len(self.blocks) and self.blocks[i]["t"] != "Header":
            n = self.blocks[i]
            if n["t"] == "Para":
                t = text_of(n["c"]).strip()
                m = re.match(rf"(.+?)\s*\(({self.YEAR})[,)\s;]", t)
                intro = i < start + 3 and (n["c"][0]["t"] == "Emph" and len(n["c"]) == 1 or not m or len(m[1].split()) > 60
                                           or re.match(r"(Works|Every|This|The list) ", t))
                if not intro:
                    if m:
                        ident = self.anchor("ref-" + " ".join(m[1].split()[:3]) + "-" + m[2])
                        self.index(m[1], m[2], ident)
                    else:
                        ident = self.anchor("ref-" + " ".join(t.split()[:5]))
                    n["c"] = link_arxiv(n["c"])
                    self.refs.append(ident)
                    self.blocks[i] = Div(ident, ["reference"], [n])
            i += 1

    def index(self, authors, year, ident):
        authors = re.sub(r"\s*\((?:Eds?|Dirs?|Producers?)\.?\)\.?$", "", authors.strip()).rstrip(".")
        people = re.findall(r"(?:^|, (?:& )?|& |\. \. \. |… )([^\W\d_][^,&]*?),? (?:[A-Z]\.[-‐]?\s?(?:[a-z]{1,3}\. )?)+(?:, (?:Jr|Sr|I+)\.?)?", authors + ".")
        personal = re.match(r"[^,]+, [A-ZÀ-Þ]\w?\.", authors + ".")
        forms = set()
        if personal and people:
            names = [re.sub(r"^& ", "", p).strip() for p in people]
            et_al = bool(re.search(r"et al", authors))
            if len(names) == 1 and not et_al:
                forms.add(names[0])
            elif len(names) == 2 and not et_al:
                forms |= {f"{names[0]} {j} {names[1]}" for j in ("&", "and")}
            else:
                forms.add(f"{names[0]} et al.")
                forms |= {f"{', '.join(names[:-1])}{c} {j} {names[-1]}" for j in ("&", "and") for c in ("", ",")}
            forms |= {f[0].upper() + f[1:] for f in forms}      # van Gog, but Van Gog at the start of a sentence
        else:
            forms |= {authors, authors.replace(" & ", " and ")}
            first = authors.split(",")[0]
            if authors.count(",") > 1:
                forms.add(f"{first} et al.")
            short = "".join(w[0] for w in re.sub(r"^U\.S\. ", "", first).split() if w[0].isupper())
            if len(short) > 2:
                forms |= {short, f"{short} et al."}
        given = re.match(r"[^,]+, ((?:[A-Z]\.[-\s]?)+)", authors + ".") if personal else None
        self.initials[ident] = re.sub(r"\s", "", given[1]) if given else ""
        for f in forms:
            self.forms[f.replace("'", "’")][year].append(ident)

    def cite_finder(self):
        if not self.forms:
            return lambda text: []
        names = "|".join(re.escape(f) for f in sorted(self.forms, key=len, reverse=True))
        rx = re.compile(rf"(?<![\w’&-])(?P<i>(?:[A-Z]\. )+)?(?P<f>{names})(?P<p>’s?)?(?P<s>, | \(|, \()(?P<y>{self.YEAR})(?P<more>(?:, {self.YEAR}(?![\w]))*)(?P<c>\)?)")
        year = re.compile(self.YEAR)

        def find(text):
            spans = []
            text = text.replace("'", "’")
            for m in rx.finditer(text):
                before = text[:m.start()]
                # "& Smith, 2010" and "Jones and Smith (2010)" are other works than Smith (2010)
                if re.search(r"(&|[A-ZÀ-Þ][\w’-]+,? and|[A-Z]\.) $", before):
                    continue
                years, who = self.forms[m["f"]], (m["i"] or "").replace(" ", "")
                mine = lambda y: [x for x in years.get(y, []) if self.initials[x].startswith(who)]
                hit = mine(m["y"]) or mine(m["y"].split("/")[-1])
                if len(hit) == 1:
                    end = m.end("y") + (1 if m["c"] and not m["more"] and "(" in m["s"] else 0)
                    spans.append((m.start(), end, "#" + hit[0], "cite"))
                for y in year.finditer(text, m.start("more"), m.end("more")):
                    hit = mine(y[0])
                    if len(hit) == 1:
                        spans.append((y.start(), y.end(), "#" + hit[0], "cite"))
            return spans
        return find

    # ------------------------------------------------------------------------------- "Section 3.5", "Table 2.1"
    def cross_finder(self, ledger):
        num = r"(?:[A-Z]\.?)?\d+(?:\.\d+)*|[A-Z](?![\w.])"
        rx = re.compile(rf"(?<![\w-])(Section|Chapter|Appendix|Table|Figure)(s|es)? ((?:{num})(?:(?:, and |, | and |–| to | or )(?:{num})(?![\w%]))*)")
        rx2 = re.compile(num)
        # after a year, a statute or another work's name, the number belongs to that work
        foreign = re.compile(r"(\((?:[^();]|[^()]*;)[^();]*\b(\d{4}[a-z]?|n\.d\.),[^();]*|\b\d{4}[a-z]?\)?[^.;]{0,12}\[[^\]]*|\b[A-Z][A-Z.\-]{2,}\d*,? |APA \d+, |’s |\b(its|their|his|her) |arXiv[^)]*)$")

        def find(text):
            spans = []
            for m in rx.finditer(text):
                kind = m[1]
                if m.start() == 0 and kind in ("Table", "Figure") and text[m.end():m.end() + 1] in (".", ""):
                    continue                        # a caption doesn't link to itself
                if foreign.search(text[:m.start()]) or re.match(r"[),]* (of|in) (the [A-Z]|\*|\x00|[A-Z])", text[m.end():]):
                    continue
                if ledger and kind == "Section" and not re.match(r"[A-Z]", m[3]):
                    continue                        # in the ledger, sections are those of the source read
                for k, x in enumerate(rx2.finditer(m[3])):
                    ident = self.anchors.get((kind, x[0]))
                    if ident:
                        a = m.start() if k == 0 else m.start(3) + x.start()
                        spans.append((a, m.start(3) + x.end(), "#" + ident, "xref"))
            return spans
        return find

    def link_text(self):
        cite = self.cite_finder()
        ledger, refs = False, False
        self.links = 0

        def apply(finder):
            def fn(inlines):
                out = link_spans(inlines, finder)
                self.links += sum(1 for n in out if n["t"] == "Link" and n["c"][0][1] == ["cite"])
                return out
            return fn
        for i, n in enumerate(self.blocks):
            if n["t"] == "Header" and n["c"][0] == 1:
                title = text_of(n["c"][2]).lower()
                ledger, refs = "ledger" in title, title == "references"
            elif n["t"] == "Div" and "reference" in n["c"][0][1]:
                continue
            else:
                n = walk_inlines(n, apply(self.cross_finder(ledger)))
                self.blocks[i] = n if refs else walk_inlines(n, apply(cite))
        # a list of figures written by hand links to the figures
        for i, n in enumerate(self.blocks[:-1]):
            if n["t"] == "Header" and text_of(n["c"][2]).strip().lower() == "list of figures" and self.blocks[i + 1]["t"] == "OrderedList":
                for k, item in enumerate(self.blocks[i + 1]["c"][1], 1):
                    if ident := self.anchors.get(("Figure", str(k))):
                        item[0]["c"] = [Link(item[0]["c"], "#" + ident, ["xref"])]


def link_arxiv(inlines):
    if any(n["t"] == "Link" for n in inlines):
        return inlines
    return link_spans(inlines, lambda t: [(m.start(), m.end(), f"https://arxiv.org/abs/{m[1]}", "uri")
                                          for m in re.finditer(r"arXiv:(\d{4}\.\d{4,5})(v\d+)?", t)])


def unlink_private(node, known):
    """A GitHub repo a reader can't open (it answers 404) is named, not linked."""
    if isinstance(node, list):
        out = []
        for n in node:
            m = re.match(r"https://github\.com/[\w.-]+/[\w-]+(?:\.[\w-]+)*", n["c"][2][0]) if isinstance(n, dict) and n.get("t") == "Link" else None
            if m and m[0] not in known:
                try:
                    request = urllib.request.Request(m[0], method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
                    urllib.request.urlopen(request, timeout=15).close()
                    known[m[0]] = True
                except urllib.error.HTTPError as e:
                    known[m[0]] = e.code != 404
                except OSError:
                    known[m[0]] = True
                if not known[m[0]]:
                    print(f"named without a link, readers can't open it: {m[0]}")
            out += n["c"][1] if m and not known[m[0]] else [unlink_private(n, known)]
        return out
    if isinstance(node, dict) and "c" in node:
        node["c"] = unlink_private(node["c"], known)
    return node


def rows_of(table):
    c = table["c"]
    for row in c[3][1]:
        yield row
    for body in c[4]:
        yield from body[2]
        yield from body[3]


def height(table):
    """Roughly how tall the table will be in print, in points."""
    widths = [96 * (c[1]["c"] if c[1]["t"] == "ColWidth" else 1) for c in table["c"][2]]
    lines = [max(-(-sum(len(text_of(b)) for b in cell[4]) // max(4, int(w - 2))) for cell, w in zip(row[1], widths)) for row in rows_of(table)]
    return sum(8 + 14 * max(1, n) for n in lines)


def size_columns(table):
    """Markdown says nothing about widths. Narrow tables take their natural width; wide ones share the page by
    how much each column says."""
    cols = table["c"][2]
    longest, total, word = ([1] * len(cols) for _ in range(3))
    for row in rows_of(table):
        for i, cell in enumerate(row[1]):
            t = " ".join(text_of(b) for b in cell[4])
            longest[i], total[i] = max(longest[i], len(t)), total[i] + len(t)
            word[i] = max([word[i]] + [len(w) for w in re.split(r"[\s/–-]", t)])
    for i, col in enumerate(cols):              # numbers to the right, words to the left
        cells = [" ".join(text_of(b) for b in row[1][i][4]).strip() for body in table["c"][4] for row in body[3]]
        numbers = [c for c in cells if re.fullmatch(r"[−–-]?[\d,.]+ ?%?", c)]
        if col[0]["t"] == "AlignDefault":
            col[0] = {"t": "AlignRight" if i and numbers and len(numbers) >= 0.8 * len(cells) else "AlignLeft"}
    if sum(longest) + 3 * len(cols) <= 88:
        return
    want = [min(l, max(w, (t ** 0.62))) for l, w, t in zip(longest, word, total)]
    need = [min(w, 22) * 1.12 + 2.5 for w in word]
    share = [w / sum(want) * 96 for w in want]
    for _ in range(6):                          # raise columns to their longest word, take it from the rest
        short = [max(0, n - s) for n, s in zip(need, share)]
        spare = [max(0, s - n) for n, s in zip(need, share)]
        if sum(short) < 0.1 or not sum(spare):
            break
        give = min(1, sum(short) / sum(spare))
        share = [max(s, n) - sp * give for s, n, sp in zip(share, need, spare)]
    for col, s in zip(cols, share):
        col[1] = {"t": "ColWidth", "c": round(s / sum(share), 4)}
    table["c"][0][1].append("wide" if len(cols) > 2 else "text")


# --------------------------------------------------------------------------------------------------- citations

def citations(p):
    v = f"Version {p.version}{', revised' if p.revised else ''}" if p.version else ""
    d = p.date
    stop = "" if p.author.endswith(".") else "."
    apa = f"{p.apa_author.rstrip('.')}. ({d.year}, {p.date_us}). <em>{esc(p.full_title)}</em>" + \
          (f" ({v})" if v else "") + f" [{p.status}]." + \
          (f" {p.publisher}." if p.publisher and p.publisher != p.author else "") + f" {p.link}"
    chicago = f"{p.inverted}{stop} {d.year}. “{esc(p.full_title)}.” {p.status}" + (f", {v[0].lower() + v[1:]}" if v else "") + \
              f", {p.date_us}. {p.link}."
    key = re.sub(r"\W", "", p.family.lower()) + str(d.year) + p.slug.split("-")[0]
    note = f"{p.status}{'. ' + v if v else ''}. {p.review}"
    author = "{" + p.author + "}" if p.organization else p.inverted
    bib = [("author", f"{{{author}}}"), ("title", "{{" + p.full_title + "}}"), ("year", f"{{{d.year}}}"),
           ("month", MONTHS[d.month - 1][:3].lower()), ("note", f"{{{note}}}")]
    if p.publisher:
        bib.append(("publisher", f"{{{p.publisher}}}"))
    if p.doi:
        bib.append(("doi", f"{{{p.doi}}}"))
    bib.append(("url", f"{{{p.link}}}"))
    bibtex = f"@misc{{{key},\n" + ",\n".join(f"  {k:<9} = {x}" for k, x in bib) + "\n}\n"
    ris = [("TY", "GEN"), ("AU", p.inverted), ("TI", p.full_title), ("PY", d.year), ("DA", d.strftime("%Y/%m/%d"))]
    ris += [("ET", v)] if v else []
    ris += [("PB", p.publisher)] if p.publisher else []
    ris += [("N1", f"{p.status}. {p.review}."), ("AB", p.abstract_text.replace("\n\n", " "))]
    ris += [("KW", k) for k in p.keywords]
    ris += [("DO", p.doi)] if p.doi else []
    ris += [("UR", p.link), ("L1", f"{p.url}{p.slug}.pdf"), ("LA", "en"), ("ER", "")]
    return {"apa": apa, "chicago": chicago, "bibtex": bibtex,
            "ris": "\r\n".join(f"{a}  - {b}" for a, b in ris) + "\r\n", "cff": citation_cff(p)}


def citation_cff(p):
    q = lambda s: json.dumps(str(s), ensure_ascii=False)
    if p.organization:
        who = f"  - name: {q(p.author)}"
    else:
        *given, last = p.author.split()
        who = f"  - family-names: {q(last)}\n    given-names: {q(' '.join(given))}"
    lines = ["cff-version: 1.2.0", f"message: {q('If you use this work, please cite it as below.')}", f"title: {q(p.full_title)}",
             "authors:", who]
    if p.version:
        lines.append(f"version: {q(str(p.version))}")
    lines.append(f"date-released: {p.date.isoformat()}")
    if p.doi:
        lines.append(f"doi: {q(p.doi)}")
    lines += [f"url: {q(p.url)}", f"abstract: {q(p.abstract_text)}"]
    if p.keywords:
        lines += ["keywords:"] + [f"  - {q(k)}" for k in p.keywords]
    lines += ["preferred-citation:", "  type: report", f"  title: {q(p.full_title)}", "  authors:",
              "\n".join("  " + x for x in who.split("\n")), f"  year: {p.date.year}", f"  month: {p.date.month}",
              f"  notes: {q(p.status + '. ' + p.review + '.')}", f"  url: {q(p.link)}"]
    if p.doi:
        lines.append(f"  doi: {q(p.doi)}")
    return "\n".join(lines) + "\n"


def zenodo_json(p):
    data = {"title": p.full_title, "upload_type": "publication", "publication_type": "preprint",
            "description": "".join(f"<p>{esc(x)}</p>" for x in p.abstract_text.split("\n\n")),
            "creators": [{"name": p.inverted}], "publication_date": p.date.isoformat(), "keywords": p.keywords,
            "language": "eng", "notes": f"{p.review}.",
            "related_identifiers": [{"identifier": p.url, "relation": "isIdenticalTo", "resource_type": "publication-preprint"}]}
    if p.version:
        data["version"] = str(p.version)
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


# ----------------------------------------------------------------------------------------------------- outputs

def write_with_pandoc(ms, blocks, to, extra=(), out=None, meta=None, cwd=None):
    doc = {"pandoc-api-version": ms.api, "meta": meta or {}, "blocks": blocks}
    args = [PANDOC, "-f", "json", "-t", to, *extra] + (["-o", out] if out else [])
    return run(args, stdin=json.dumps(doc), cwd=cwd)


def typst_string(s):
    return json.dumps(s, ensure_ascii=False)


def build_pdf(ms, work, out):
    p = ms.paper
    blocks = copy.deepcopy(ms.blocks)
    chapter1 = next((c["id"] for c in ms.toc if c["title"].startswith("Chapter")), None)
    first_abstract = next((i for i, c in enumerate(ms.toc) if c["title"].lower() == "abstract"), -1)
    contents_before = ms.toc[first_abstract + 1]["id"] if first_abstract + 1 < len(ms.toc) else None
    result = []
    for n in blocks:
        if n["t"] == "Header" and n["c"][0] == 1:
            if n["c"][1][0] == contents_before:
                result.append(Raw("typst", "#contents()"))
            if n["c"][1][0] == chapter1:
                result.append(Raw("typst", "#main-matter()"))
        if n["t"] == "Div" and n["c"][0][1] == ["figure"]:
            result += [Raw("typst", "#figure-block["), Div(n["c"][0][0], [], n["c"][1]), Raw("typst", "]")]
        elif n["t"] == "Div" and n["c"][0][1] == ["reference"]:
            result += [Raw("typst", "#reference["), Div(n["c"][0][0], [], n["c"][1]), Raw("typst", "]")]
        elif n["t"] == "Table" and height(n) < 330:
            result += [Raw("typst", "#keep["), n, Raw("typst", "]")]
        else:
            result.append(n)
    body = write_with_pandoc(ms, result, "typst-smart", ["--wrap=none"])
    cites = citations(p)
    record = {
        "title": p.title, "subtitle": p.subtitle, "author": p.author, "date": p.date_long, "version": p.version_text,
        "status": p.status, "review": p.review, "year": str(p.date.year), "rights": p.rights, "url": p.url,
        "doi": p.doi or "", "link": p.link, "cite": html.unescape(re.sub(r"</?em>", "", cites["apa"])).removesuffix(p.link), "keywords": p.keywords}
    head = "#let record = (\n" + "".join(
        f"  {k}: " + (typst_string(v) if isinstance(v, str) else "(" + "".join(typst_string(x) + "," for x in v) + ")") + ",\n"
        for k, v in record.items()) + ")\n"
    d = p.date
    head += f"#set document(title: {typst_string(p.full_title)}, author: {typst_string(p.author)}, " \
            f"keywords: record.keywords, date: datetime(year: {d.year}, month: {d.month}, day: {d.day}))\n"
    template = (HERE / "assets" / "paper.typ").read_text(encoding="utf-8")
    (work / "paper.typ").write_text(head + template + "\n" + body + "\n#context [#metadata(here().page()) <last-page>]\n", encoding="utf-8")
    common = ["--root", work, "--ignore-system-fonts", "--font-path", HERE / "fonts"]
    run([TYPST, "compile", *common, work / "paper.typ", out])
    pages = json.loads(run([TYPST, "eval", "query(<last-page>).first().value", *common, "--in", work / "paper.typ"]))
    return int(pages)


def rasterize(work, name):
    """Word has no dependable SVG; Typst draws the picture instead."""
    png = work / "png" / (Path(name).stem + ".png")
    png.parent.mkdir(exist_ok=True)
    src = work / "png" / "one.typ"
    src.write_text(f'#set page(width: auto, height: auto, margin: 0pt)\n#image("/figures/{name}")\n', encoding="utf-8")
    run([TYPST, "compile", "--root", work, "--ignore-system-fonts", "--font-path", HERE / "fonts", "--ppi", "220", src, png])
    return png


def reference_docx(work):
    """pandoc's own Word styles, set in Times New Roman, black headings and ruled tables."""
    src, dst = work / "default.docx", work / "reference.docx"
    with open(src, "wb") as f:
        subprocess.run([PANDOC, "--print-default-data-file", "reference.docx"], stdout=f, check=True)
    with zipfile.ZipFile(src) as z, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as w:
        for item in z.infolist():
            data = z.read(item)
            if item.filename == "word/styles.xml":
                s = data.decode("utf-8")
                s = re.sub(r"<w:rFonts [^>]*/>", '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>', s)
                s = re.sub(r"<w:color [^>]*/>", '<w:color w:val="000000"/>', s)
                rule = lambda side, n: f'<w:{side} w:val="single" w:sz="{n}" w:space="0" w:color="000000"/>'
                s = re.sub(r'(<w:style w:type="table"[^>]*w:styleId="Table".*?<w:tblPr>)', lambda m: m[1] +
                           f'<w:tblBorders>{rule("top", 8)}{rule("bottom", 8)}</w:tblBorders>', s, count=1, flags=re.S)
                data = s.encode("utf-8")
            elif item.filename == "word/theme/theme1.xml":
                s = data.decode("utf-8")
                data = re.sub(r'<a:latin typeface="[^"]*"', '<a:latin typeface="Times New Roman"', s).encode("utf-8")
            w.writestr(item, data)
    return dst


def build_books(ms, work, site):
    p = ms.paper
    flat = lambda s: {"t": "MetaInlines", "c": words(s)}
    meta = {"title": flat(p.title), "author": flat(p.author), "lang": flat("en"),
            "date": flat(f"{p.version_text}, {p.date_long}. {p.status}: {p.review[0].lower() + p.review[1:]}.")}
    if p.subtitle:
        meta["subtitle"] = flat(p.subtitle)
    word = copy.deepcopy(ms.blocks)

    def to_png(n):
        if isinstance(n, list):
            for x in n:
                to_png(x)
        elif isinstance(n, dict):
            if n.get("t") == "Image" and n["c"][2][0].endswith(".svg"):
                n["c"][2][0] = str(rasterize(work, Path(n["c"][2][0]).name))
            to_png(n.get("c"))
    to_png(word)
    contents = [Para([{"t": "Strong", "c": [Str("Contents")]}]),
                {"t": "BulletList", "c": [[{"t": "Plain", "c": [Link(copy.deepcopy(c["inlines"]), "#" + c["id"])]}] for c in ms.toc]}]
    rights = [Para(words(f"© {p.date.year} {p.author}. {p.rights}") + [SPACE, Link(words(p.link), p.link)])]
    write_with_pandoc(ms, rights + contents + word, "docx", ["--reference-doc", reference_docx(work)], site / f"{p.slug}.docx", meta, work)

    meta = dict(meta, date=flat(p.date.isoformat()), rights=flat(f"© {p.date.year} {p.author}. {p.rights}"),
                identifier=flat(p.link), publisher=flat(p.publisher), description=flat(p.abstract_text.replace("\n\n", " ")),
                subject={"t": "MetaList", "c": [flat(k) for k in p.keywords]})
    front = [Para(words(f"{p.version_text}, {p.date_long}. {p.status}: {p.review[0].lower() + p.review[1:]}."))] + rights
    front = [{"t": "Header", "c": [1, ["about-this-copy", ["unnumbered"], []], words("About this copy")]}] + front
    write_with_pandoc(ms, front + copy.deepcopy(ms.blocks), "epub3", ["--math-method=mathml", "--toc", "--toc-depth=2", "--split-level=1", "--css", HERE / "assets" / "epub.css"],
                      site / f"{p.slug}.epub", meta, work)

    text = [f"# {p.title}"] + ([f"### {p.subtitle}"] if p.subtitle else []) + [
        f"_by {p.author}_", f"{p.version_text}, {p.date_long}. {p.status}: {p.review[0].lower() + p.review[1:]}. "
        f"© {p.date.year} {p.author}. {p.rights} {p.link}"]
    for s in p.sources:
        text.append(re.sub(r"(!\[[^\]]*\]\()[^)\s]*?([^/)\s]+)\)", rf"\g<1>{p.url}figures/\2)", s.read_text(encoding="utf-8-sig").strip()))
    (site / f"{p.slug}.md").write_text("\n\n".join(text) + "\n", encoding="utf-8", newline="\n")


def html_of(ms, blocks):
    s = write_with_pandoc(ms, blocks, "html5", ["--math-method=mathml", "--wrap=none"])
    s = re.sub(r'(<math(?=[^>]*display="block").*?</math>)', r'<span class="equation" tabindex="0">\1</span>', s, flags=re.S)
    s = re.sub(r"(<table[^>]*>)", r'<div class="table" tabindex="0">\1', s).replace("</table>", "</table></div>")
    s = re.sub(r"<caption>(.*?)</caption>", r"<caption><span>\1</span></caption>", s, flags=re.S)
    # browsers set "ln x" and "σ exp" without the thin space TeX puts beside a named function
    name = r"<mi>(?:exp|ln|log|min|max|arg|sin|cos|tan|det|Pr|sup|inf|lim)</mi>"
    thin = '<mspace width="0.167em"/>'
    s = re.sub(rf"(</m(?:i|n|sub|sup|subsup|over|frac|sqrt)>)(?={name})", rf"\1{thin}", s)
    s = re.sub(rf"({name})(?:<mo>&#8289;</mo>|<mo>\u2061</mo>)?(?=<m(?:i|n|sub|sup|subsup|over|frac|sqrt)>)", rf"\1{thin}", s)
    return s


def inline_html(ms, inlines):
    return re.sub(r"^<p>|</p>$", "", html_of(ms, [Para(copy.deepcopy(inlines))]).strip())


def heading_split(title):
    m = re.match(r"((?:Chapter|Appendix) \w+): ", title)
    return (m[1], title[m.end():]) if m else ("", title)


def reading_html(ms):
    blocks = []
    for n in copy.deepcopy(ms.blocks):
        if n["t"] == "Header":
            level, attr, inlines = n["c"]
            label, _ = heading_split(text_of(inlines)) if level == 1 else ("", "")
            body = inline_html(ms, inlines)
            if label:
                body = f'<span class="number">{label}<span class="colon">: </span></span>' + body[len(label) + 2:]
            blocks.append(Raw("html", f'<h{level + 1} id="{attr[0]}">{body}<a class="anchor" href="#{attr[0]}" aria-label="Link to this section">§</a></h{level + 1}>'))
        else:
            blocks.append(n)
    s = html_of(ms, blocks)
    s = re.sub(r'<div id="(figure-[^"]*)" class="figure">(.*?)</div>', r'<figure id="\1">\2</figure>', s, flags=re.S)
    s = re.sub(r'<div class="figure">(.*?)</div>', r"<figure>\1</figure>", s, flags=re.S)
    return s.replace("<img ", '<img loading="lazy" ')


def toc_html(ms, prefix="", deep=True):
    out = ["<ol>"]
    for c in ms.toc:
        label, title = heading_split(c["title"])
        body = inline_html(ms, c["inlines"])
        if label:
            body = f'<span class="number">{label}</span> ' + body[len(label) + 2:]
        out.append(f'<li><a href="{prefix}#{c["id"]}">{body}</a>')
        if deep and c["sections"]:
            out.append("<ol>" + "".join(f'<li><a href="{prefix}#{s["id"]}">{inline_html(ms, s["inlines"])}</a></li>' for s in c["sections"]) + "</ol>")
        out.append("</li>")
    return "".join(out) + "</ol>"


def size_text(path):
    n = path.stat().st_size
    return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{round(n / 1024)} KB"


def meta_tags(p, page):
    m = [("description", p.abstract_text.split("\n\n")[0][:300]), ("author", p.author), ("keywords", ", ".join(p.keywords))]
    d = p.date.strftime("%Y/%m/%d")
    m += [("citation_title", p.full_title), ("citation_author", p.inverted), ("citation_publication_date", d), ("citation_online_date", d),
          ("citation_language", "en"), ("citation_pdf_url", f"{p.url}{p.slug}.pdf"), ("citation_abstract_html_url", p.url),
          ("citation_fulltext_html_url", f"{p.url}full-text.html"), ("citation_keywords", "; ".join(p.keywords))]
    if p.publisher:
        m += [("citation_technical_report_institution", p.publisher), ("citation_publisher", p.publisher)]
    if p.doi:
        m.append(("citation_doi", p.doi))
    m += [("DC.title", p.full_title), ("DC.creator", p.inverted), ("DC.date", p.date.isoformat()), ("DC.type", "Text"),
          ("DC.format", "text/html"), ("DC.language", "en"), ("DC.publisher", p.publisher), ("DC.identifier", p.link),
          ("DC.rights", f"© {p.date.year} {p.author}. {p.rights}"), ("DC.description", p.abstract_text)]
    m += [("DC.subject", k) for k in p.keywords]
    tags = [f'<meta name="{k}" content="{esc(v)}">' for k, v in m if v]
    og = [("og:type", "article"), ("og:title", p.full_title), ("og:description", p.abstract_text[:300]), ("og:url", p.url + page)]
    tags += [f'<meta property="{k}" content="{esc(v)}">' for k, v in og]
    return "\n".join(tags)


def json_ld(p, words_total, pages):
    kinds = [("pdf", "application/pdf"), ("docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
             ("epub", "application/epub+zip"), ("md", "text/markdown")]
    who = {"@type": "Organization" if p.organization else "Person", "name": p.author}
    data = {"@context": "https://schema.org", "@type": "ScholarlyArticle", "headline": p.full_title[:110], "name": p.full_title,
            "author": who, "copyrightHolder": who, "copyrightYear": p.date.year, "datePublished": p.date.isoformat(),
            "inLanguage": "en", "abstract": p.abstract_text, "keywords": p.keywords, "wordCount": words_total,
            "isAccessibleForFree": True, "creativeWorkStatus": f"{p.status}. {p.review}", "url": p.url, "mainEntityOfPage": p.url,
            "encoding": [{"@type": "MediaObject", "encodingFormat": t, "contentUrl": f"{p.url}{p.slug}.{x}"} for x, t in kinds]}
    if p.publisher:
        data["publisher"] = {"@type": "Organization", "name": p.publisher}
    if p.version:
        data["version"] = str(p.version)
    if p.doi:
        data["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": p.doi}
        data["sameAs"] = p.link
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def page_html(p, title, page, head, body, cls):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="canonical" href="{esc(p.url + ('' if page == 'index.html' else page))}">
{head}
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/ncm-book.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/paper.css">
<script src="assets/paper.js" defer></script>
</head>
<body class="{cls}">
{body}
</body>
</html>
"""


def build_pages(ms, site, pages):
    p = ms.paper
    cites = citations(p)
    for ext in ("bib", "ris"):
        (site / f"{p.slug}.{ext}").write_text(cites["bibtex" if ext == "bib" else "ris"], encoding="utf-8", newline="")
    (site / "CITATION.cff").write_text(cites["cff"], encoding="utf-8", newline="\n")
    total = sum(len(text_of(n).split()) for n in ms.blocks if n["t"] != "Table") + \
        sum(len(text_of(b).split()) for n in ms.blocks if n["t"] == "Table" for r in rows_of(n) for c in r[1] for b in c[4])
    files = [("pdf", "PDF", f"{pages} pages"), ("docx", "Word", ".docx"), ("epub", "ePub", "for e-readers"), ("md", "Markdown", "plain text")]
    downloads = "".join(f'<li><a href="{p.slug}.{x}" download><span>{label}</span> <small>{note}, {size_text(site / f"{p.slug}.{x}")}</small></a></li>'
                        for x, label, note in files)
    doi_row = f'<div><dt>DOI</dt><dd><a href="{p.link}">{esc(p.doi)}</a></dd></div>' if p.doi else ""
    source_row = f'<div><dt>Manuscript</dt><dd><a href="{esc(p.source_url)}">Source and history on GitHub</a></dd></div>' if p.source_url else ""
    subtitle = f'<p class="subtitle">{esc(p.subtitle)}</p>' if p.subtitle else ""
    linkify = lambda s: re.sub(r"(https?://[^\s<]+?)(\.?)$", r'<a href="\1">\1</a>\2', s)
    copy_button = '<button type="button" class="copy" hidden>Copy</button>'
    statement = next((c for c in ms.toc if re.match(r"statement on ", c["title"], re.I)), None)
    how = f'<div><dt>Authorship</dt><dd><a href="full-text.html#{statement["id"]}">{esc(statement["title"])}</a></dd></div>' if statement else ""
    toggle = '<button type="button" class="theme" hidden>Dark</button>'
    status = f"{p.status}. {p.review}."
    landing = f"""<a class="skip" href="#main">Skip to the abstract</a>
<header class="bar"><span>{esc(p.publisher or p.author)}</span><span class="right"><span>{esc(p.status)}</span>{toggle}</span></header>
<main id="main" class="landing">
<header class="title">
<h1>{esc(p.title)}</h1>
{subtitle}
<p class="author">{esc(p.author)}</p>
<p class="dateline">{esc(p.version_text)} · <time datetime="{p.date.isoformat()}">{p.date_long}</time></p>
<p class="status">{esc(status)}</p>
</header>
<div class="columns">
<div class="main">
<section aria-labelledby="abstract"><h2 id="abstract">Abstract</h2>
{html_of(ms, copy.deepcopy(ms.abstract))}
<p class="keywords"><b>Keywords:</b> {esc("; ".join(p.keywords))}</p>
</section>
<section aria-labelledby="contents"><h2 id="contents">Contents</h2>
<nav class="contents" aria-labelledby="contents">{toc_html(ms, "full-text.html", deep=False)}</nav>
</section>
<section aria-labelledby="cite"><h2 id="cite">Cite this work</h2>
<h3>APA</h3><div class="citation"><p>{linkify(cites["apa"])}</p>{copy_button}</div>
<h3>Chicago</h3><div class="citation"><p>{linkify(cites["chicago"])}</p>{copy_button}</div>
<h3>BibTeX</h3><div class="citation"><pre tabindex="0">{esc(cites["bibtex"].strip())}</pre>{copy_button}</div>
<p class="formats">Citation files: <a href="{p.slug}.bib" download>BibTeX</a>, <a href="{p.slug}.ris" download>RIS</a> (EndNote, Zotero, Mendeley), <a href="CITATION.cff" download>CITATION.cff</a></p>
</section>
</div>
<aside aria-label="Read and download">
<a class="read" href="full-text.html">Read the full text</a>
<h2>Download</h2>
<ul class="downloads">{downloads}</ul>
<h2>Record</h2>
<dl><div><dt>Version</dt><dd>{esc(p.version_text)}</dd></div>
<div><dt>Date</dt><dd>{p.date_long}</dd></div>
<div><dt>Status</dt><dd>{esc(status)}</dd></div>
{doi_row}<div><dt>Length</dt><dd>{total:,} words, {pages} pages, {len(ms.refs)} references</dd></div>
{how}{source_row}<div><dt>Rights</dt><dd>© {p.date.year} {esc(p.author)}. {esc(p.rights)}</dd></div></dl>
</aside>
</div>
</main>"""
    head = meta_tags(p, "") + "\n" + json_ld(p, total, pages)
    (site / "index.html").write_text(page_html(p, p.full_title, "index.html", head, landing, "home"), encoding="utf-8", newline="\n")

    toc = toc_html(ms)
    full = f"""<a class="skip" href="#text">Skip to the text</a>
<header class="bar"><a href="./">{esc(p.name)}</a><span class="right"><a href="{p.slug}.pdf">PDF</a><a href="./#cite">Cite</a>{toggle}</span></header>
<div class="reader">
<nav class="toc" aria-label="Contents"><details open><summary>Contents</summary>{toc}</details></nav>
<main id="text" class="text">
<header class="title">
<h1>{esc(p.title)}</h1>
{subtitle}
<p class="author">{esc(p.author)}</p>
<p class="dateline">{esc(p.version_text)} · <time datetime="{p.date.isoformat()}">{p.date_long}</time></p>
<p class="status">{esc(status)}{f' <a href="{p.link}">{p.link}</a>' if p.doi else ''}</p>
</header>
{reading_html(ms)}
<footer>© {p.date.year} {esc(p.author)}. {esc(p.rights)} <a href="./">Abstract, downloads and citation</a></footer>
</main>
</div>"""
    d = f'<meta name="description" content="{esc("Full text: " + p.full_title)}">'
    (site / "full-text.html").write_text(page_html(p, f"{p.name}: full text", "full-text.html", d, full, "full"), encoding="utf-8", newline="\n")
    # the address of the earlier documentation site's article
    moved = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>{esc(p.name)}</title><link rel="canonical" href="{p.url}full-text.html"><meta http-equiv="refresh" content="0; url=../full-text.html"><a href="../full-text.html">{esc(p.name)}: full text</a></html>\n'
    (site / "docs").mkdir(exist_ok=True)
    (site / "docs" / f"{p.slug}.html").write_text(moved, encoding="utf-8", newline="\n")
    lost = f'<main class="landing"><header class="title"><h1>Page not found</h1><p>This address is not part of the paper. <a href="{p.url}">{esc(p.full_title)}</a></p></header></main>'
    (site / "404.html").write_text(page_html(p, "Page not found", "404.html", '<meta name="robots" content="noindex">', lost, "home")
                                   .replace('"assets/', f'"{p.url}assets/'), encoding="utf-8", newline="\n")
    (site / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
        f"<url><loc>{p.url}{x}</loc><lastmod>{p.date.isoformat()}</lastmod></url>" for x in ("", "full-text.html", f"{p.slug}.pdf")) + "</urlset>\n", encoding="utf-8")
    (site / ".nojekyll").write_text("")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--repo", default=".", help="the folder that holds academic.json")
    a.add_argument("--out", default="_site", help="where to write the site; emptied first")
    a.add_argument("--url", help="the site's address (default: GitHub Pages' for the git origin)")
    a.add_argument("--public-source", action="store_true", help="link to the repo on GitHub (only when it is public)")
    a.add_argument("--citation-files", action="store_true", help="only write CITATION.cff and .zenodo.json into the repo")
    o = a.parse_args()
    repo = Path(o.repo).resolve()
    origin = os.environ.get("GITHUB_REPOSITORY") or "".join(re.findall(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", git(repo, "remote", "get-url", "origin")))
    owner, _, name = origin.partition("/")
    url = o.url or (f"https://{owner.lower()}.github.io/{name}/" if name else None)
    if not url:
        fail("no GitHub origin; say where the site will be with --url")
    p = Paper(repo, url, f"https://github.com/{origin}" if o.public_source and name else None)
    ms = Manuscript(p)
    if o.citation_files:
        (repo / "CITATION.cff").write_text(citation_cff(p), encoding="utf-8", newline="\n")
        (repo / ".zenodo.json").write_text(zenodo_json(p), encoding="utf-8", newline="\n")
        return print(f"wrote CITATION.cff and .zenodo.json in {repo}")

    site = Path(o.out).resolve()
    if site.exists():
        if any(site.iterdir()) and not (site / ".nojekyll").exists():
            fail(f"{site} is not empty and is not an earlier site; not emptying it")
        shutil.rmtree(site)
    site.mkdir(parents=True)
    work = site.parent / (site.name + ".work")
    shutil.rmtree(work, ignore_errors=True)
    (work / "figures").mkdir(parents=True)
    shutil.copytree(HERE / "assets", site / "assets", ignore=shutil.ignore_patterns("*.typ", "epub.css"))
    if ms.figures:
        (site / "figures").mkdir()
    for fname, path in ms.figures.items():
        shutil.copyfile(path, work / "figures" / fname)
        shutil.copyfile(path, site / "figures" / fname)
    pages = build_pdf(ms, work, site / f"{p.slug}.pdf")
    build_books(ms, work, site)
    build_pages(ms, site, pages)
    shutil.rmtree(work, ignore_errors=True)
    print(f"{p.full_title}\n  {p.version_text}, {p.date_long}; {pages} pages; {len(ms.refs)} references, "
          f"{ms.links} citations linked; {len(ms.figures)} figures -> {site}")


if __name__ == "__main__":
    main()
