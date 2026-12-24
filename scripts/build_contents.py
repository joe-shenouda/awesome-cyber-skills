#!/usr/bin/env python3
"""Regenerate the README.md "## Contents" block.

Usage:
    python scripts/build_contents.py          # rewrite the Contents block in README.md
    python scripts/build_contents.py --check  # exit 1 if the Contents block is out of date

Design notes
------------
awesome-lint requires the section under "## Contents" to contain exactly one
markdown list whose items match every following H2 heading (10 domains +
Roadmap + Contributors) in order, with link text equal to the heading text.
The colored shields.io badges therefore live inside those list items, with the
heading text as the image alt text. The per-domain previews use <details> with
raw HTML <ul> lists so they are not counted as extra ToC lists.
"""
import html
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")
START = "<!-- CONTENTS:START -->"
END = "<!-- CONTENTS:END -->"

# H2 sections that awesome-lint does not expect in the Contents list.
DENY_TOC = {"contributing", "footnotes", "related lists"}
META_SECTIONS = {"roadmap": "next steps", "contributors": "thanks"}

# Distinct color + emoji per content domain (by position in the list).
COLORS = {1: "2563eb", 2: "7c3aed", 3: "0f766e", 4: "0ea5e9", 5: "db2777", 6: "059669", 7: "ea580c", 8: "b45309", 9: "b91c1c", 10: "4338ca", 11: "9333ea"}
EMOJI = {1: "🕸️", 2: "🔐", 3: "🪪", 4: "☁️", 5: "📱", 6: "🌐", 7: "⚙️", 8: "🔌", 9: "🚩", 10: "🛡️", 11: "🤖"}
FALLBACK_COLORS = ["2563eb", "7c3aed", "0f766e", "0ea5e9", "db2777"]
FALLBACK_EMOJI = "📌"
META_COLOR = "57606a"

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
ENTRY_RE = re.compile(r"^\s*[-*+]\s+\[([^\]]+)\]\((https?://[^)\s]+)\)\s*(?:[-–—:]\s*)?(.*)$")


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def github_slug(title):
    return re.sub(r"[^\w\- ]", "", title.strip().lower(), flags=re.UNICODE).replace(" ", "-")


def escape_badge(text):
    text = text.replace("-", "--").replace("_", "__")
    return urllib.parse.quote(text, safe="")


def badge_url(label, message, color):
    return "https://img.shields.io/badge/%s-%s-%s?style=flat-square" % (
        escape_badge(label), escape_badge(message), color)


def lab_label(n):
    return "1 lab" if n == 1 else "%d labs" % n


def parse_sections(lines):
    """Return every H2 after Contents with its entries, in document order."""
    contents_idx = None
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m and len(m.group(1)) == 2 and normalize(m.group(2)) == "contents":
            contents_idx = i
            break
    if contents_idx is None:
        raise SystemExit("README.md has no '## Contents' section")
    sections = []
    cur = None
    for i in range(contents_idx + 1, len(lines)):
        m = HEADING_RE.match(lines[i])
        if m and len(m.group(1)) == 2:
            cur = {"title": m.group(2).strip(), "slug": github_slug(m.group(2)), "entries": []}
            sections.append(cur)
            continue
        if cur is None:
            continue
        e = ENTRY_RE.match(lines[i])
        if e:
            cur["entries"].append({"name": e.group(1).strip(), "url": e.group(2).strip()})
    return contents_idx, sections


