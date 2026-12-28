#!/usr/bin/env python3
"""Concatenate all 49 sections of New Leviathan into NEW-LEVIATHAN.md with a Table of Contents."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from wordcount import TARGETS

def slugify(text):
    s = text.lower()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    return re.sub(r"\s+", "-", s.strip())

def main():
    toc = [
        "# NEW LEVIATHAN",
        "### Or, The Matter, Forme, and Power of a Common-wealth Ecclesiasticall, Civill, and Artificiall — After the Rise of Engines of Reckoning",
        "",
        "**Author:** Thomas Hobbes · 4 of Disks · Power  ",
        "**Commissioned by:** Drew Arrowood (28 December 2026)  ",
        "**Baseline:** Exact 49-section mirror of the 1651 *Leviathan* (212,331 body words).",
        "", "---", "", "## Table of Contents", "",
    ]
    part_titles = {
        0: "### Front Matter",
        1: "### Part I — Of Artificiall Man, and the Engines of Reckoning",
        2: "### Part II — Of the Post-Engine Common-wealth",
        3: "### Part III — Of the Aligned Common-wealth",
        4: "### Part IV — Of the Kingdome of Darknesse in the Age of Engines",
        5: "### Conclusion",
    }
    parts_seen = set()
    bodies = []
    total_words = 0
    for rel, meta in TARGETS.items():
        part = 5 if rel == "text/99-review-and-conclusion.md" else meta["part"]
        if part not in parts_seen:
            parts_seen.add(part)
            toc.extend(["", part_titles[part]])
        anchor = slugify(rel.replace("text/", "").replace(".md", ""))
        toc.append(f"- [{meta['label']}](#{anchor})")
        with open(os.path.join(ROOT, rel), "r", encoding="utf-8") as f:
            txt = f.read().strip()
        total_words += len(txt.split())
        bodies.append(f'<a id="{anchor}"></a>\n\n' + txt)
    toc.extend(["", f"*(Total body word count: **{total_words:,} words** vs. 1651 Leviathan baseline of **212,331 words** — **{total_words/212331*100:.1f}%**.)*", "", "---", ""])
    full = "\n".join(toc) + "\n\n---\n\n".join(bodies) + "\n"
    with open(os.path.join(ROOT, "NEW-LEVIATHAN.md"), "w", encoding="utf-8") as f:
        f.write(full)
    print(f"Wrote NEW-LEVIATHAN.md: {len(full):,} bytes, {total_words:,} body words")

if __name__ == "__main__":
    main()
