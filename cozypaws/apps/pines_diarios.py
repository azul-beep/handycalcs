"""Pines diarios de Cozy Paws: 5 pines NUEVOS por día de productos que ya están en Etsy.

Por qué: el feed.xml solo sacaba UN pin por producto (el día que aparecía en Etsy). Si no había productos nuevos,
ese día Pinterest no recibía nada. Pinterest premia cuentas que suben pines nuevos seguido ("fresh pins": imagen nueva)
y cada pin compite por la frase de búsqueda de su título.

Cómo:
- Cada título de Etsy ya trae frases de búsqueda separadas por comas ("Dog Mom Christmas Sweater", "Cute Dog Lover
  Holiday Crewneck"...). Cada frase es un pin distinto: título = la frase, imagen nueva con la frase arriba.
- Se van alternando productos (frase 2 de todos, después frase 3 de todos...), así cada día salen productos distintos.
- Lo publicado queda en data/pines-diarios.json (no se repite). Cuando se terminan las combinaciones, vuelve a empezar.
- Después del 26 de diciembre y hasta el 31 de octubre no salen frases navideñas.
- El pin lleva a la página del producto en cozypawsgifts.pages.dev (botón grande a Etsy). Pinterest exige que cada
  item del RSS lleve a la web RECLAMADA; un link directo a etsy.com puede no publicarse.
Corre dentro de build.py (workflow cozypaws.yml, 2 PM de Utah). Sin Claude y sin tokens.
"""
import datetime as dt
import json
import os
import re

POR_DIA = 5  # 19 dic: de 2 a 5 para traer más gente (Pinterest premia pines nuevos seguido)
# Fotos con ambiente de cada producto (todas las fotos de Etsy, no solo la portada). Las elige todos los días la
# memoria de Cozy en crux-report (tools/cozypaws_memoria.py, con la clave de Etsy) y las publica acá:
FOTOS_URL = 'https://thecruxreport.netlify.app/cozypaws/estadisticas/fotos-pinterest.json'
NAVIDAD = re.compile(r'christmas|xmas|santa|woofmas|meowy|holiday|stocking|ornament|nice list|naughty|reindeer|elf|winter', re.I)
# frases que no sirven solas como búsqueda
# la frase tiene que nombrar a la mascota o la raza (si no, no es una búsqueda de nuestro rubro: "Choose Your Design")
MASCOTA = re.compile(r'dog|cat\b|cats|pet|pup|kitt|paw|woof|meow|corgi|frenchie|golden|lab\b|labrador|dachshund|wiener|doodle|'
                     r'shepherd|beagle|pug|husky|poodle|greyhound|maine coon|ragdoll|siamese|aussie|bulldog|terrier|retriever|'
                     r'spaniel|schnauzer|chihuahua|boxer|doberman|rottweiler|sheltie|collie|shih tzu|yorkie|tabby|kitty', re.I)
FLOJAS = re.compile(r'^(gift|gifts|cute|funny|unique gift|photo prop gift|instant download)$', re.I)
# paletas que rotan para que cada pin se vea distinto (fondo, banda de arriba, texto de arriba)
PALETAS = [((243, 233, 215), (59, 36, 51), (243, 233, 215)),
           ((236, 242, 241), (78, 127, 134), (255, 255, 255)),
           ((250, 238, 232), (168, 72, 60), (255, 246, 236))]


def es_navidad(texto):
    return bool(NAVIDAD.search(texto))


def frases(titulo):
    out = []
    for f in titulo.split(','):
        f = re.sub(r'\s+', ' ', f).strip()
        if len(f) < 12 or len(f) > 60 or FLOJAS.match(f) or not MASCOTA.search(f):
            continue
        if f.lower() not in [x.lower() for x in out]:
            out.append(f)
    return out


def es_ambiente(ruta):
    """Mismo criterio que crux-report: foto con ambiente = borde variado, no fondo blanco o liso."""
    from PIL import Image
    im = Image.open(ruta).convert('RGB').resize((100, 100))
    px = im.load()
    borde = [px[x, y] for x in range(100) for y in range(100) if x < 8 or x > 91 or y < 8 or y > 91]
    lum = [0.3 * r + 0.59 * g + 0.11 * b for r, g, b in borde]
    m = sum(lum) / len(lum)
    desvio = (sum((v - m) ** 2 for v in lum) / len(lum)) ** 0.5
    blanco = sum(1 for r, g, b in borde if min(r, g, b) > 225 and max(r, g, b) - min(r, g, b) < 20) / len(borde)
    return blanco < 0.3 and desvio > 40


