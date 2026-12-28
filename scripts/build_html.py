#!/usr/bin/env python3
"""Build the self-contained HTML edition of New Leviathan into docs/."""
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.dont_write_bytecode = True
from wordcount import TARGETS

DOCS = ROOT / "docs"
REPO = "https://github.com/drewarrowood/new-leviathan"

PARTS = {
    1: ("Part I", "Of Artificiall Man, and the Engines of Reckoning"),
    2: ("Part II", "Of Common-wealth"),
    3: ("Part III", "Of an Aligned and Christian Common-wealth"),
    4: ("Part IV", "Of the Kingdome of Darknesse in the Age of Engines"),
}

CSS = r"""
:root { --paper:#f5ecd8; --ink:#2d241b; --muted:#6b5945; --red:#7d2e22; --rule:#b9a47f; }
* { box-sizing:border-box; }
html { background:var(--paper); color:var(--ink); scroll-padding-top:3.6rem; -webkit-text-size-adjust:100%; }
body { margin:0; font-family:"EB Garamond", Georgia, "Times New Roman", serif; font-size:20px; line-height:1.62; overflow-wrap:break-word;
 background-image:radial-gradient(ellipse at top, #faf3e3 0%, #f5ecd8 55%, #efe3c9 100%); background-attachment:fixed; }
.book { width:100%; max-width:calc(38em + 2.4rem); margin:0 auto; padding:0 1.2rem 4rem; }
a { color:var(--red); text-decoration-thickness:1px; text-underline-offset:.16em; }
a:hover { color:#a13f2b; }
a:focus-visible { outline:2px solid var(--red); outline-offset:3px; }
.topbar { position:sticky; top:0; z-index:20; background:rgba(245,236,216,.96); border-bottom:1px solid var(--rule); backdrop-filter:blur(6px); }
.topbar-inner { max-width:calc(38em + 2.4rem); margin:auto; padding:.45rem 1.2rem; display:flex; align-items:center; justify-content:space-between; gap:.7rem; font-size:16px; }
.brand { color:var(--ink); text-decoration:none; font-variant:small-caps; letter-spacing:.08em; font-size:1.05rem; white-space:nowrap; }
.topbar nav { display:flex; gap:.35rem; align-items:center; }
.topbar nav a { text-decoration:none; padding:.2rem .6rem; border:1px solid transparent; }
.topbar nav a.contents-button { border-color:var(--red); background:var(--red); color:#fbf3e1; border-radius:2px; font-variant:small-caps; letter-spacing:.04em; }
.title-page { margin:2rem 0 3rem; padding:3.2rem 1.8rem 2rem; text-align:center; border:3px double var(--ink); outline:1px solid var(--rule); outline-offset:-10px; background:rgba(255,250,235,.35); }
.eyebrow { font-variant:small-caps; letter-spacing:.22em; color:var(--red); margin:0 0 1.6rem; font-size:.95rem; }
h1 { font-size:clamp(2.6rem, 9vw, 4.8rem); line-height:.98; letter-spacing:.045em; margin:0 0 1.4rem; font-weight:500; }
.subtitle { font-size:1.45rem; line-height:1.35; font-style:italic; max-width:25em; margin:0 auto 1.5rem; }
.ornament { color:var(--red); text-align:center; letter-spacing:.45em; margin:1.4rem 0; font-size:1.15rem; }
.author { font-size:1.2rem; margin:0; font-variant:small-caps; letter-spacing:.06em; }
.dedication { margin:2.4rem auto 0; border-top:1px solid var(--rule); padding-top:1.8rem; font-size:.92rem; line-height:1.55; }
.dedication h2 { font-size:1.12rem; font-variant:small-caps; letter-spacing:.08em; line-height:1.35; margin:0 0 1.2rem; color:var(--red); font-weight:600; }
.title-links { display:flex; flex-wrap:wrap; justify-content:center; gap:.6rem 1.5rem; margin-top:1.8rem; }
h2 { font-size:1.85rem; line-height:1.22; font-weight:500; }
h3 { font-size:1.28rem; line-height:1.35; margin:2rem 0 .7rem; color:var(--red); font-weight:600; }
h4,h5,h6 { font-size:1.08rem; line-height:1.4; margin:1.5rem 0 .5rem; font-style:italic; }
p { margin:0 0 1.05rem; }
ul,ol { padding-left:1.5rem; margin:0 0 1.1rem; }
li { margin:.35rem 0; }
strong { font-weight:600; }
hr { border:0; text-align:center; margin:1.8rem 0; height:1px; background:linear-gradient(to right,transparent,var(--rule),transparent); }
blockquote { margin:1.4rem 0; padding:.2rem 0 .2rem 1.2rem; border-left:2px solid var(--rule); font-style:italic; }
code { font-size:.85em; overflow-wrap:anywhere; }
.toc { padding:1rem 0 2rem; }
.toc > h2 { text-align:center; font-variant:small-caps; font-size:2.3rem; letter-spacing:.1em; margin:.5rem 0 1.5rem; }
.toc ol { list-style:none; padding:0; margin:0; }
.toc li { margin:0; border-bottom:1px dotted var(--rule); }
.toc a { display:block; padding:.48rem .15rem; color:var(--ink); text-decoration:none; line-height:1.35; }
.toc a:hover { color:var(--red); text-decoration:underline; }
.toc-part { margin-top:1.8rem; border-bottom:1px solid var(--ink) !important; }
.toc .toc-part > a { color:var(--red); font-size:1.2rem; font-weight:600; font-variant:small-caps; letter-spacing:.03em; }
.toc .toc-part ol { margin:0; }
.toc .toc-part li a { padding-left:.8rem; }
.toc .toc-part { border-bottom:0 !important; }
.toc-num { display:inline-block; min-width:2.4em; color:var(--muted); font-variant-numeric:oldstyle-nums; }
.part-opening { text-align:center; padding:4rem 0 1rem; border-top:3px double var(--ink); margin-top:3.5rem; }
.part-opening .eyebrow { margin-bottom:.7rem; font-size:1.1rem; }
.part-opening h2 { font-size:2.4rem; margin:0; font-variant:small-caps; }
.chapter { padding-top:3rem; }
.chapter-head { text-align:center; margin:0 0 2rem; }
.chapter-head .eyebrow { margin-bottom:.6rem; }
.chapter-head h2 { margin:0; font-variant:small-caps; letter-spacing:.025em; }
.chapter-head::after { content:"❦"; display:block; color:var(--red); margin-top:1rem; font-size:1.1rem; }
.chapter-body > p:first-of-type::first-letter { font-size:2.5em; line-height:.85; float:left; padding:.08em .12em 0 0; color:var(--red); font-weight:500; }
.chapter-body > h3:first-child + p::first-letter { font-size:2.5em; line-height:.85; float:left; padding:.08em .12em 0 0; color:var(--red); }
.chapter-nav { display:flex; justify-content:space-between; align-items:center; gap:1rem; flex-wrap:wrap; margin:2.4rem 0 0; padding:1rem 0; border-top:1px solid var(--rule); border-bottom:1px solid var(--rule); font-size:.88rem; font-variant:small-caps; letter-spacing:.04em; }
.table-wrap { width:100%; overflow-x:auto; margin:1.5rem 0; }
table { border-collapse:collapse; width:100%; font-size:.82rem; line-height:1.4; }
th,td { border-bottom:1px solid var(--rule); padding:.55rem .5rem; text-align:left; vertical-align:top; }
th { border-top:2px solid var(--ink); border-bottom:2px solid var(--ink); color:var(--red); }
footer { text-align:center; margin-top:3rem; color:var(--muted); font-size:.9rem; }
@media (max-width:600px) {
 body { font-size:18px; line-height:1.55; }
 .book { padding:0 .9rem 3rem; }
 .topbar-inner { padding:.4rem .7rem; font-size:15px; }
 .brand { display:none; }
 .topbar nav { width:100%; justify-content:space-between; }
 .topbar nav a { padding:.3rem .55rem; }
 .title-page { margin-top:1rem; padding:2.2rem 1rem 1.4rem; }
 h1 { font-size:2.8rem; }
 .subtitle { font-size:1.2rem; }
 h2 { font-size:1.55rem; }
 .part-opening h2 { font-size:1.9rem; }
 .part-opening { padding-top:2.5rem; }
 .chapter { padding-top:2.2rem; }
 ul,ol { padding-left:1.25rem; }
}
@media print {
 .topbar,.chapter-nav,.title-links { display:none; }
 html,body { background:#fff; color:#000; }
 .book { max-width:none; padding:0; }
 .chapter,.part-opening,.toc { break-before:page; }
 a { color:inherit; text-decoration:none; }
}
"""

