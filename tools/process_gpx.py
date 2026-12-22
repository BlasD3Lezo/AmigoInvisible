#!/usr/bin/env python3
"""Calcula distancia, desnivel+ y dificultad (1-5) a partir de gpx/ruta-NN.gpx
y escribe routes.js, que es el que lee la app.

Uso (desde la carpeta del proyecto):   python3 -I tools/process_gpx.py
Si falta un GPX, esa ruta queda como [Pendiente]. El ajuste "tech" (0, 5 o 10 km-esfuerzo)
en tools/rutas.json sirve para subir la dificultad de rutas muy técnicas."""
import json, math, os, statistics, sys
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP = 30        # m: la altitud se remuestrea cada 30 m de recorrido
SMOOTH = 5       # ventana (muestras) de mediana + media contra el ruido
THRESH = 4.0     # m: cambios menores se ignoran (ruido del GPS)
CUTS = [25, 40, 58, 80]   # km-esfuerzo -> 1..5 estrellas


def local(tag):
    return tag.rsplit('}', 1)[-1]


def read_points(path):
    pts = []
    for _, el in ET.iterparse(path, events=('end',)):
        t = local(el.tag)
        if t in ('trkpt', 'rtept'):
            ele = None
            for ch in el:
                if local(ch.tag) == 'ele' and ch.text:
                    try:
                        ele = float(ch.text)
                    except ValueError:
                        pass
            pts.append((float(el.get('lat')), float(el.get('lon')), ele))
            el.clear()
    return pts


def hav(a, b):
    R = 6371008.8
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def resample(pts, step=STEP):
    """Altitud remuestreada cada `step` metros de recorrido (independiente de la densidad de puntos)."""
    d, e = [0.0], []
    for i, p in enumerate(pts):
        if i:
            d.append(d[-1] + hav(pts[i - 1], p))
    e = [p[2] for p in pts]
    out, j, x = [], 0, 0.0
    while x <= d[-1]:
        while j < len(d) - 2 and d[j + 1] < x:
            j += 1
        span = d[j + 1] - d[j]
        t = 0 if span == 0 else min(1, max(0, (x - d[j]) / span))
        out.append(e[j] + (e[j + 1] - e[j]) * t)
        x += step
    return out


def stats(pts):
    km = sum(hav(pts[i - 1], pts[i]) for i in range(1, len(pts))) / 1000
    gain = None
    if all(p[2] is not None for p in pts) and len(pts) > SMOOTH:
        out = resample(pts)
        h = SMOOTH // 2
        med = [statistics.median(out[max(0, i - h):i + h + 1]) for i in range(len(out))]
        sm = [sum(med[max(0, i - h):i + h + 1]) / len(med[max(0, i - h):i + h + 1]) for i in range(len(med))]
        gain, ref = 0.0, sm[0]
        for v in sm[1:]:
            if v - ref >= THRESH:
                gain += v - ref
                ref = v
            elif ref - v >= THRESH:
                ref = v
    return km, gain


def simplify(pts, eps=60.0):
    """Ramer-Douglas-Peucker (iterativo) sobre el track, eps en metros. Devuelve [[lat,lon],...]."""
    lat0 = math.radians(pts[0][0])
    xy = [(math.radians(p[1]) * math.cos(lat0) * 6371008.8, math.radians(p[0]) * 6371008.8) for p in pts]
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = xy[a]; bx, by = xy[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        dmax, idx = 0.0, -1
        for i in range(a + 1, b):
            px, py = xy[i]
            d = math.hypot(px - ax, py - ay) if L == 0 else abs(dx * (ay - py) - (ax - px) * dy) / L
            if d > dmax:
                dmax, idx = d, i
        if dmax > eps and idx > 0:
            keep[idx] = True
            stack.append((a, idx)); stack.append((idx, b))
    return [[round(pts[i][0], 5), round(pts[i][1], 5)] for i in range(len(pts)) if keep[i]]


def stars(km, gain, tech):
    eff = km + (gain or 0) / 100 + tech
    return 1 + sum(eff >= c for c in CUTS)


def main():
    meta = json.load(open(os.path.join(ROOT, 'tools', 'rutas.json'), encoding='utf-8'))
    out = []
    for r in meta:
        nn = '%02d' % r['n']
        rel = 'gpx/ruta-%s.gpx' % nn
        path = os.path.join(ROOT, rel)
        item = dict(n=r['n'], name=r['name'], wikiloc=r['wikiloc'], gpx=None, km=None, gain=None, stars=0, start=None, track=None)
        if os.path.exists(path):
            pts = read_points(path)
            if len(pts) >= 2:
                km, gain = stats(pts)
                if r.get('gain') is not None:   # desnivel fijado a mano (p. ej. el que muestra Wikiloc)
                    gain = r['gain']
                item.update(gpx=rel, km=round(km, 1), gain=None if gain is None else round(gain),
                            stars=stars(km, gain, r.get('tech', 0)),
                            start=[round(pts[0][0], 5), round(pts[0][1], 5)], track=simplify(pts))
            else:
                print('! %s: el GPX no tiene puntos de track' % rel)
        out.append(item)
        print('%s  %-42s %s' % (nn, r['name'][:42],
              'km=%s  desnivel+=%s  ★=%s' % (item['km'], item['gain'], item['stars']) if item['km'] is not None else '[Pendiente] (falta %s)' % rel))
    with open(os.path.join(ROOT, 'routes.js'), 'w', encoding='utf-8') as f:
        f.write('window.ROUTES = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('},{', '},\n{') + ';\n')
    print('routes.js escrito.')


main()