def fotos_ambiente(etsy, data_dir):
    """{id: [rutas locales de fotos con ambiente]} para cada producto. Sin ninguna = no sale en Pinterest.
    Si la lista de crux-report no responde, usa la guardada; si tampoco hay, solo la portada si tiene ambiente."""
    import urllib.request
    ruta = os.path.join(data_dir, 'fotos-pinterest.json')
    try:
        rq = urllib.request.Request(FOTOS_URL, headers={'User-Agent': 'Mozilla/5.0 (compatible; CozyPawsSite/1.0)'})
        urls = json.loads(urllib.request.urlopen(rq, timeout=30).read())
        json.dump(urls, open(ruta, 'w'), indent=1)
    except Exception as e:  # noqa: BLE001
        print('Lista de fotos con ambiente no disponible hoy, uso la guardada:', e)
        urls = json.load(open(ruta)) if os.path.exists(ruta) else None
    carpeta = os.path.join(data_dir, 'etsy-img-ambiente')
    os.makedirs(carpeta, exist_ok=True)
    out = {}
    for e in etsy:
        if urls is None:  # sin lista: solo la portada, si tiene ambiente
            out[e['id']] = [e['foto']] if es_ambiente(e['foto']) else []
            continue
        out[e['id']] = []
        for k, u in enumerate(urls.get(e['id'], [])):
            dst = os.path.join(carpeta, f"{e['id']}-{re.sub(r'[^0-9]', '', u.rsplit('/', 2)[-2])[:14] or k}.jpg")
            if not os.path.exists(dst):
                try:
                    import io
                    from PIL import Image
                    rq = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
                    im = Image.open(io.BytesIO(urllib.request.urlopen(rq, timeout=30).read())).convert('RGB')
                    im.thumbnail((1000, 1000))
                    im.save(dst, 'JPEG', quality=88)
                except Exception as ex:  # noqa: BLE001
                    print('no pude bajar la foto con ambiente de', e['id'], ex)
                    continue
            out[e['id']].append(dst)
    print(f"Pinterest: {sum(1 for v in out.values() if v)} de {len(out)} productos con foto con ambiente")
    return out


def combinaciones(etsy, hoy):
    """Lista ordenada (id, índice de frase, frase): frase 2 de todos los productos, después la 3, etc.
    La frase 1 (nombre corto) ya tuvo su pin el día que salió el producto, por eso va al final."""
    navidad_ok = hoy.month in (11, 12) and not (hoy.month == 12 and hoy.day > 26)
    por_prod = []
    for e in sorted(etsy, key=lambda e: e['id']):
        fs = frases(e['titulo'])
        if not navidad_ok and es_navidad(e['titulo']):
            continue
        por_prod.append((e['id'], fs))
    out = []
    for k in list(range(1, 8)) + [0]:
        for lid, fs in por_prod:
            if k < len(fs):
                out.append((lid, k, fs[k]))
    return out


def elegir(etsy, hoy, ruta):
    """Devuelve los pines de hoy (y deja guardado lo publicado). Si hoy ya se eligieron, devuelve esos mismos."""
    log = json.load(open(ruta)) if os.path.exists(ruta) else []
    hoy_s = hoy.isoformat()
    de_hoy = [x for x in log if x['fecha'] == hoy_s]
    if not de_hoy:
        vuelta_actual = max((x.get('vuelta', 0) for x in log), default=0)
        hechas = {(x['id'], x['frase'].lower()) for x in log if x.get('vuelta', 0) == vuelta_actual}
        combos = combinaciones(etsy, hoy)
        libres = [c for c in combos if (c[0], c[2].lower()) not in hechas]
        vuelta = max((x.get('vuelta', 0) for x in log), default=0)
        if not libres and combos:  # se terminó la vuelta: arranca otra (otra paleta y otro recorte = imagen nueva)
            vuelta += 1
            libres = combos
        usados_hoy = set()
        for lid, k, f in libres:
            if len(de_hoy) >= POR_DIA:
                break
            if lid in usados_hoy:
                continue
            usados_hoy.add(lid)
            de_hoy.append(dict(fecha=hoy_s, id=lid, frase=f, vuelta=vuelta, n=len(log) + len(de_hoy)))
        log += de_hoy
        json.dump(log, open(ruta, 'w'), indent=1, ensure_ascii=False)
    return de_hoy


def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')[:60]


