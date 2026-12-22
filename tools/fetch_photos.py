#!/usr/bin/env python3
"""Fetch openly licensed photos for HPCA4U into photos/web/.

Runs in a GitHub Action (see .github/workflows/photos.yml), where the internet is open.
For every entry in tools/photos.json it looks for a photo, in this order:
  1. "met": a Metropolitan Museum object ID (kept only if the Met marks it public domain)
  2. "pin": exact Wikimedia Commons file names
  3. "cats": Commons categories
  4. "q": Commons searches
A Commons file is kept only if its licence is CC0, public domain, CC BY or CC BY-SA
(never NC, ND or "fair use"), it is a JPEG or PNG photo at least 700 px wide,
and its name has none of the "avoid" words. The best match is saved as
photos/web/<key>.jpg (up to 1280 px wide) with a 640 px copy in photos/sm/web/.

It also writes:
  photos/web/credits.js   window.H4U_PHOTOS = {...}  (read by the site, also offline)
  photos/web/credits.json the same data
  photos/web/review.html  every photo with its credit, for the teacher to check

A photo already saved is kept unless its entry changed or --refresh is given,
so the site does not change by itself from run to run.
"""
import json, re, sys, time, hashlib, io, html, pathlib, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAN = ROOT / 'tools' / 'photos.json'
OUT = ROOT / 'photos' / 'web'
SM = ROOT / 'photos' / 'sm' / 'web'
API = 'https://commons.wikimedia.org/w/api.php'
UA = 'HPCA4U-photo-fetch/1.0 (https://github.com/rajat-ed/h4u; educational site)'
OK_LIC = re.compile(r'^(cc0|cc[- ]zero|public domain|pd\b|pd-|cc[- ]by(-sa)?[- ]?[0-9.,]*( [a-z]{2,3})?$)', re.I)
BAD_LIC = re.compile(r'\b(nc|nd|non-?commercial|no ?deriv|fair use|copyrighted|all rights)\b', re.I)
BAD_NAME = re.compile(r'(logo|icon|diagram|drawing|illustration|cartoon|clipart|clip-art|map\b|chart|svg|nude|naked|stamp|poster|screenshot)', re.I)
REFRESH = '--refresh' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]

def get(url, tries=4, raw=False):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            return data if raw else json.loads(data.decode('utf-8'))
        except Exception as e:
            if k == tries - 1:
                print('   failed', url[:120], e)
                return None
            time.sleep(2 + 3 * k)

def api(**p):
    p.update(format='json', formatversion='2')
    time.sleep(0.4)  # be polite to the Commons servers
    return get(API + '?' + urllib.parse.urlencode(p)) or {}

def strip(s):
    s = re.sub(r'<[^>]+>', '', s or '')
    return html.unescape(re.sub(r'\s+', ' ', s)).strip()

def file_info(titles):
    """Commons metadata for up to 40 'File:' titles."""
    out = {}
    for i in range(0, len(titles), 40):
        d = api(action='query', titles='|'.join(titles[i:i + 40]), prop='imageinfo|categories', iiprop='url|size|mime|extmetadata', iiurlwidth=1280, cllimit='max')
        for pg in (d.get('query') or {}).get('pages', []):
            if pg.get('missing') or not pg.get('imageinfo'):
                continue
            ii = pg['imageinfo'][0]; em = ii.get('extmetadata') or {}
            v = lambda k: strip((em.get(k) or {}).get('value', ''))
            out[pg['title']] = dict(title=pg['title'], w=ii.get('width', 0), h=ii.get('height', 0), mime=ii.get('mime', ''),
                thumb=ii.get('thumburl') or ii.get('url'), page=ii.get('descriptionurl'), lic=v('LicenseShortName'), licurl=v('LicenseUrl'),
                artist=v('Artist') or v('Credit'), desc=v('ImageDescription')[:300], nonfree=v('NonFree'), restr=v('Restrictions'),
                cats=' '.join(c['title'] for c in pg.get('categories', [])))
    return out

def acceptable(f, avoid):
    if f['mime'] not in ('image/jpeg', 'image/png'): return 'not a photo file'
    if f['w'] < 700 or f['h'] < 400: return 'too small'
    if not (0.45 <= f['w'] / max(1, f['h']) <= 2.4): return 'odd shape'
    if f['nonfree'] and f['nonfree'].lower() not in ('false', '0', ''): return 'non-free'
    lic = f['lic']
    if not lic or BAD_LIC.search(lic) or not OK_LIC.search(lic.strip()): return 'licence ' + (lic or 'unknown')
    name = f['title'].lower()
    if BAD_NAME.search(name): return 'not a photo'
    if any(a.lower() in name for a in avoid): return 'avoided'
    return ''

def score(f, e, rank, source):
    text = (f['title'] + ' ' + f['desc'] + ' ' + f['cats']).lower()
    s = {'pin': 100, 'cat': 40, 'q': 20}[source] - rank * 1.5
    s += sum(12 for w in e.get('words', []) if w.lower() in text)
    s += min(f['w'], 3000) / 300
    if f['w'] >= f['h']: s += 4
    return s

def candidates(e):
    cands = []
    for i, p in enumerate(e.get('pin', [])):
        cands.append(('File:' + p.replace('_', ' '), 'pin', i))
    for c in e.get('cats', []):
        d = api(action='query', list='categorymembers', cmtitle='Category:' + c, cmtype='file', cmlimit=40)
        for i, m in enumerate((d.get('query') or {}).get('categorymembers', [])):
            cands.append((m['title'], 'cat', i))
    for q in e.get('q', []):
        d = api(action='query', list='search', srsearch=q + ' filetype:bitmap', srnamespace=6, srlimit=20)
        for i, m in enumerate((d.get('query') or {}).get('search', [])):
            cands.append((m['title'], 'q', i))
    seen, out = set(), []
    for t, src, i in cands:
        if t in seen: continue
        seen.add(t); out.append((t, src, i))
    return out

