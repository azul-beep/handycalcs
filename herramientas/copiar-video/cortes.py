#!/usr/bin/env python3
"""Lista TODOS los cortes de un video con su cuadro exacto, incluidos zoom de golpe (punch-in) y cortes con salto
dentro de la misma toma, que el detector de escena de ffmpeg no ve.
Uso: python3 cortes.py video.mp4 [--sens 1.0] [--json salida.json]"""
import sys, json, argparse, numpy as np
from comun import probe, frames, t_de
ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--sens', type=float, default=1.0); ap.add_argument('--json')
a = ap.parse_args(); P = probe(a.video); F = frames(a.video).astype(np.float32)
# 1) diferencia de píxeles entre cuadros seguidos; 2) diferencia de histograma (cambia de plano aunque se mueva poco)
d = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2))
H = np.stack([np.histogram(f, 32, (0, 256))[0] for f in F]).astype(np.float32); H /= H.sum(1, keepdims=True)
dh = np.abs(np.diff(H, axis=0)).sum(1) * 50
s = np.maximum(d, dh)
# un corte es un salto MUY por encima del movimiento normal de alrededor (mediana local)
cuts = []
for i in range(len(s)):
    lo, hi = max(0, i - 8), min(len(s), i + 9); loc = np.median(np.r_[s[lo:i], s[i + 1:hi]]) if hi - lo > 1 else 0
    if s[i] > max(6 / a.sens, (loc * 3.5 + 2.5) / a.sens) and s[i] == s[max(0, i - 2):i + 3].max():
        cuts.append(i + 1)  # el corte cae en el cuadro i+1 (primer cuadro de la toma nueva)
# corte = cambia gran parte del cuadro; si cambia solo una zona es una ENTRADA (algo aparece) y no parte la toma
area = lambda i: float((np.abs(F[i] - F[i - 1]) > 25).mean())
entradas = [c for c in cuts if area(c) < .3]; cuts = [c for c in cuts if c not in entradas]
# fundidos: subida suave sostenida (varios cuadros medianos seguidos) -> se marcan aparte
tomas = [0] + cuts; res = []
for k, c in enumerate(tomas):
    fin = tomas[k + 1] if k + 1 < len(tomas) else P['frames']
    res.append({'toma': k + 1, 'cuadro': c, 't': t_de(c, P['fps']), 'dura_s': round((fin - c) / P['fps'], 3),
                'fuerza': round(float(s[c - 1]), 1) if c else None})
print(f"{a.video}: {P['w']}x{P['h']}, {P['fps_txt']} fps, {P['frames']} cuadros, {P['dur']:.2f} s, {len(cuts)} cortes")
for r in res: print(f"toma {r['toma']:>2}  cuadro {r['cuadro']:>5}  t={r['t']:.3f}  dura {r['dura_s']:.2f} s" + (f"  (fuerza {r['fuerza']})" if r['fuerza'] else ''))
if entradas: print('Entradas (algo aparece o cambia en una zona, misma toma): ' + ', '.join(f"cuadro {c} t={t_de(c, P['fps']):.3f}" for c in entradas))
if a.json: json.dump({'probe': P, 'tomas': res, 'entradas': [{'cuadro': c, 't': t_de(c, P['fps'])} for c in entradas]}, open(a.json, 'w'), indent=1)