def titulo_pin(frase):
    return ' '.join(w if w.isupper() else w[:1].upper() + w[1:] for w in frase.split())


def dibujar(dst, foto, frase, precio, n, font, wrap):
    """Pin 1000x1500: frase de búsqueda grande arriba, producto grande al medio, precio y marca abajo."""
    from PIL import Image, ImageDraw
    if os.path.exists(dst):
        return
    fondo, banda, txt = PALETAS[n % len(PALETAS)]
    W, H = 1000, 1500
    c = Image.new('RGB', (W, H), fondo)
    d = ImageDraw.Draw(c)
    # banda de arriba con la frase
    head = titulo_pin(frase)
    f1 = font('title', 76)
    lines = wrap(d, head, f1, 860)
    if len(lines) > 2:
        f1 = font('title', 60); lines = wrap(d, head, f1, 880)[:3]
    alto = 70 + len(lines) * (f1.size + 14) + 40
    d.rectangle([0, 0, W, alto], fill=banda)
    y = 70
    for ln in lines:
        w = d.textlength(ln, font=f1); d.text(((W - w) / 2, y), ln, font=f1, fill=txt); y += f1.size + 14
    # foto entera, sin recortar, centrada en el espacio que queda
    im = Image.open(foto).convert('RGB')
    caja = H - alto - 60 - 250
    im.thumbnail((900, caja))
    if im.width < 900 and im.height < caja:  # foto chica: agrandar hasta llenar el espacio
        k = min(900 / im.width, caja / im.height)
        im = im.resize((int(im.width * k), int(im.height * k)))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 34, fill=255)
    c.paste(im, ((W - im.width) // 2, alto + 40 + (caja - im.height) // 2), m)
    # abajo: precio + marca
    f2 = font(None, 40)
    sub = (f'${float(precio):g} · Shop on Etsy' if precio else 'Shop on Etsy')
    yb = alto + 40 + caja + 34
    d.text(((W - d.textlength(sub, font=f2)) / 2, yb), sub, font=f2, fill=banda)
    f3 = font('script', 84); t = 'Cozy Paws'
    d.text(((W - d.textlength(t, font=f3)) / 2, H - 150), t, font=f3, fill=banda)
    c.save(dst, 'JPEG', quality=86, optimize=True, progressive=True)


def items_feed(etsy, hoy, data_dir, out_dir, font, wrap, paginas=None, amb=None):
    """Arma las imágenes de los pines diarios y devuelve los items para feed.xml:
    (fecha, título, link, imagen, descripción, guid). Incluye los de días anteriores (el feed corta a los más nuevos).
    Solo productos con foto con ambiente (amb = fotos_ambiente()); cada pin usa una de esas fotos, rotando."""
    amb = amb if amb is not None else fotos_ambiente(etsy, data_dir)
    ruta = os.path.join(data_dir, 'pines-diarios.json')
    elegir([e for e in etsy if amb.get(e['id'])], hoy, ruta)
    log = json.load(open(ruta))
    por_id = {e['id']: e for e in etsy}
    cache = os.path.join(data_dir, 'pins')
    os.makedirs(os.path.join(out_dir, 'img', 'pin'), exist_ok=True)
    items = []
    for x in log:
        e = por_id.get(x['id'])
        if not e or x['id'] not in (paginas or {}) or not amb.get(x['id']):
            continue
        fotos = amb[x['id']]
        nombre = f"d-{x['id']}-{slug(x['frase'])}-{x.get('vuelta', 0)}.jpg"
        dibujar(os.path.join(cache, nombre), fotos[(x['n'] // POR_DIA + x.get('vuelta', 0)) % len(fotos)], x['frase'], e.get('precio'), x['n'], font, wrap)
        import shutil
        shutil.copy(os.path.join(cache, nombre), os.path.join(out_dir, 'img', 'pin', nombre))
        titulo = titulo_pin(x['frase'])
        otras = [f for f in frases(e['titulo']) if f.lower() != x['frase'].lower()][:4]
        desc = (f"{titulo}. " + (', '.join(otras) + '. ' if otras else '')
                + 'An original Cozy Paws design, printed on demand in the USA. '
                + 'A cozy gift for dog moms, cat lovers and pet parents. Tap to see it and shop on Etsy.')
        items.append((dt.date.fromisoformat(x['fecha']), titulo[:100], paginas[x['id']], f'/img/pin/{nombre}', desc[:500],
                      f"d-{x['id']}-{slug(x['frase'])}-{x.get('vuelta', 0)}"))
    return items
