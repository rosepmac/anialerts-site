#!/usr/bin/env python3
"""Make one small page per published card, at c/<slug>/, so each card has its own link.

Run from anywhere after adding or editing a batch, then commit the c/ folder and batches/:
    python3 build_cards.py
A card with no "slug" gets one here, from its first ANI ID (588125, then 588125-2 if taken).
Never change or remove a slug once published: it is the card's public link.
"""
import json, pathlib, shutil
from datetime import date
from html import escape as e
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent
SITE = 'https://www.anialerts.com/'
PAGE = '''<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8">
<title>{headline} | ANI Alerts</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{changed}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="ANI Alerts"><meta property="og:url" content="{url}">
<meta property="og:title" content="{headline}"><meta property="og:description" content="{changed}">
<meta property="og:image" content="https://www.anialerts.com/preview.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="ANI Alerts: Government changes tracked and triaged">
<meta name="twitter:card" content="summary_large_image">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../card.css"></head><body>
<header><div class="w"><a href="../../"><b>ANI Alerts</b></a><nav><a href="../../about.html">About</a><a href="../../coverage.html">Coverage</a><a href="../../foi-weekly.html">FOI Weekly</a><a href="../../signup.html">Sign up for updates</a></nav></div></header>
<main class="w"><article><div class="h {css}"><div class="mono"><span>{where}<br>{level}</span><time datetime="{iso}">Detected<br>{day}</time></div><h1>{shown}</h1></div>
<div class="t"><p><strong>What changed:</strong> {changed}</p>{why}
<div class="f"><div><a href="{link}" target="_blank" rel="noopener">See the change</a>{page}<button id="s" class="pg" hidden>Share</button></div>{ref}</div>{keywords}</div></article>
<p class="beta">ANI Alerts is in beta. Change summaries should be checked via the See the change link.</p>
<p><a class="all" href="../../">See all changes</a></p>
<p class="fix">Spotted a mistake? Email <a href="mailto:rosepmackenzie@gmail.com">rosepmackenzie@gmail.com</a>.</p></main>
<script src="../../share.js"></script><script>{{const s=document.getElementById('s');s.hidden=false;s.onclick=()=>shareCard(s,document.querySelector('link[rel=canonical]').href,document.querySelector('meta[property="og:title"]').content)}}</script>
</body></html>
'''

def main():
    names = json.loads((ROOT / 'batches/index.json').read_text(encoding='utf-8'))
    batches = {n: json.loads((ROOT / f'batches/{n}.json').read_text(encoding='utf-8')) for n in names}
    batches = {n: b for n, b in batches.items() if not b.get('draft')}
    known = {k['name'] for k in json.loads((ROOT / 'keywords.json').read_text(encoding='utf-8'))}
    for n, b in batches.items():
        for c in b['cards']:
            bad = set(c.get('keywords', [])) - known
            if bad or not 2 <= len(c.get('keywords', [])) <= 5:
                raise SystemExit(f'{n}: {c["headline"]!r} ' + (f'has keywords not in keywords.json: {sorted(bad)}' if bad else 'needs two to five keywords'))
    slugs = [c['slug'] for b in batches.values() for c in b['cards'] if c.get('slug')]
    used = set(slugs)
    if len(used) != len(slugs):
        raise SystemExit('Two cards share a slug')
    pages = {}
    for name in sorted(batches):  # oldest first
        batch, added = batches[name], False
        for c in batch['cards']:
            if not c.get('slug'):
                base, n = str(c['ids'][0]), 2
                slug = base
                while slug in used:
                    slug, n = f'{base}-{n}', n + 1
                c['slug'], added = slug, True
                used.add(slug)
            cid = c['slug']
            if not cid.replace('-', '').isalnum():
                raise SystemExit(f'Bad slug {cid!r} in {name}')
            d = date.fromisoformat(c['date'])
            pages[cid] = PAGE.format(
                url=f'{SITE}c/{cid}/', headline=e(c['headline']), shown=e(c['headline'].replace('-', '\u2011')),
                changed=e(c['changed']), why=f'<p><strong>Why it matters:</strong> {e(c["why"])}</p>' if c.get('why') else '', css=c['level'][0], level=e(c['level']),
                where=e(c['source'] + (', ' + c['agency'] if c.get('agency') else '')),
                keywords='<p class="k">Keywords: ' + ', '.join(f'<a href="../../?k={quote(k)}">{e(k)}</a>' for k in c['keywords']) + '</p>',
                iso=e(c['date']), day=f'{d.day} {d:%b %Y}', link=e(c['link']),
                page=f'<a class="pg" href="{e(c["page"])}" target="_blank" rel="noopener">Go to page</a>' if c.get('page', '').startswith(('http://', 'https://')) else '',
                ref=f'<span class="mono">{e(c["ref"])}</span>' if c.get('ref') else '')
        if added:
            (ROOT / f'batches/{name}.json').write_text(json.dumps(batch, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    out = ROOT / 'c'
    shutil.rmtree(out, ignore_errors=True)
    for cid, html in pages.items():
        (out / cid).mkdir(parents=True)
        (out / cid / 'index.html').write_text(html, encoding='utf-8')
    print(f'{len(pages)} card pages, {sum(len(h.encode()) for h in pages.values()) // 1024} KB')

main()
