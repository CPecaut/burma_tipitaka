#!/usr/bin/env python3
"""Build prototype-hires/review-data.js for the line-by-line manual review tool.

For each processed page (0071, 0087, 0109) emits, per physical line:
  - geometry on the scan (from linegeom-*.json)
  - the canonical text the current fit assigns to that line (sliced from the
    flat Burmese-block char stream reconstructed from sentences-*.json)
  - the sentences overlapping the line (pn / roman / english / certainty)
  - KPDL concordance anchors (correlation/kpdl-concordance.json) resolved to
    the line the current fit puts them on, so fit-vs-stone discrepancies are
    visible in place.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'prototype-hires', 'review-data.js')
PAGES = ['0071', '0087', '0109']

def flt(t):
    return ''.join(c for c in t if 'က' <= c <= '႟')

def load(page):
    with open(os.path.join(HERE, f'sentences-{page}.json')) as f: sents = json.load(f)
    with open(os.path.join(HERE, f'linespan-{page}.json')) as f: spans = json.load(f)
    with open(os.path.join(HERE, f'linegeom-{page}.json')) as f: geom = json.load(f)
    return sents, spans, geom

def page_meta(page):
    t = open(os.path.join(ROOT, 'prototype-hires', f'data-{page}.js')).read()
    j = json.loads(t[t.index('=', t.index(page)) + 1:].rstrip().rstrip(';'))
    return j['imgw'], j['imgh'], j.get('printed', ''), j.get('volume', '')

conc = json.load(open(os.path.join(ROOT, 'correlation', 'kpdl-concordance.json')))

out = {}
for page in PAGES:
    sents, spans, geom = load(page)
    imgw, imgh, printed, volume = page_meta(page)

    base = sents[0]['flat0']
    flat = ''.join(flt(s['my']) for s in sents)
    end = base + len(flat)

    def line_of(f):
        for sp in spans:
            if sp['flat0'] <= f < sp['flat1']:
                return sp['line']
        return None

    span_by_line = {sp['line']: sp for sp in spans}
    lines = []
    for g in geom:
        n = g['n']
        rec = {'n': n, 'x': g['x'], 'y': g['y'], 'w': g['w'], 'h': g['h'],
               'my': None, 'sents': [], 'anchors': []}
        sp = span_by_line.get(n)
        if sp:
            f0, f1 = sp['flat0'], sp['flat1']
            rec['my'] = flat[max(0, f0 - base):max(0, f1 - base)]
            for s in sents:
                if s['flat0'] < f1 and s['flat1'] > f0:
                    rec['sents'].append({
                        'pn': s.get('pn') or '', 'ro': s.get('ro') or '',
                        'en': s.get('en') or '', 'cert': s.get('cert') or ''})
        lines.append(rec)

    # resolve concordance anchors to current-fit lines
    for a in conc.get(page, {}).get('anchors', []):
        m = a['match']; hit = None
        if m['type'] == 'header':
            key = flt(m['my'])
            for s in sents:
                if flt(s['my']).startswith(key[:12]):
                    hit = s; break
        elif m['type'] == 'pn':
            for s in sents:
                if s.get('pn') == m['pn']:
                    hit = s; break
        fitline = line_of(hit['flat0']) if hit else None
        entry = {'label': a['label'], 'face': a['face'], 'stone': a['stone_line'],
                 'cs': a['cs_page'], 'fit': fitline,
                 'prov': bool(a.get('provisional'))}
        tgt = fitline if fitline else 1
        for rec in lines:
            if rec['n'] == tgt:
                rec['anchors'].append(entry)
    out[page] = {'page': page, 'printed': printed, 'volume': volume,
                 'img': f'page-{page}.jpg', 'imgw': imgw, 'imgh': imgh,
                 'face': conc.get(page, {}).get('face', '?'), 'lines': lines}

with open(OUT, 'w') as f:
    f.write('window.REVIEW=' + json.dumps(out, ensure_ascii=False) + ';\n')
print('wrote', OUT, 'pages:', {p: len(out[p]['lines']) for p in out})