def save_jpeg(data, key):
    from PIL import Image, ImageOps
    im = Image.open(io.BytesIO(data)); im = ImageOps.exif_transpose(im).convert('RGB')
    if im.width > 1280: im.thumbnail((1280, 1280 * 4))
    OUT.mkdir(parents=True, exist_ok=True); SM.mkdir(parents=True, exist_ok=True)
    im.save(OUT / (key + '.jpg'), quality=84, optimize=True, progressive=True)
    s = im.copy(); s.thumbnail((640, 640 * 4)); s.save(SM / (key + '.jpg'), quality=80, optimize=True, progressive=True)
    return im.width, im.height

def met(e):
    o = get('https://collectionapi.metmuseum.org/public/collection/v1/objects/%d' % e['met'])
    if not o or not o.get('isPublicDomain') or not o.get('primaryImage'):
        print('   Met object not public domain or no image'); return None
    return dict(file=o.get('title', ''), page=o.get('objectURL'), author=e.get('by') or o.get('artistDisplayName') or o.get('culture') or 'The Metropolitan Museum of Art',
                lic='public domain (CC0)', licurl='https://www.metmuseum.org/about-the-met/policies-and-documents/open-access', source='The Metropolitan Museum of Art', url=o['primaryImage'])

def main():
    man = json.loads(MAN.read_text(encoding='utf-8'))
    old_path = OUT / 'credits.json'
    old = json.loads(old_path.read_text(encoding='utf-8')) if old_path.exists() else {}
    res = {}
    for e in man['photos']:
        key = e['key']; sig = hashlib.sha1(json.dumps(e, sort_keys=True).encode()).hexdigest()[:10]
        prev = old.get(key)
        if prev and prev.get('sig') == sig and (OUT / (key + '.jpg')).exists() and not REFRESH and (not ONLY or key not in ONLY):
            res[key] = prev; continue
        if ONLY and key not in ONLY:
            if prev: res[key] = prev
            continue
        print('*', key)
        rec = None
        if e.get('met'):
            m = met(e)
            if m:
                data = get(m.pop('url'), raw=True)
                if data:
                    w, h = save_jpeg(data, key); rec = dict(m, w=w, h=h)
        else:
            cands = candidates(e)
            info = file_info([c[0] for c in cands])
            ranked, why = [], []
            for t, src, i in cands:
                f = info.get(t)
                if not f: why.append((t, 'missing')); continue
                bad = acceptable(f, e.get('avoid', []))
                if bad: why.append((t, bad)); continue
                text = (f['title'] + ' ' + f['desc'] + ' ' + f['cats']).lower()
                if src == 'q' and e.get('words') and not any(w.lower() in text for w in e['words']): why.append((t, 'off topic')); continue
                ranked.append((score(f, e, i, src), f))
            ranked.sort(key=lambda x: -x[0])
            for sc, f in ranked[:4]:
                data = get(f['thumb'], raw=True)
                if not data: continue
                try: w, h = save_jpeg(data, key)
                except Exception as er: print('   bad image', er); continue
                rec = dict(file=f['title'][5:], page=f['page'], author=f['artist'][:160] or 'Unknown author', lic=f['lic'], licurl=f['licurl'],
                           source='Wikimedia Commons', w=w, h=h, alts=[x[1]['page'] for x in ranked[1:4] if x[1] is not f])
                break
            if not rec:
                print('   nothing usable;', '; '.join(f'{t[5:60]}: {b}' for t, b in why[:6]))
        if rec:
            rec.update(sig=sig, label=e['label'], alt=e['alt'], fb=e.get('fb'))
            res[key] = rec; print('   ->', rec['file'][:80], '|', rec['lic'])
        elif prev:
            res[key] = prev
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'credits.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    (OUT / 'credits.js').write_text('/* Written by tools/fetch_photos.py: openly licensed photos saved in photos/web/ */\nwindow.H4U_PHOTOS = ' + json.dumps(res, ensure_ascii=False) + ';\n', encoding='utf-8')
    rows = ''.join(f'<figure><img src="{k}.jpg" alt="{html.escape(r["alt"])}" loading="lazy"><figcaption><b>{html.escape(k)}</b> · {html.escape(r["label"])}<br>'
                   f'<a href="{html.escape(r.get("page") or "")}">{html.escape(r["file"][:90])}</a><br>{html.escape(r["author"][:120])} · {html.escape(r["lic"])}'
                   + (''.join(f'<br><a href="{html.escape(a)}">other choice</a>' for a in r.get('alts', [])) ) + '</figcaption></figure>' for k, r in sorted(res.items()))
    missing = [e['key'] for e in man['photos'] if e['key'] not in res]
    (OUT / 'review.html').write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>HPCA4U photos to check</title><style>body{{font:14px system-ui;margin:20px;background:#f6f3ec}}main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}}figure{{margin:0;background:#fff;padding:8px;border-radius:8px}}img{{width:100%;height:190px;object-fit:cover;border-radius:4px}}</style>'
        f'<h1>Photos to check ({len(res)})</h1><p>Check that each photo shows what its label says. To replace one, put the file name you want in "pin" for that key in tools/photos.json (or add the wrong file name to "avoid"), then run the action again.</p>'
        + (f'<p>No photo found yet for: {", ".join(missing)}</p>' if missing else '') + f'<main>{rows}</main>', encoding='utf-8')
    print(f'{len(res)} photos, {len(missing)} without a photo')

if __name__ == '__main__':
    main()
