#!/usr/bin/env python3
"""Generate site/labs.json, site/llms.txt, and site/index.html from README.md."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
SITE_DIR = ROOT / "site"

HEADING_RE = re.compile(r"^##\s+(.*?)\s*$")
ENTRY_RE = re.compile(r"^\s*[-*+]\s+\[([^\]]+)\]\((https?://[^)\s]+)\)\s*-\s*(.+?)\s*$")
SKIP_SECTIONS = {"contents", "contributing", "footnotes", "roadmap", "contributors"}


def parse_readme(text: str) -> list[dict]:
    domains: list[dict] = []
    cur = None
    for line in text.splitlines():
        hm = HEADING_RE.match(line)
        if hm:
            title = hm.group(1).strip()
            if title.lower() in SKIP_SECTIONS:
                cur = None
            else:
                cur = {"domain": title, "labs": []}
                domains.append(cur)
            continue
        if cur is None:
            continue
        em = ENTRY_RE.match(line)
        if em:
            cur["labs"].append({
                "name": em.group(1).strip(),
                "url": em.group(2).strip(),
                "description": em.group(3).strip(),
                "domain": cur["domain"],
            })
    return [d for d in domains if d["labs"]]


def build_llms_txt(domains: list[dict]) -> str:
    total = sum(len(d["labs"]) for d in domains)
    lines = [
        "# Awesome Cyber Skills",
        "",
        f"> Curated index of {total} hands-on cybersecurity labs, vulnerable apps, and cyber ranges across {len(domains)} domains.",
        "> Source: https://github.com/joe-shenouda/awesome-cyber-skills",
        "",
    ]
    for d in domains:
        lines.append(f"## {d['domain']} ({len(d['labs'])})")
        for lab in d["labs"]:
            lines.append(f"- [{lab['name']}]({lab['url']}): {lab['description']}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-DYDFW7EL6L"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'G-DYDFW7EL6L');
  </script>
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Awesome Cyber Skills — Interactive Lab Finder</title>
  <meta name="description" content="Searchable directory of hands-on cybersecurity labs, vulnerable apps, and cyber ranges.">
  <style>
    :root { --bg:#0b1220; --card:#111c33; --border:#1e2d4d; --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); line-height:1.5; }
    header { padding:24px 20px; border-bottom:1px solid var(--border); background:#0d1526; }
    .wrap { max-width:1160px; margin:0 auto; }
    h1 { margin:0 0 6px; font-size:1.6rem; }
    .sub { margin:0 0 14px; color:var(--muted); }
    .controls { display:grid; grid-template-columns:2fr 1fr auto; gap:10px; margin:16px 0; }
    @media (max-width:720px) { .controls { grid-template-columns:1fr; } }
    input, select, a.btn { padding:9px 12px; border-radius:8px; border:1px solid var(--border); background:var(--card); color:var(--text); font-size:0.92rem; text-decoration:none; }
    a.btn:hover { border-color:var(--accent); color:var(--accent); }
    #count { color:var(--muted); font-size:0.88rem; margin:0 0 12px; }
    .grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:12px; padding-bottom:40px; }
    .card { background:var(--card); border:1px solid var(--border); border-radius:10px; padding:14px; display:flex; flex-direction:column; gap:6px; }
    .card a { color:var(--accent); font-weight:600; text-decoration:none; font-size:1rem; }
    .card a:hover { text-decoration:underline; }
    .tag { align-self:flex-start; font-size:0.74rem; padding:2px 8px; border-radius:999px; background:#0b1220; border:1px solid var(--border); color:var(--muted); }
    .desc { margin:0; font-size:0.88rem; color:var(--muted); }
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <h1>Awesome Cyber Skills — Lab Finder</h1>
      <p class="sub">Hands-on cybersecurity labs, vulnerable apps, and cyber ranges across every domain.</p>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <a class="btn" href="https://github.com/joe-shenouda/awesome-cyber-skills">GitHub</a>
        <a class="btn" href="./labs.json">labs.json</a>
        <a class="btn" href="./llms.txt">llms.txt</a>
      </div>
    </div>
  </header>
  <main class="wrap" style="padding:0 20px;">
    <div class="controls" role="search">
      <input id="q" type="search" placeholder="Search labs (e.g. prompt injection, Active Directory, DFIR, cloud)…" aria-label="Search labs">
      <select id="dom" aria-label="Filter by domain"><option value="">All Domains</option></select>
      <a class="btn" href="#" id="clearBtn">Reset</a>
    </div>
    <p id="count" aria-live="polite">Loading labs…</p>
    <div id="grid" class="grid"></div>
  </main>
  <script>
    let LABS = [];
    const el = (id) => document.getElementById(id);
    const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    function render() {
      const q = el('q').value.trim().toLowerCase();
      const d = el('dom').value;
      const list = LABS.filter((x) => (!d || x.domain === d) && (!q || (x.name + ' ' + x.description + ' ' + x.domain).toLowerCase().includes(q)));
      el('count').textContent = `Showing ${list.length} of ${LABS.length} labs.`;
      el('grid').innerHTML = list.map((x) => `
        <article class="card">
          <span class="tag">${esc(x.domain)}</span>
          <a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.name)}</a>
          <p class="desc">${esc(x.description)}</p>
        </article>`).join('');
    }
    fetch('./labs.json').then((r) => r.json()).then((data) => {
      LABS = data.labs || [];
      for (const d of (data.domains || [])) {
        const o = document.createElement('option');
        o.value = d.domain; o.textContent = `${d.domain} (${d.count})`;
        el('dom').appendChild(o);
      }
      render();
    });
    el('q').addEventListener('input', render);
    el('dom').addEventListener('change', render);
    el('clearBtn').addEventListener('click', (e) => { e.preventDefault(); el('q').value = ''; el('dom').value = ''; render(); });
  </script>
</body>
</html>
"""


def main() -> None:
    domains = parse_readme(README.read_text(encoding="utf-8"))
    all_labs = [lab for d in domains for lab in d["labs"]]
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "total_domains": len(domains),
        "total_labs": len(all_labs),
        "domains": [{"domain": d["domain"], "count": len(d["labs"])} for d in domains],
        "labs": all_labs,
    }
    (SITE_DIR / "labs.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (SITE_DIR / "llms.txt").write_text(build_llms_txt(domains), encoding="utf-8")
    (SITE_DIR / "index.html").write_text(HTML_TEMPLATE, encoding="utf-8")
    print(f"Built site/: {len(domains)} domains, {len(all_labs)} labs")


if __name__ == "__main__":
    main()
