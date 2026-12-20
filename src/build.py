"""Builds the Word Wheel site files from src/. Run: python3 src/build.py"""
import json, pathlib
from PIL import Image, ImageDraw, ImageFont

VERSION = '1.0.0'
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'

levels = (SRC / 'levels.json').read_text()
json.loads(levels)  # check it parses
page = (SRC / 'template.html').read_text().replace('/*LEVELS*/', levels).replace('__VERSION__', VERSION)
(ROOT / 'index.html').write_text(page)

(ROOT / 'sw.js').write_text(f"""const CACHE = 'word-wheel-{VERSION}';
const FILES = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('word-wheel-') && k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); }});
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).then(r => {{ const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); return r; }})
    .catch(() => caches.match(e.request).then(r => r || caches.match('index.html'))));
}});
""")

(ROOT / 'manifest.webmanifest').write_text(json.dumps({
    'name': 'Word Wheel', 'short_name': 'Word Wheel', 'start_url': './', 'scope': './',
    'display': 'standalone', 'background_color': '#0f3d3c', 'theme_color': '#14504f',
    'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
              {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
              {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, indent=2) + '\n')

def icon(size):
    s = 4  # draw large, then shrink for smooth edges
    W = size * s
    im = Image.new('RGB', (W, W), '#14504f')
    d = ImageDraw.Draw(im)
    r = W * .34
    c = W / 2
    d.ellipse([c - r, c - r, c + r, c + r], fill='#fdf6e9')
    font = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', int(W * .13))
    import math
    letters = 'WORDS'
    pts = []
    for i, ch in enumerate(letters):
        a = -math.pi / 2 + i * 2 * math.pi / len(letters)
        x, y = c + r * .62 * math.cos(a), c + r * .62 * math.sin(a)
        pts.append((x, y))
    d.line([pts[0], pts[1], pts[2]], fill='#f08a5d', width=int(W * .035), joint='curve')
    for (x, y), ch in zip(pts, letters):
        d.text((x, y), ch, font=font, fill='#1d2b2b', anchor='mm')
    im.resize((size, size), Image.LANCZOS).save(ROOT / f'icon-{size}.png')

icon(192); icon(512)
print('Built Word Wheel', VERSION)
