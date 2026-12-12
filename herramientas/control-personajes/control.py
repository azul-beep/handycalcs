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
OBLIGATORIO desde 12 dic: "caras": {"Azu": [x0,y0,x1,y1], ...} (fracciones de la imagen) para CADA personaje:
desde 12 dic noche: con India, "expresion": {"India": "sorpresa"} y "expresion_ok": {"India": "OK: ojos grandes, cejas arriba, orejas paradas"}
(se compara grande contra elenco/india-expresiones.png; si la emocion no se lee, FALLA y se rehace).
el control pone la cara recortada grande al lado de la cara de la hoja (elenco/caras.json) para compararlas de verdad.
Personas de cuerpo entero: "cuerpo": {"Lauti": [y_arriba_cabeza, y_menton, y_pies]} (fracciones);
falla si la proporción cabeza/cuerpo se aleja más de 30% de la hoja (cabeza gigante).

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

# Caras de las hojas (elenco/caras.json) y control de caras y proporciones (Azu 12 dic:
# el control daba OK a personas que no eran Azu ni Lauti y a un Lauti de cabeza gigante,
# porque mirando el cuadro entero en chico no se ve la cara).
CARAS = {}
_cj = os.path.join(ELENCO, 'caras.json')
if os.path.exists(_cj):
    CARAS = json.load(open(_cj))


# Hoja de expresiones Pixar de India: elenco/india-expresiones.png + cajas en caras.json["India_expresiones"]
EXPR_HOJA = os.path.join(ELENCO, 'india-expresiones.png')
EXPRESIONES = CARAS.get('India_expresiones', {}) if os.path.exists(EXPR_HOJA) else {}

def recorte(ruta, caja, lado=300):
    im = Image.open(ruta).convert('RGB')
    w, h = im.size
    c = im.crop((int(caja[0] * w), int(caja[1] * h), int(caja[2] * w), int(caja[3] * h)))
    r = lado / c.height
    return c.resize((max(1, int(c.width * r)), lado))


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
    caras = it.get('caras', {})
    for p in it['personajes']:
        if p not in caras:
            problemas.append(f"{it['img']}: falta el recorte de cara de {p} (caras: [x0,y0,x1,y1])")
    for p, (top, chin, pies) in it.get('cuerpo', {}).items():
        ref = CARAS.get(p, {}).get('proporcion')
        if ref:
            prop = (chin - top) / max(1e-6, pies - top)
            if prop > ref * 1.3 or prop < ref * 0.7:
                problemas.append(f"{it['img']}: {p} cabeza/cuerpo {prop:.2f} vs hoja {ref:.2f} (proporciones mal)")
    # Expresion (Azu 12 dic, enojada: "India sale sin emocion"): cada imagen con India
    # dice que emocion pide la toma y el revisor escribe si SE LEE, mirando el recorte grande.
    if 'India' in it['personajes']:
        emo = it.get('expresion', {}).get('India')
        veredicto = it.get('expresion_ok', {}).get('India', '')
        if not emo:
            problemas.append(f"{it['img']}: falta la emocion pedida de India (expresion: {{'India': 'sorpresa'}})")
        elif emo not in EXPRESIONES:
            problemas.append(f"{it['img']}: no hay hoja de expresiones de India para '{emo}' (elenco/india-expresiones.png)")
        if not veredicto:
            problemas.append(f"{it['img']}: expresion de India sin revisar")
        elif not veredicto.upper().startswith('OK'):
            problemas.append(f"{it['img']}: expresion India {veredicto}")
        estados.append(('Emocion ' + (emo or '?'), veredicto or 'SIN REVISAR'))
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
alto = 170 + len(filas) * (H + 60 + 340) + sum(480 for it, _, _ in filas if 'India' in it['personajes']) + 40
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
    y += H + 40
    x = 40
    for p, caja in it.get('caras', {}).items():
        try:
            c = recorte(os.path.join(d, it['img']), caja)
        except Exception:
            continue
        out.paste(c, (x, y)); dr.text((x, y + 302), p + ' (imagen)', font=F, fill='#2b2b2b'); x += c.width + 10
        hc = CARAS.get(p, {}).get('cara')
        hp = spec['hojas'].get(p)
        if hc and hp and os.path.exists(hp):
            c2 = recorte(hp, hc)
            out.paste(c2, (x, y)); dr.text((x, y + 302), p + ' (hoja)', font=F, fill='#555'); x += c2.width + 40
        else:
            x += 30
    y += 340
    if 'India' in it['personajes']:
        x = 40
        emo = it.get('expresion', {}).get('India', '?')
        dr.text((x, y), f'EMOCION PEDIDA: {emo}  ->  ' + it.get('expresion_ok', {}).get('India', 'SIN REVISAR')[:60], font=FS, fill='#2b2b2b')
        caja = it.get('caras', {}).get('India')
        if caja:
            try:
                c = recorte(os.path.join(d, it['img']), caja, lado=420)
                out.paste(c, (x, y + 40)); x += c.width + 20
            except Exception:
                pass
        if emo in EXPRESIONES:
            c2 = recorte(EXPR_HOJA, EXPRESIONES[emo], lado=420)
            out.paste(c2, (x, y + 40)); dr.text((x, y + 40 + 424), 'hoja Pixar: ' + emo, font=F, fill='#555')
        y += 480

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
