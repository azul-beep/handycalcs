"""Control de personajes: cada imagen al lado de la hoja de cada personaje que aparece.

Uso:
  python3 control.py <carpeta-del-reel> control.json

control.json:
{
  "titulo": "Reel 1 · DgTbXnoRYLy",
  "hojas": {"Azu": "/ruta/azu-hoja-a.png", "Lauti": "...", "India": "...", "Gatita": "..."},
  "imagenes": [
    {"img": "nuestras/r1-1.png", "personajes": ["India"],
     "resultado": {"India": "OK"}, "fisica": "OK", "nota": ""},
    ...
  ]
}
resultado por personaje: "OK" o "FALLA: motivo". fisica: "OK" o "FALLA: motivo".

Sale: control-<nombre>.jpg en la carpeta del reel, con una fila por imagen.
Termina con código 1 y escribe NO SE ENTREGA si:
- falta una hoja o una imagen,
- un personaje no tiene resultado,
- hay alguna FALLA.
tira.py no arma la tira si este control no pasó (lee control-ok.txt).
"""
import json, os, sys, hashlib
from PIL import Image, ImageDraw, ImageFont

d = sys.argv[1]
spec_path = os.path.join(d, sys.argv[2])
spec = json.load(open(spec_path))
FD = '/usr/share/fonts/opentype/inter/'
F = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 18)
FB = ImageFont.truetype(FD + 'Inter-Bold.otf', 30)
FS = ImageFont.truetype(FD + 'Inter-Bold.otf', 22)
H = 420
problemas = []


def firma_imgs(d, imgs):
    h = hashlib.md5()
    for i in sorted(set(imgs)):
        h.update(open(os.path.join(d, i), 'rb').read())
    return h.hexdigest()


def cargar(p, h=H):
    im = Image.open(p).convert('RGB')
    r = h / im.height
    return im.resize((max(1, int(im.width * r)), h))


ELENCO = '/mnt/project-files/cozypaws/elenco'
# Por defecto las hojas salen de la carpeta elenco (azu.png, lauti.png, india.png, gatita.png).
if 'hojas' not in spec:
    spec['hojas'] = {}
    for it in spec['imagenes']:
        for p in it['personajes']:
            spec['hojas'].setdefault(p, os.path.join(ELENCO, p.lower() + '.png'))
hojas = {}
for nombre, ruta in spec['hojas'].items():
    if os.path.exists(ruta):
        hojas[nombre] = cargar(ruta)
    else:
        problemas.append(f'falta la hoja de {nombre}: {ruta}')

filas = []
for it in spec['imagenes']:
    ruta = os.path.join(d, it['img'])
    if not os.path.exists(ruta):
        problemas.append(f"falta la imagen {it['img']}")
        continue
    res = it.get('resultado', {})
    estados = []
    for p in it['personajes']:
        if p not in spec['hojas']:
            problemas.append(f"{it['img']}: {p} no tiene hoja")
        v = res.get(p, '')
        if not v:
            problemas.append(f"{it['img']}: {p} sin revisar")
        elif not v.upper().startswith('OK'):
            problemas.append(f"{it['img']}: {p} {v}")
        estados.append((p, v or 'SIN REVISAR'))
    fis = it.get('fisica', '')
    if not fis:
        problemas.append(f"{it['img']}: física sin revisar")
    elif not fis.upper().startswith('OK'):
        problemas.append(f"{it['img']}: física {fis}")
    estados.append(('Física', fis or 'SIN REVISAR'))
    filas.append((it, cargar(ruta), estados))

ANCHO_TXT = 520
ancho = 40
for it, im, est in filas:
    w = im.width + 30 + sum(hojas[p].width + 20 for p in it['personajes'] if p in hojas) + ANCHO_TXT
    ancho = max(ancho, w + 80)
ancho = max(ancho, 1200)
alto = 170 + len(filas) * (H + 60) + 40
out = Image.new('RGB', (ancho, alto), '#F4EFE8')
dr = ImageDraw.Draw(out)
ok_total = not problemas
dr.text((40, 30), 'Control de personajes · ' + spec.get('titulo', ''), font=FB, fill='#2b2b2b')
dr.rectangle([40, 80, 40 + 520, 130], fill='#2E6B57' if ok_total else '#B3261E')
dr.text((56, 90), 'PASA: se puede entregar' if ok_total else f'NO SE ENTREGA: {len(problemas)} problema(s)',
        font=FS, fill='white')
y = 170
for it, im, est in filas:
    x = 40
    out.paste(im, (x, y))
    dr.text((x, y + H + 6), it['img'].split('/')[-1], font=F, fill='#2b2b2b')
    x += im.width + 30
    for p in it['personajes']:
        if p in hojas:
            out.paste(hojas[p], (x, y))
            dr.text((x, y + H + 6), 'hoja: ' + p, font=F, fill='#555')
            x += hojas[p].width + 20
    ty = y
    for p, v in est:
        bueno = v.upper().startswith('OK')
        dr.rectangle([x, ty, x + 26, ty + 26], fill='#2E6B57' if bueno else '#B3261E')
        dr.text((x + 36, ty + 1), f'{p}: {v}'[:46], font=F, fill='#2b2b2b')
        ty += 40
    if it.get('nota'):
        dr.text((x, ty + 10), it['nota'][:50], font=F, fill='#555')
    y += H + 60

nombre = os.path.splitext(os.path.basename(spec_path))[0]
salida = os.path.join(d, f'{nombre}.jpg')
out.save(salida, quality=88)
marca = os.path.join(d, 'control-ok.txt')
if ok_total:
    firma = firma_imgs(d, [it['img'] for it, _, _ in filas])
    open(marca, 'w').write(firma + '\n')
    print(salida, '· PASA')
else:
    if os.path.exists(marca):
        os.remove(marca)
    print(salida, '· NO SE ENTREGA')
    for p in problemas:
        print(' -', p)
    sys.exit(1)
