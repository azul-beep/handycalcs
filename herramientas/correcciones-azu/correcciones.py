#!/usr/bin/env python3
"""Hoja "Correcciones de Azu" (Azu 12 dic: "en cada puto video te tengo que corregir lo mismo").
Ningun video ni tira le llega a Azu sin esta hoja con las 8 en OK, cada una con su cuadro de prueba.

Uso: python3 correcciones.py carpeta correcciones.json
correcciones.json: {"titulo": "...", "items": {"1": {"estado": "OK: dato concreto", "cuadro": "ruta.jpg" o "video.mp4@3.2"}, ... "8": {...}}}
Para el punto 8 (sonido) el cuadro puede ser una forma de onda: "video.mp4@onda".
Sale correcciones.jpg; exit 1 si falta alguno o hay FALLA.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

LISTA = [
    "India expresiva estilo Pixar: la emocion se lee (ojos, cejas, orejas, boca)",
    "Igual al original plano por plano: accion, tiempos y camara",
    "Cada emocion tiene su causa visible en la toma anterior",
    "Personajes segun su hoja y proporciones (Azu, Lauti, India, gatita)",
    "Nadie mira a camara (salvo que la historia lo pida)",
    "Fisica real: nada flota, crece, aparece ni atraviesa",
    "Velocidad y acciones que se VEN (agarra, corre, llega)",
    "Audio VIRAL en tendencia en IG (no musica de biblioteca) + sfx fuertes a tiempo",
]
d, spec = sys.argv[1], json.load(open(sys.argv[2]))
def fnt(s):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f, s)
    return ImageFont.load_default()
F, FB = fnt(24), fnt(40)
def cuadro(ref):
    tmp = tempfile.mktemp(suffix='.png')
    if '@' in ref:
        v, t = ref.rsplit('@', 1)
        v = os.path.join(d, v)
        if t == 'onda':
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i',v,'-filter_complex','showwavespic=s=900x300:colors=#2E6B57','-frames:v','1',tmp], check=True)
        else:
            subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',t,'-i',v,'-frames:v','1',tmp], check=True)
    else:
        tmp = os.path.join(d, ref)
    im = Image.open(tmp).convert('RGB'); im.thumbnail((420, 420)); return im
problemas, filas = [], []
for i, txt in enumerate(LISTA, 1):
    it = spec.get('items', {}).get(str(i), {})
    est = it.get('estado', '')
    if not est: problemas.append(f'{i}: sin revisar')
    elif not est.upper().startswith('OK'): problemas.append(f'{i}: {est}')
    im = None
    if not it.get('cuadro'): problemas.append(f'{i}: falta el cuadro de prueba')
    else:
        try: im = cuadro(it['cuadro'])
        except Exception as e: problemas.append(f'{i}: cuadro ilegible ({e})')
    filas.append((i, txt, est or 'SIN REVISAR', im))
W, Hf = 1500, 450
out = Image.new('RGB', (W, 170 + Hf*len(filas)), '#F4EFE8'); dr = ImageDraw.Draw(out)
dr.text((40, 30), 'Correcciones de Azu · ' + spec.get('titulo',''), font=FB, fill='#2b2b2b')
ok = not problemas
dr.rectangle([40, 90, 700, 140], fill='#2E6B57' if ok else '#B3261E')
dr.text((56, 100), 'LAS 8 EN OK: se puede mostrar' if ok else f'NO SE MUESTRA: {len(problemas)} problema(s)', font=F, fill='white')
y = 170
for i, txt, est, im in filas:
    if im: out.paste(im, (40, y))
    bueno = est.upper().startswith('OK')
    dr.rectangle([500, y, 530, y+30], fill='#2E6B57' if bueno else '#B3261E')
    dr.text((545, y), f'{i}. {txt}'[:70], font=F, fill='#2b2b2b')
    dr.text((545, y+44), est[:75], font=F, fill='#2b2b2b'); dr.text((545, y+78), est[75:150], font=F, fill='#2b2b2b')
    y += Hf
sal = os.path.join(d, 'correcciones.jpg'); out.save(sal, quality=88)
print(sal, '· LAS 8 OK' if ok else '· NO SE MUESTRA')
for p in problemas: print(' -', p)
sys.exit(0 if ok else 1)
