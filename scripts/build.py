#!/usr/bin/env python3
"""Turn the two report pages (saved from claude.ai) into the GitHub Pages site.

Usage: python3 -I scripts/build.py NFL_HTML COLLEGE_HTML
Writes nfl/index.html, college/index.html and index.html in the repo root.
"""
import html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACK = ('<a class="home-link" href="../" style="display:inline-block;color:#fff;'
        'opacity:.9;font-weight:600;text-decoration:none;margin-bottom:8px">'
        '&larr; All reports</a>')


def standalone(src: str) -> str:
    # claude.ai-only bits: the search hint and the export hook do nothing on GitHub Pages.
    src = re.sub(r'<meta name="claude:search"[^>]*>\s*', '', src)
    src = re.sub(r'addEventListener\("claude:export".*?\);\s*', '', src)
    if 'class="home-link"' not in src:
        src = src.replace('<header><div>', '<header><div>' + BACK, 1)
    return src


def summary(src: str):
    h1 = re.search(r'<h1>(.*?)</h1>', src, re.S)
    p = re.search(r'</h1>\s*<p>(.*?)</p>', src, re.S)
    strip = lambda m: html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else ''
    return strip(h1), strip(p)


INDEX = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Football reports</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#f4f6f2,#0c130e);--card:light-dark(#fff,#151f18);--ink:light-dark(#111a14,#e9efe9);--mute:light-dark(#56615a,#9fb0a4);--turf:#1c5d34;--hi:light-dark(#1c5d34,#7fd39b);--line:light-dark(#dde3dc,#26332a)}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Barlow,system-ui,sans-serif}}
header{{background:var(--turf);color:#fff;padding:28px max(4vw,16px) 22px;background-image:repeating-linear-gradient(90deg,transparent 0 calc(10% - 2px),rgba(255,255,255,.13) calc(10% - 2px) 10%)}}
header div,main{{max-width:900px;margin:auto}}
h1{{font:700 clamp(34px,6vw,52px)/1.05 "Barlow Condensed",sans-serif;margin:0}}
header p{{margin:6px 0 0;opacity:.92}}
main{{padding:20px max(4vw,16px) 40px;display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))}}
a.card{{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;color:inherit;text-decoration:none}}
a.card:hover,a.card:focus-visible{{border-color:var(--hi);outline:none}}
a.card b{{display:block;font:700 28px/1.1 "Barlow Condensed",sans-serif;color:var(--hi)}}
a.card span{{display:block;margin-top:6px;color:var(--mute);font-size:15px}}
a.card i{{display:block;margin-top:12px;font-style:normal;font-weight:600;color:var(--hi)}}
</style></head><body>
<header><div><h1>Football reports</h1><p>NFL and college matchups, refreshed each morning.</p></div></header>
<main>
<a class="card" href="nfl/"><b>{nfl_t}</b><span>{nfl_p}</span><i>Open NFL report &rarr;</i></a>
<a class="card" href="college/"><b>{col_t}</b><span>{col_p}</span><i>Open college report &rarr;</i></a>
</main>
</body></html>
"""


def main(nfl_path, college_path):
    pages = {}
    for name, path in (('nfl', nfl_path), ('college', college_path)):
        src = Path(path).read_text(encoding='utf-8')
        if '<header><div>' not in src or '</html>' not in src:
            sys.exit(f'{path} does not look like a full report page; nothing written')
        out = standalone(src)
        (ROOT / name).mkdir(exist_ok=True)
        (ROOT / name / 'index.html').write_text(out, encoding='utf-8')
        pages[name] = summary(out)
    e = html.escape
    (ROOT / 'index.html').write_text(INDEX.format(
        nfl_t=e(pages['nfl'][0]), nfl_p=e(pages['nfl'][1]),
        col_t=e(pages['college'][0]), col_p=e(pages['college'][1])), encoding='utf-8')
    print('built', {k: v[0] for k, v in pages.items()})


if __name__ == '__main__':
    main(*sys.argv[1:3])