def build_block(sections):
    toc = [s for s in sections if normalize(s["title"]) not in DENY_TOC]
    domains = [s for s in toc if s["entries"]]
    total = sum(len(s["entries"]) for s in domains)

    toc_lines = []
    details_blocks = []
    num = 0
    for s in toc:
        title, slug, entries = s["title"], s["slug"], s["entries"]
        key = normalize(title)
        if entries:
            num += 1
            color = COLORS.get(num, FALLBACK_COLORS[(num - 1) % len(FALLBACK_COLORS)])
            emoji = EMOJI.get(num, FALLBACK_EMOJI)
            url = badge_url("%d · %s" % (num, title), lab_label(len(entries)), color)
            toc_lines.append("- [![%s](%s)](#%s)" % (title, url, slug))
            lines = [
                "<details>",
                "<summary>%s <b>%d. %s</b> — %s</summary>" % (emoji, num, title, lab_label(len(entries))),
                "<ul>",
            ]
            for e in entries:
                lines.append('<li><a href="%s">%s</a></li>' % (html.escape(e["url"], quote=True), html.escape(e["name"])))
            lines += ["</ul>", "</details>"]
            details_blocks.append("\n".join(lines))
        else:
            msg = META_SECTIONS.get(key, "link")
            url = badge_url(title, msg, META_COLOR)
            toc_lines.append("- [![%s](%s)](#%s)" % (title, url, slug))

    intro = "**%d domains · %s.** Click a colored badge to jump to a section, or expand a domain to preview its entries." % (
        len(domains), lab_label(total))
    parts = [START, intro, "", "\n".join(toc_lines), ""]
    parts.extend(block + "\n" for block in details_blocks)
    parts.append(END)
    return "\n".join(parts)


def replace_contents(text, block):
    if START in text and END in text:
        return re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _m: block, text, flags=re.S)
    m = re.search(r"(^## Contents[ \t]*\n)(.*?)(?=^## )", text, flags=re.S | re.M)
    if not m:
        raise SystemExit("README.md has no '## Contents' section followed by another section")
    return text[:m.start(2)] + "\n" + block + "\n\n" + text[m.end(2):]


def heading_slugs(text):
    seen, slugs = {}, set()
    for line in text.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if not m:
            continue
        slug = github_slug(m.group(2))
        if slug in seen:
            seen[slug] += 1
            slug = "%s-%d" % (slug, seen[slug])
        else:
            seen[slug] = 0
        slugs.add(slug)
    return slugs


def main():
    check = "--check" in sys.argv
    text = open(README, encoding="utf-8").read()
    lines = text.splitlines()
    _, sections = parse_sections(lines)
    before = [(s["title"], len(s["entries"])) for s in sections]
    block = build_block(sections)
    new_text = replace_contents(text, block)

    # Validate: round-trip parse must match, anchors must exist, one list only.
    _, new_sections = parse_sections(new_text.splitlines())
    after = [(s["title"], len(s["entries"])) for s in new_sections]
    if before != after:
        print("ERROR: regenerated Contents changed the parsed README structure; aborting", file=sys.stderr)
        sys.exit(1)
    slugs = heading_slugs(new_text)
    toc = [s for s in sections if normalize(s["title"]) not in DENY_TOC]
    missing = [s["slug"] for s in toc if s["slug"] not in slugs]
    if missing:
        print("ERROR: anchors without a matching heading:", missing, file=sys.stderr)
        sys.exit(1)
    list_lines = [l for l in block.splitlines() if l.startswith("- ")]
    if len(list_lines) != len(toc):
        print("ERROR: expected %d ToC list items, got %d" % (len(toc), len(list_lines)), file=sys.stderr)
        sys.exit(1)
    if any(l.startswith("- ") for l in block.splitlines() if l not in list_lines and not l.startswith("<")):
        print("ERROR: unexpected markdown list item in Contents block", file=sys.stderr)
        sys.exit(1)

    domains = [s for s in toc if s["entries"]]
    total = sum(len(s["entries"]) for s in domains)
    if check:
        if new_text != text:
            print("README.md Contents is out of date — run: python scripts/build_contents.py", file=sys.stderr)
            sys.exit(1)
        print("README.md Contents is up to date: %d domains, %d labs, %d links" % (len(domains), total, len(toc)))
        return
    if new_text == text:
        print("README.md Contents already up to date")
        return
    open(README, "w", encoding="utf-8", newline="\n").write(new_text)
    print("README.md Contents rebuilt: %d domains, %d labs, %d links" % (len(domains), total, len(toc)))
    num = 0
    for s in toc:
        if s["entries"]:
            num += 1
            print("  %2d. %-52s %3d" % (num, s["title"], len(s["entries"])))


if __name__ == "__main__":
    main()
