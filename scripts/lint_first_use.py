#!/usr/bin/env python3
"""Audit LEXICON.md terms across New Leviathan in reading order:
1. Verify each term's first occurrence is in quotation marks (directly or inside a quoted modern phrase).
2. Flag egregious later quoted occurrences (>=12) that should prefer the workaround.
3. Scan for theatrical costume words and modern academic jargon slips.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from wordcount import TARGETS

# Common 1651 English words that also appear as modern AI terms in LEXICON.md
HOMONYM_1651 = {"token", "constitution", "reward", "monopoly", "attention"}

def parse_lexicon():
    path = os.path.join(ROOT, "LEXICON.md")
    terms = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.startswith("|") or "---" in line or "Modern Term" in line:
                continue
            parts = [p.strip() for p in line.split("|")]
            if len(parts) < 4:
                continue
            first_col = parts[2]
            quoted = re.findall(r'"([^"]+)"', first_col)
            if not quoted:
                quoted = [parts[1].split("/")[0].strip()]
            for q in quoted:
                q_clean = q.strip()
                if len(q_clean) >= 2:
                    terms.append((parts[1], q_clean, parts[3]))
    seen = set()
    out = []
    for label, q, work in terms:
        k = q.lower()
        if k not in seen:
            seen.add(k)
            out.append((label, q, work))
    return out

def inside_quotes(line, start, end):
    # Check if (start, end) lies inside any "..." or '...' span on this line
    for qchar in ('"', "'"):
        in_q = False
        for idx, ch in enumerate(line):
            if ch == qchar:
                if not in_q:
                    in_q = True
                    qstart = idx
                else:
                    if qstart < start and end <= idx:
                        return True
                    in_q = False
    return False

def main():
    files = list(TARGETS.keys())
    docs = []
    for rel in files:
        full = os.path.join(ROOT, rel)
        with open(full, "r", encoding="utf-8") as f:
            docs.append((rel, f.read()))

    terms = parse_lexicon()
    violations = []
    homonym_notes = []
    not_found = []
    over_quoted = []

    for label, term, workaround in terms:
        pat = re.compile(r'(?<![A-Za-z0-9])' + re.escape(term) + r'(?![A-Za-z0-9])', re.IGNORECASE)
        first_hit = None
        quoted_count = 0
        total_count = 0
        for rel, text in docs:
            for line_no, line in enumerate(text.splitlines(), 1):
                for m in pat.finditer(line):
                    total_count += 1
                    is_q = inside_quotes(line, m.start(), m.end())
                    if is_q:
                        quoted_count += 1
                    if first_hit is None:
                        ctx = line[max(0, m.start() - 35):min(len(line), m.end() + 35)]
                        first_hit = (rel, line_no, is_q, ctx)
        if first_hit is None:
            not_found.append((term, label))
        else:
            rel, line_no, is_q, ctx = first_hit
            if not is_q:
                if term.lower() in HOMONYM_1651:
                    homonym_notes.append((term, rel, line_no, ctx))
                else:
                    violations.append((term, rel, line_no, ctx, total_count))
            if quoted_count >= 12:
                over_quoted.append((term, quoted_count, total_count, workaround))

    print(f"LEXICON TERMS AUDITED: {len(terms)}")
    print(f"FIRST-USE UNQUOTED VIOLATIONS (non-homonym): {len(violations)}")
    for term, rel, line_no, ctx, tot in violations:
        print(f"  [UNQUOTED] {term!r} first in {rel}:{line_no} (total={tot}) -> ...{ctx}...")
    print(f"1651 HOMONYM FIRST-USES (ordinary 1651 English before modern tech sense): {len(homonym_notes)}")
    for term, rel, line_no, ctx in homonym_notes:
        print(f"  [HOMONYM] {term!r} in {rel}:{line_no} -> ...{ctx}...")
    print(f"NOT FOUND IN TEXT (synonym/unused variant in LEXICON): {len(not_found)}")
    for term, label in not_found:
        print(f"  [MISSING] {term!r} ({label})")
    print(f"HEAVILY RE-QUOTED (>=12 quoted uses): {len(over_quoted)}")
    for term, qc, tc, work in over_quoted:
        print(f"  [RE-QUOTED] {term!r}: {qc} quoted / {tc} total")

    costume_pat = re.compile(r'\b(thee|thou|thy|thine|forsooth|prithee|verily|methinks|hark|ye olde)\b', re.IGNORECASE)
    jargon_pat = re.compile(r'\b(epistemic|ontological|paradigm|hegemony|normative|intersectional|problematize|deconstruct|instantiate|heuristic|synergy|ecosystem)\b', re.IGNORECASE)

    costume_p4 = []
    costume_total = 0
    jargon_hits = []
    for rel, text in docs:
        for i, line in enumerate(text.splitlines(), 1):
            for m in costume_pat.finditer(line):
                costume_total += 1
                if "part4" in rel or "99-review" in rel:
                    costume_p4.append((rel, i, m.group(0), line.strip()[:120]))
            for m in jargon_pat.finditer(line):
                jargon_hits.append((rel, i, m.group(0), line.strip()[:120]))

    print(f"\nCOSTUME HITS TOTAL (mostly KJV Scripture & 1651 verbatim quotes): {costume_total}")
    print(f"COSTUME HITS IN PART IV / REVIEW: {len(costume_p4)}")
    for h in costume_p4:
        print(f"  [COSTUME-P4] {h[0]}:{h[1]} ({h[2]}) -> {h[3]}")
    print(f"ACADEMIC JARGON HITS: {len(jargon_hits)}")

if __name__ == "__main__":
    main()
