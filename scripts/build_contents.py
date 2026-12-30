#!/usr/bin/env python3
"""Regenerate the README.md "## Contents" block and its domain badges.

Usage:
    python scripts/build_contents.py          # rewrite the Contents block + site/img/*.svg
    python scripts/build_contents.py --check  # exit 1 if the Contents block or badges are out of date

Design notes
------------
Awesome-lint requires the section under "## Contents" to contain exactly one
markdown list whose items match every following H2 heading (11 domains +
Roadmap + Contributors) in order, with link text equal to the heading text.
The colored badges therefore live inside those list items, with the heading
text as the image alt text. The per-domain previews use <details> with raw
HTML <ul> lists so they are not counted as extra ToC lists.

Colors come from flat-square SVG badges generated here and committed under
site/img/ (served from shenouda.nl at
https://www.shenouda.nl/awesome-cyber-skills/lab-finder/img/). Self-hosting keeps
the README independent of shields.io, which intermittently times out and
leaves badges broken.
"""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")
IMG_DIR = os.path.join(ROOT, "site", "img")
BADGE_BASE = "https://www.shenouda.nl/awesome-cyber-skills/lab-finder/img/"
BADGE_VERSION = "20261231"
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
SHIELDS_HOST_RE = re.compile(r"img\.shields\.io")

# Header license badge: shields.io URL -> our own copy in site/img/.
LICENSE_SVG = "license-cc0.svg"
HEADER_LICENSE_OLD = "https://img.shields.io/badge/License-CC0%201.0-lightgrey.svg"

# Advance width in px of each character at Verdana 11px (measured from
# verdana.ttf). Digits and any character not listed default to 7px.
CHAR_WIDTH = {
    " ": 4, "\u00b7": 4, "&": 8, "(": 5, ")": 5, ",": 4, ".": 4, "-": 5,
    "a": 7, "b": 7, "c": 6, "d": 7, "e": 7, "f": 4, "g": 7, "h": 7, "i": 3,
    "j": 4, "k": 7, "l": 3, "m": 11, "n": 7, "o": 7, "p": 7, "q": 7, "r": 5,
    "s": 6, "t": 4, "u": 7, "v": 7, "w": 9, "x": 7, "y": 7, "z": 6,
    "A": 8, "B": 8, "C": 8, "D": 8, "E": 7, "F": 6, "G": 9, "H": 8, "I": 5,
    "J": 5, "K": 8, "L": 6, "M": 9, "N": 8, "O": 9, "P": 7, "Q": 9, "R": 8,
    "S": 8, "T": 7, "U": 8, "V": 8, "W": 11, "X": 8, "Y": 7, "Z": 8,
}


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def github_slug(title):
    return re.sub(r"[^\w\- ]", "", title.strip().lower(), flags=re.UNICODE).replace(" ", "-")


def text_px(text):
    """Width in px of text rendered at Verdana 11px."""
    return sum(CHAR_WIDTH.get(ch, 7) for ch in text)


def domain_badge_key(num, count):
    return "domain-%02d-%d.svg" % (num, count)


def domain_badge_src(num, count):
    return BADGE_BASE + domain_badge_key(num, count) + "?v=" + BADGE_VERSION


def meta_badge_key(slug):
    return "meta-%s.svg" % slug


def meta_badge_src(slug):
    return BADGE_BASE + meta_badge_key(slug) + "?v=" + BADGE_VERSION


