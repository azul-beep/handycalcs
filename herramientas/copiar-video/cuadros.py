#!/usr/bin/env python3
"""Hoja con los cuadros SEGUIDOS alrededor de cada corte (o de los momentos que digas), con su número de cuadro.
Así se ve de qué lado entra cada cosa, si hay desenfoque o fundido y flashes de 1 cuadro.
Uso: python3 cuadros.py video.mp4 --cortes cortes.json [--antes 3 --despues 3] --out carpeta
     python3 cuadros.py video.mp4 --en 2.5,7.1 --out carpeta"""
import argparse, json, os, subprocess
from PIL import Image, ImageDraw
from comun import probe
ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--cortes'); ap.add_argument('--en')
ap.add_argument('--antes', type=int, default=3); ap.add_argument('--despues', type=int, default=3); ap.add_argument('--out', required=True)
a = ap.parse_args(); P = probe(a.video); os.makedirs(a.out, exist_ok=True)
J = json.load(open(a.cortes)) if a.cortes else None
marcas = sorted([t['cuadro'] for t in J['tomas'][1:]] + [e['cuadro'] for e in J.get('entradas', [])]) if J else [round(float(x) * P['fps']) for x in a.en.split(',')]
W = 180; Hh = round(W * P['h'] / P['w'])
def cuadro(n):
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',a.video,'-vf',f'select=eq(n\\,{n}),scale={W}:{Hh}','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
    return Image.frombytes('RGB', (W, Hh), raw) if raw else Image.new('RGB', (W, Hh))
for m in marcas:
    ns = [n for n in range(m - a.antes, m + a.despues) if 0 <= n < P['frames']]
    hoja = Image.new('RGB', (W * len(ns), Hh + 22), 'white'); dr = ImageDraw.Draw(hoja)
    for i, n in enumerate(ns):
        hoja.paste(cuadro(n), (i * W, 22)); dr.text((i * W + 4, 4), f"{'>' if n == m else ''}cuadro {n}  {n / P['fps']:.3f}s", fill='red' if n == m else 'black')
    p = os.path.join(a.out, f'corte_{m:05d}.jpg'); hoja.save(p, quality=88); print(p)
