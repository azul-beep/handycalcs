#!/usr/bin/env python3
"""Compara el ORIGINAL con TU VERSIÓN: duración, cortes que faltan o sobran, desfase del sonido, parecido por segundo
y una hoja lado a lado (original arriba, tuya abajo) de los peores momentos.
Uso: python3 comparar.py original.mp4 copia.mp4 --out carpeta [--en 1.0,3.5]"""
import argparse, os, subprocess, json, numpy as np
from PIL import Image, ImageDraw
from comun import probe, frames
ap = argparse.ArgumentParser(); ap.add_argument('orig'); ap.add_argument('copia'); ap.add_argument('--out', required=True); ap.add_argument('--en')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); here = os.path.dirname(os.path.abspath(__file__))
PO, PC = probe(a.orig), probe(a.copia)
def cortes(v):
    j = os.path.join(a.out, os.path.basename(v) + '.cortes.json')
    subprocess.run(['python3', os.path.join(here, 'cortes.py'), v, '--json', j], check=True, stdout=subprocess.DEVNULL)
    return [t['t'] for t in json.load(open(j))['tomas'][1:]]
fps = PO['fps']; co, cc = cortes(a.orig), cortes(a.copia); tol = 2 / PO['fps']
faltan = [t for t in co if not any(abs(t - u) <= tol for u in cc)]
sobran = [u for u in cc if not any(abs(t - u) <= tol for t in co)]
cerca = lambda t: min(cc, key=lambda u: abs(u - t)) if cc else None
corridos = [(t, cerca(t)) for t in faltan if cc and abs(cerca(t) - t) <= 0.6]  # mismo corte pero corrido
faltan = [t for t in faltan if not (cc and abs(cerca(t) - t) <= 0.6)]
sobran = [u for u in sobran if not any(u == c for _, c in corridos)]
# parecido por segundo: cuadros achicados en color, al mismo tiempo
fo, fc = frames(a.orig, 48, 85, False).astype(np.float32), frames(a.copia, 48, 85, False).astype(np.float32)
n = min(len(fo), len(fc)); err = np.abs(fo[:n] - fc[:n]).mean(axis=(1, 2, 3)); par = 100 - err / 2.55
seg = [(s, float(par[int(s * fps):int((s + 1) * fps)].mean())) for s in range(int(n / fps))]
# desfase del sonido: correlación de la envolvente
def env(v):
    raw = subprocess.run(['ffmpeg','-v','error','-i',v,'-ac','1','-ar','1000','-f','f32le','-'], capture_output=True).stdout
    x = np.abs(np.frombuffer(raw, np.float32)); return x - x.mean() if len(x) else x
eo, ec = env(a.orig), env(a.copia); desf = None
if len(eo) > 500 and len(ec) > 500:
    m = min(len(eo), len(ec)); c = np.correlate(eo[:m], ec[:m], 'full')[m - 500:m + 500]; desf = (np.argmax(c) - 500) / 1000
print(f"Duración: original {PO['dur']:.2f} s, tuya {PC['dur']:.2f} s (dif {PC['dur'] - PO['dur']:+.2f})")
print(f"Tamaño/fps: original {PO['w']}x{PO['h']} {PO['fps_txt']}, tuya {PC['w']}x{PC['h']} {PC['fps_txt']}")
print(f"Cortes: original {len(co)}, tuya {len(cc)}. Faltan en la tuya: {faltan or 'ninguno'}. Sobran: {sobran or 'ninguno'}")
if corridos: print('Cortes corridos (original -> tuyo, corregir al cuadro): ' + ', '.join(f'{t:.3f}->{u:.3f} ({(u - t) * fps:+.0f} cuadros)' for t, u in corridos))
if desf is not None: print(f"Sonido: la tuya va {abs(desf):.3f} s {'tarde' if desf < 0 else 'antes'}" if abs(desf) > .02 else 'Sonido: en sincronía')
print(f"Parecido general: {par.mean():.0f}/100. Por segundo: " + ' '.join(f'{s}s:{p:.0f}' for s, p in seg))
peores = [float(x) for x in a.en.split(',')] if a.en else sorted([s + .5 for s, p in sorted(seg, key=lambda x: x[1])[:6]])
W = 180; Ho = round(W * PO['h'] / PO['w']); Hc = round(W * PC['h'] / PC['w'])
def cuadro(v, t, h):
    raw = subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',v,'-frames:v','1','-vf',f'scale={W}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'])
    return Image.frombytes('RGB', (W, h), raw) if raw else Image.new('RGB', (W, h))
hoja = Image.new('RGB', (W * len(peores), Ho + Hc + 40), 'white'); dr = ImageDraw.Draw(hoja)
for i, t in enumerate(peores):
    hoja.paste(cuadro(a.orig, t, Ho), (i * W, 20)); hoja.paste(cuadro(a.copia, t, Hc), (i * W, Ho + 40))
    dr.text((i * W + 4, 4), f'ORIGINAL {t:.2f}s', fill='black'); dr.text((i * W + 4, Ho + 24), f'TUYA {t:.2f}s', fill='red')
p = os.path.join(a.out, 'lado-a-lado.jpg'); hoja.save(p, quality=88); print('Hoja:', p)