def badge_svg(label, message, color, style="flat-square"):
    """Render a shields-style badge SVG (local file, no third-party service)."""
    lw = text_px(label) + 12
    mw = text_px(message) + 12
    total = lw + mw
    title = html.escape("%s: %s" % (label, message), quote=True)
    texts = (
        '<g fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11">'
        '<text x="%g" y="14" textLength="%d" lengthAdjust="spacingAndGlyphs">%s</text>'
        '<text x="%g" y="14" textLength="%d" lengthAdjust="spacingAndGlyphs">%s</text>'
        "</g>"
    ) % (
        lw / 2.0, text_px(label), html.escape(label, quote=False),
        lw + mw / 2.0, text_px(message), html.escape(message, quote=False),
    )
    head = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="20" role="img" aria-label="%s">'
        "<title>%s</title>"
    ) % (total, title, title)
    if style == "flat":
        return "".join([
            head,
            '<linearGradient id="s" x2="0" y2="100%">'
            '<stop offset="0" stop-color="#bbb" stop-opacity=".1"/>'
            '<stop offset="1" stop-opacity=".1"/></linearGradient>',
            '<clipPath id="r"><rect width="%d" height="20" rx="3" fill="#fff"/></clipPath>' % total,
            '<g clip-path="url(#r)">'
            '<rect width="%d" height="20" fill="#555"/>'
            '<rect x="%d" width="%d" height="20" fill="#%s"/>'
            '<rect width="%d" height="20" fill="url(#s)"/>'
            "</g>" % (lw, lw, mw, color, total),
            texts,
            "</svg>\n",
        ])
    return "".join([
        head,
        '<g shape-rendering="crispEdges">'
        '<rect width="%d" height="20" fill="#555"/>'
        '<rect x="%d" width="%d" height="20" fill="#%s"/>'
        "</g>" % (lw, lw, mw, color),
        texts,
        "</svg>\n",
    ])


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
            url = domain_badge_src(num, len(entries))
            toc_lines.append("- [![%s](%s)](#%s)" % (title, url, slug))
            emoji = EMOJI.get(num, FALLBACK_EMOJI)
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
            url = meta_badge_src(slug)
            toc_lines.append("- [![%s](%s)](#%s)" % (title, url, slug))

    intro = "**%d domains · %s.** Click a colored badge to jump to a section, or expand a domain to preview its entries." % (
        len(domains), lab_label(total))
    parts = [START, intro, "", "\n".join(toc_lines), ""]
    parts.extend(block + "\n" for block in details_blocks)
    parts.append(END)
    return "\n".join(parts)


def build_badges(sections):
    """Return {filename: svg} for every badge in site/img/."""
    toc = [s for s in sections if normalize(s["title"]) not in DENY_TOC]
    out = {}
    num = 0
    for s in toc:
        title, slug, entries = s["title"], s["slug"], s["entries"]
        if entries:
            num += 1
            color = COLORS.get(num, FALLBACK_COLORS[(num - 1) % len(FALLBACK_COLORS)])
            out[domain_badge_key(num, len(entries))] = badge_svg("%d · %s" % (num, title), lab_label(len(entries)), color)
        else:
            msg = META_SECTIONS.get(normalize(title), "link")
            out[meta_badge_key(slug)] = badge_svg(title, msg, META_COLOR)
    out[LICENSE_SVG] = badge_svg("License", "CC0 1.0", "9f9f9f", style="flat")
    return out


def fix_header_badge(text):
    """Point the header license badge at our own file in site/img/."""
    return text.replace(HEADER_LICENSE_OLD, BADGE_BASE + LICENSE_SVG)


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def _existing_badges():
    """Filenames of the generated *.svg badges currently in site/img/."""
    if not os.path.isdir(IMG_DIR):
        return []
    return sorted(f for f in os.listdir(IMG_DIR) if f.endswith(".svg"))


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
    new_text = replace_contents(fix_header_badge(text), block)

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
    if SHIELDS_HOST_RE.search(new_text):
        print("ERROR: README.md still references img.shields.io — replace it with a self-hosted badge in site/img/",
              file=sys.stderr)
        sys.exit(1)

    badges = build_badges(sections)
    outdated = sorted(name for name, svg in badges.items() if _read(os.path.join(IMG_DIR, name)) != svg)
    stale = sorted(set(_existing_badges()) - set(badges))

    domains = [s for s in toc if s["entries"]]
    total = sum(len(s["entries"]) for s in domains)
    if check:
        if new_text != text:
            print("README.md Contents is out of date — run: python scripts/build_contents.py", file=sys.stderr)
            sys.exit(1)
        if outdated or stale:
            print("site/img badges are out of date (%s) — run: python scripts/build_contents.py"
                  % ", ".join(outdated + stale), file=sys.stderr)
            sys.exit(1)
        print("README.md Contents is up to date: %d domains, %d labs, %d links, %d badges" % (
            len(domains), total, len(toc), len(badges)))
        return

    if new_text != text:
        open(README, "w", encoding="utf-8", newline="\n").write(new_text)
        print("README.md Contents rebuilt: %d domains, %d labs, %d links" % (len(domains), total, len(toc)))
        num = 0
        for s in toc:
            if s["entries"]:
                num += 1
                print("  %2d. %-52s %3d" % (num, s["title"], len(s["entries"])))
    else:
        print("README.md Contents already up to date")
    if outdated:
        os.makedirs(IMG_DIR, exist_ok=True)
        for name in outdated:
            open(os.path.join(IMG_DIR, name), "w", encoding="utf-8", newline="\n").write(badges[name])
        print("Badges written:", ", ".join(outdated))
    for name in stale:
        os.remove(os.path.join(IMG_DIR, name))
        print("Removed stale badge:", name)
    if not outdated and not stale:
        print("Badges already up to date:", len(badges), "files in site/img")


if __name__ == "__main__":
    main()