def render_many(chunks):
    if shutil.which("pandoc"):
        combined = "\n\n".join(
            f"NLSPLITMARKER{i}END\n\n{chunk}" for i, chunk in enumerate(chunks)
        )
        out = subprocess.run(
            ["pandoc", "-f", "markdown-tex_math_dollars-implicit_figures-auto_identifiers",
             "-t", "html5", "--wrap=none"],
            input=combined, text=True, capture_output=True, check=True
        ).stdout
        pieces = re.split(r"<p>NLSPLITMARKER\d+END</p>", out)
        if len(pieces) != len(chunks) + 1:
            raise RuntimeError("Pandoc split markers did not match input sections")
        results = pieces[1:]
    else:
        import markdown
        results = [markdown.markdown(c, extensions=["extra", "sane_lists"]) for c in chunks]
    return [
        re.sub(r"<table>.*?</table>", lambda m: '<div class="table-wrap">' + m.group(0) + "</div>", r, flags=re.S).strip()
        for r in results
    ]

def inline(text):
    s = html.escape(text.strip())
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    return s

def plain(text):
    return re.sub(r"[*_]", "", text).strip()

def display(text):
    """Convert all-capital headings into readable small-cap-style text."""
    text = plain(text).rstrip(".")
    letters = [c for c in text if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > .8:
        small = {"a","an","and","as","at","by","for","from","in","into","of","on","or","the","to","with"}
        words = text.lower().split()
        out = []
        for i, w in enumerate(words):
            if i and w in small:
                out.append(w)
            else:
                out.append(re.sub(r"(^|[-—])([\'\"]?)([a-z])", lambda m: m.group(1) + m.group(2) + m.group(3).upper(), w))
        text = " ".join(out)
        text = re.sub(r"\b(God|Scripture|Christ|Christian|Saviour|Aristotle)\b", lambda m: m.group(0), text, flags=re.I)
    return text

def take_headings(text):
    lines = text.strip().splitlines()
    headings = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        m = re.match(r"^(#{1,2})\s+(.+)$", line)
        if m:
            headings.append(m.group(2).strip())
            i += 1
            continue
        break
    return headings, "\n".join(lines[i:]).strip()

def page(title, body, toc_href="#contents", lexicon_href="lexicon.html"):
    home = "#title-page" if toc_href == "#contents" else "index.html#title-page"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="The New Leviathan, by Thomas Hobbes of Malmesbury · 4 of Disks: on organization and government after the rise of artificial intelligence.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400..700;1,400..700&amp;display=swap">
<style>{CSS}</style>
</head>
<body>
<header class="topbar"><div class="topbar-inner">
<a class="brand" href="{home}">The New Leviathan</a>
<nav aria-label="Book navigation">
<a class="contents-button" href="{toc_href}">Contents</a>
<a href="{lexicon_href}">Lexicon</a>
<a href="{REPO}">GitHub Repository</a>
</nav>
</div></header>
<main class="book">
{body}
<footer><div class="ornament">❦</div><p><a href="{toc_href}">Back to Contents</a> · <a href="{lexicon_href}">Lexicon</a> · <a href="{REPO}">Source Repository</a></p></footer>
</main>
</body>
</html>
"""

def main():
    DOCS.mkdir(exist_ok=True)
    front = (ROOT / "text/00-dedication-and-introduction.md").read_text(encoding="utf-8")
    ded_md, intro_md = re.split(r"(?m)^# THE INTRODUCTION\s*$", front, maxsplit=1)
    ded_title, ded_body = take_headings(ded_md)
    ded_body = re.sub(r"(?:\s*---\s*)+$", "", ded_body)

    sections = [{"id": "introduction", "part": 0, "number": "", "title": "The Introduction", "body": intro_md.strip()}]
    for rel, meta in TARGETS.items():
        if rel == "text/00-dedication-and-introduction.md":
            continue
        text = (ROOT / rel).read_text(encoding="utf-8")
        headings, body = take_headings(text)
        part = meta["part"]
        if rel == "text/99-review-and-conclusion.md":
            sections.append({"id": "review-and-conclusion", "part": 5, "number": "",
                             "title": "A Review, and Conclusion",
                             "subtitle": headings[1] if len(headings) > 1 else "", "body": body})
            continue
        idx = next(i for i, h in enumerate(headings) if h.upper().startswith("CHAPTER "))
        ch = headings[idx]
        m = re.match(r"CHAPTER\s+([IVXLCDM]+)\.?\s*(.*)", ch, flags=re.I)
        number, title = m.group(1), m.group(2).strip()
        if not title and idx + 1 < len(headings):
            title = headings[idx + 1]
        n = int(Path(rel).name[2:4])
        sections.append({"id": f"chapter-{n}", "part": part, "number": number,
                         "title": display(title), "body": body})

    rendered = render_many([ded_body] + [s["body"] for s in sections])
    dedication, bodies = rendered[0], rendered[1:]

    toc = ['<nav class="toc" id="contents" aria-labelledby="contents-heading">',
           '<h2 id="contents-heading">The Contents</h2>',
           '<div class="ornament">❦</div>', "<ol>",
           '<li><a href="#dedication">The Dedication</a></li>']
    count = 1
    current = None
    for s in sections:
        p = s["part"]
        if p != current:
            if current in PARTS:
                toc.append("</ol></li>")
            current = p
            if p in PARTS:
                num, name = PARTS[p]
                toc.append(f'<li class="toc-part"><a href="#part-{p}">{num}. {html.escape(name)}</a><ol>')
                count += 1
        label = html.escape(s["title"])
        if s["number"]:
            label = f'{html.escape(s["number"])}. {label}'
        toc.append(f'<li><a href="#{s["id"]}">{label}</a></li>')
        count += 1
    if current in PARTS:
        toc.append("</ol></li>")
    toc.append('<li><a href="lexicon.html">Lexicon</a></li></ol></nav>')

    out = [f"""<section class="title-page" id="title-page">
<p class="eyebrow">A Discourse of Civill Government</p>
<h1>THE NEW LEVIATHAN</h1>
<p class="subtitle">Or, The Matter, Forme, and Power of a Common-wealth Ecclesiasticall, Civill, and Artificiall — After the Rise of Engines of Reckoning</p>
<div class="ornament">❦</div>
<p class="author">by Thomas Hobbes of Malmesbury · 4 of Disks</p>
<section class="dedication" id="dedication">
<h2>{html.escape(display(ded_title[0]))}</h2>
{dedication}
</section>
<div class="title-links"><a href="#contents">Table of Contents</a><a href="#introduction">Begin Reading</a><a href="lexicon.html">Lexicon</a><a href="{REPO}">Repository</a></div>
</section>""", "\n".join(toc)]

    current = None
    for i, (s, body) in enumerate(zip(sections, bodies)):
        if s["part"] in PARTS and s["part"] != current:
            num, name = PARTS[s["part"]]
            out.append(f'<div class="part-opening" id="part-{s["part"]}"><p class="eyebrow">{num}</p><h2>{html.escape(name)}</h2></div>')
        current = s["part"]
        eyebrow = f'<p class="eyebrow">Chapter {html.escape(s["number"])}</p>' if s["number"] else ""
        subtitle = f'<p class="subtitle" style="margin-top:.7rem">{html.escape(s["subtitle"])}</p>' if s.get("subtitle") else ""
        nxt = ""
        if i + 1 < len(sections):
            ns = sections[i + 1]
            nlabel = f'Chapter {ns["number"]}' if ns["number"] else ns["title"]
            nxt = f'<a href="#{ns["id"]}">{html.escape(nlabel)} →</a>'
        else:
            nxt = '<a href="#title-page">Title Page ↑</a>'
        out.append(f"""<article class="chapter" id="{s["id"]}">
<header class="chapter-head">{eyebrow}<h2>{html.escape(s["title"])}</h2>{subtitle}</header>
<div class="chapter-body">
{body}
</div>
<nav class="chapter-nav" aria-label="After {html.escape(s["title"])}"><a href="#contents">↑ Back to Contents</a>{nxt}</nav>
</article>""")

    (DOCS / "index.html").write_text(page("The New Leviathan — Thomas Hobbes of Malmesbury", "\n".join(out)), encoding="utf-8")
    lex = (ROOT / "LEXICON.md").read_text(encoding="utf-8")
    lex_html = render_many([lex])[0]
    (DOCS / "lexicon.html").write_text(
        page("Lexicon — The New Leviathan", '<article class="chapter" id="lexicon">' + lex_html + '</article>',
             toc_href="index.html#contents", lexicon_href="lexicon.html"),
        encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built docs/index.html and docs/lexicon.html; {count} book TOC entries ({count + 1} including Lexicon).")

if __name__ == "__main__":
    main()
