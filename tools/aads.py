#!/usr/bin/env python3
"""Banner de A-ADS (aads.com, paga en Bitcoin) arriba del pie de cada pagina HTML de una web.

Uso:  python3 tools/aads.py SITIO CARPETA      (ej: python3 tools/aads.py blue blue/web)
El ID de cada web esta en aads.json. Sin ID no hace nada. Se puede correr las veces que haga falta:
si la pagina ya tiene banner, solo le actualiza el ID. Se saltea embeds y paginas legales.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"embed", "about", "privacy", "cookies", "terms", "advertise", "legal", "privacidad", "terminos"}
BLOCK = re.compile(r'<div class="aads".*?</iframe></div>', re.S)

def unidad(sitio):
    with open(os.path.join(ROOT, "aads.json"), encoding="utf-8") as f:
        return str(json.load(f).get(sitio, "")).strip()

def bloque(u):
    return ('<div class="aads" style="width:100%%;margin:24px auto 0;text-align:center">'
            '<iframe data-aa="%s" src="//acceptable.a-ads.com/%s/?size=Adaptive" title="Advertisement" loading="lazy" '
            'style="border:0;padding:0;width:70%%;height:auto;overflow:hidden;display:block;margin:auto"></iframe></div>' % (u, u))

def aplicar(sitio, carpeta):
    u = unidad(sitio)
    if not u.isdigit(): return 0
    n = 0
    for root, _, files in os.walk(carpeta):
        partes = [p for p in os.path.relpath(root, carpeta).replace(os.sep, "/").split("/") if p not in (".", "es")]
        if partes and partes[0] in SKIP: continue
        for fn in files:
            if not fn.endswith(".html"): continue
            fp = os.path.join(root, fn)
            with open(fp, encoding="utf-8") as f: h = f.read()
            if 'class="aads"' in h:
                nuevo = BLOCK.sub(lambda m: bloque(u), h, count=1)
            else:
                tag = "<footer" if "<footer" in h else ("</body>" if "</body>" in h else None)
                if not tag: continue
                i = h.find(tag); nuevo = h[:i] + bloque(u) + h[i:]
            if nuevo != h:
                with open(fp, "w", encoding="utf-8") as f: f.write(nuevo)
                n += 1
    if n: print("A-ADS (%s): banner en %d paginas" % (sitio, n))
    return n

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    aplicar(sys.argv[1], sys.argv[2])
