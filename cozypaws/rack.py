"""Perchero animado y "Lucky Draw" de la portada de Cozy Paws.

Diseño tomado del reel que mandó Azu (8 dic 2026, tienda vintage-rack de Whop): una barra fina de punta a punta
con la ropa real de la tienda colgada en perchas, que corre despacio; la prenda del centro se agranda.
Y una ventana con 3 cartas: tocás una, se da vuelta y muestra el premio.
Las fotos salen de data/etsy-img/ (las que tienen fondo blanco liso se recortan solas, sin fondo).
"""
import html
import os
import re

E = html.escape
MAX_RACK, MAX_SHELF = 18, 22
# dónde va cada producto según su título: perchero (ropa y tote) o estante (de pie, colgado abajo o apoyado)
# (palabra, lugar, alto en px a escala 1)
LUGAR = [
    ('printable', None, 0), ('coloring', None, 0), ('gift tags', None, 0), ('planner', None, 0),
    ('ornament', 'dangle', 120), ('bandana', 'dangle', 96), ('stocking', 'dangle', 165),
    ('tumbler', 'stand', 170), ('water bottle', 'stand', 175), ('mug', 'stand', 128), ('bowl', 'stand', 78),
    ('beanie', 'stand', 128), ('dad hat', 'stand', 104), ('cap', 'stand', 104),
    ('doormat', 'lean', 150), ('bed cover', 'lean', 180), ('feeding mat', 'lean', 140), ('tea towel', 'lean', 185),
    ('blanket', 'lean', 190),
    ('tote', 'rack', 0), ('pajama', 'rack', 0), ('hoodie', 'rack', 0), ('sweatshirt', 'rack', 0), ('sweater', 'rack', 0),
    ('crewneck', 'rack', 0), ('shirt', 'rack', 0), ('tee', 'rack', 0),
]


def lugar(p):
    for t in (p['short'].lower(), p['titulo'].lower()):
        for k, donde, alto in LUGAR:
            if k in t:
                return donde, alto, k
    return None, 0, None


def _liso(im):
    """Fondo liso y claro (blanco o gris muy suave) en las 4 esquinas: se puede recortar sin dejar bordes."""
    w, h = im.size
    cs = [im.getpixel(p) for p in [(3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4)]]
    return all(min(c) > 200 for c in cs) and all(max(c[i] for c in cs) - min(c[i] for c in cs) < 10 for i in range(3))


def _recorte(src, dst, size, tol=14):
    """Saca el fondo liso que toca los bordes y recorta justo al producto. Devuelve (ancho, alto) o None."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    im = Image.open(src).convert('RGB')
    if not _liso(im):
        return None
    w, h = im.size
    mark = im.copy()
    for xy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if min(mark.getpixel(xy)) > 200:
            ImageDraw.floodfill(mark, xy, (255, 0, 255), thresh=tol)
    r, g, b = mark.split()
    fucsia = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 if v == 255 else 0), g.point(lambda v: 255 if v == 0 else 0)),
                                 b.point(lambda v: 255 if v == 255 else 0))
    alpha = fucsia.point(lambda v: 0 if v else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    bb = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
    if not bb or (bb[2] - bb[0]) * (bb[3] - bb[1]) > 0.97 * w * h:  # no quedó fondo para sacar
        return None
    im.putalpha(alpha)
    im = im.crop(bb)
    im.thumbnail((size, size), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=86)
    return im.size


def _huella(src):
    """Huella chica del dibujo del centro y su color, para no mostrar dos veces el mismo diseño."""
    from PIL import Image
    im = Image.open(src).convert('RGB')
    w, h = im.size
    c = im.crop((int(w * .3), int(h * .25), int(w * .7), int(h * .65)))
    color = c.resize((1, 1), Image.BOX).getpixel((0, 0))
    px = list(c.convert('L').resize((8, 8)).getdata())
    m = sum(px) / len(px)
    return sum(1 << i for i, v in enumerate(px) if v > m), color


def _fuentes(p, data):
    """Fotos posibles de fondo liso: la de Etsy y el mockup de Printify (data/mockups/<id de Etsy>.jpg)."""
    # primero el mockup de Printify: viene en un color distinto en cada prenda (Azu 9 dic: que no sea todo blanco)
    out = [os.path.join(data, 'mockups', p['sku'][2:] + '.jpg'), os.path.join(data, 'img', p['imagen'])]
    return [f for f in out if os.path.exists(f)]


PALABRAS_TIPO = re.compile(r'\b(hoodie|sweatshirt|crewneck|sweater|t-shirt|shirt|tee|mug|tumbler|ornament|blanket|beanie|bandana|tote bag|tote)\b')


def _diseno(p):
    """Nombre del diseño sin el tipo de producto ni la variante: 'My Dog Says ... Hoodie' y '... Sweatshirt' son el mismo."""
    t = p['short'].lower().split(' - ')[0]
    return re.sub(r'\s+', ' ', PALABRAS_TIPO.sub('', t)).strip()


def productos(prods, data, out):
    """Reparte los productos de Etsy entre el perchero y el estante, con la foto ya recortada.
    Un solo producto por diseño en cada lugar, y en el estante como mucho 4 de cada tipo, mezclados."""
    os.makedirs(os.path.join(out, 'img', 'rack'), exist_ok=True)
    rack, porTipo, disenos, huellas = [], {}, {'rack': set(), 'shelf': set()}, {'rack': [], 'shelf': []}
    for p in prods:
        if not p['sku'].startswith('e-'):
            continue
        donde, alto, tipo = lugar(p)
        if not donde:
            continue
        grupo = 'rack' if donde == 'rack' else 'shelf'
        clave = (_diseno(p) if grupo == 'rack' else _diseno(p) + '|' + donde + str(alto))
        if clave in disenos[grupo]:
            continue
        if grupo == 'rack' and len(rack) >= MAX_RACK:
            continue
        if grupo == 'shelf' and len(porTipo.get(tipo, [])) >= 4:
            continue
        for src in _fuentes(p, data):
            hu = _huella(src)
            if any(bin(hu[0] ^ o[0]).count('1') < 6 and sum(abs(a - b) for a, b in zip(hu[1], o[1])) < 12 for o in huellas[grupo]):
                break  # misma foto que uno que ya está
            size = _recorte(src, os.path.join(out, 'img', 'rack', p['sku'] + '.webp'), 520 if grupo == 'rack' else 440, 14 if grupo == 'rack' else 28)
            if size:  # versión según el contenido: el navegador guarda /img/* 7 días y si no, sigue mostrando la foto vieja
                import hashlib
                p['_v'] = hashlib.md5(open(os.path.join(out, 'img', 'rack', p['sku'] + '.webp'), 'rb').read()).hexdigest()[:8]
            if size:
                huellas[grupo].append(hu)
                disenos[grupo].add(clave)
                (rack if grupo == 'rack' else porTipo.setdefault(tipo, [])).append((p, size, donde, alto))
                break
    shelf, colas = [], list(porTipo.values())
    while colas and len(shelf) < MAX_SHELF:  # mezclar: una taza, un adorno, una manta...
        for c in colas:
            if c:
                shelf.append(c.pop(0))
        colas = [c for c in colas if c]
    return rack, shelf[:MAX_SHELF]


def prendas(prods, data, out):
    return productos(prods, data, out)[0]


HANGER = ('<svg class="hg" viewBox="0 0 120 60" aria-hidden="true"><path d="M60 30V18a8 8 0 1 1 8-8" fill="none" stroke="#9a8f86" stroke-width="3" stroke-linecap="round"/>'
          '<path d="M60 30L8 54h104z" fill="none" stroke="#9a8f86" stroke-width="3" stroke-linejoin="round"/></svg>')


def _color_medio(path):
    from PIL import Image
    im = Image.open(path).convert('RGBA').resize((40, 40))
    px = [p[:3] for p in im.getdata() if p[3] > 200]
    return tuple(sum(c[i] for c in px) / max(1, len(px)) for i in range(3))


def _alternar(items, out):
    """Ordena para que no queden juntas dos prendas del mismo color: empieza por la más colorida y
    después siempre elige la más distinta a la anterior."""
    cols = {id(x): _color_medio(os.path.join(out, 'img', 'rack', x[0]['sku'] + '.webp')) for x in items}
    sat = lambda c: max(c) - min(c)
    resto = sorted(items, key=lambda x: -sat(cols[id(x)]))
    orden = [resto.pop(0)]
    while resto:
        prev = cols[id(orden[-1])]
        resto.sort(key=lambda x: -sum((a - b) ** 2 for a, b in zip(cols[id(x)], prev)))
        orden.append(resto.pop(0))
    return orden


def _dup(li):
    copia = li.replace('<a class="', '<a aria-hidden="true" tabindex="-1" class="')
    return li + copia * 2


def block(prods, data, out, shop):
    rack, shelf = productos(prods, data, out)
    html_ = ''
    if len(rack) >= 4:
        rack = _alternar(rack, out)
        li = ''
        for p, (w, h), _, _ in rack:
            tote = 'tote' in p['short'].lower()  # la bolsa cuelga de sus manijas, sin percha
            li += (f'<a class="hang{" tote" if tote else ""}" href="/p/{p["slug"]}/" data-n="{E(p["short"])}" data-p="${E(p["precio"])}">{"" if tote else HANGER}'
                   f'<img src="/img/rack/{p["sku"]}.webp?v={p.get('_v', '1')}" alt="{E(p["short"])}" width="{w}" height="{h}" draggable="false">'
                   f'<span class="tag">${E(p["precio"])}</span></a>')
        html_ += f'''<section class="rack" aria-label="The rack: our pet-lover apparel">
<p class="rk-k">The rack</p><h2 class="rk-h">Fresh off the hanger</h2>
<div class="rk-v" data-dir="-1"><div class="rk-rod"></div><div class="rk-t">{_dup(li)}</div></div>
<p class="rk-now" aria-live="polite"><b></b> <span></span></p>
<p class="rk-cta"><a href="{E(shop)}" data-etsy="rack">Browse the whole rack on Etsy →</a></p>
</section>'''
    if SHELF_ON and len(shelf) >= 4:
        # arriba y abajo de la tabla, alternados, para que no se amontonen
        arriba = [x for x in shelf if x[2] != 'dangle']
        abajo = [x for x in shelf if x[2] == 'dangle']
        orden = []
        while arriba or abajo:
            if arriba:
                orden.append(arriba.pop(0))
            if abajo:
                orden.append(abajo.pop(0))
        li = ''
        for p, (w, h), donde, alto in orden:
            li += (f'<a class="it {donde}" style="--h:{alto}" href="/p/{p["slug"]}/" data-n="{E(p["short"])}" data-p="${E(p["precio"])}">'
                   f'<img src="/img/rack/{p["sku"]}.webp?v={p.get('_v', '1')}" alt="{E(p["short"])}" width="{w}" height="{h}" loading="lazy" draggable="false"></a>')
        html_ += f'''<section class="rack shelf" aria-label="The shelf: mugs, ornaments and home gifts">
<p class="rk-k">The shelf</p><h2 class="rk-h">Mugs, ornaments &amp; cozy things</h2>
<div class="rk-v sh" data-dir="1"><div class="sh-board"></div><div class="rk-t">{_dup(li)}</div></div>
<p class="rk-now" aria-live="polite"><b></b> <span></span></p>
<p class="rk-cta"><a href="{E(shop)}" data-etsy="shelf">See everything on Etsy →</a></p>
</section>'''
    return html_


SHELF_ON = True


CSS = """
.rack{width:100vw;margin:-1px 0 26px calc(50% - 50vw);background:#FFFDF8;border-block:1px solid var(--line);padding:20px 0 18px;text-align:center;overflow:hidden}
.rk-k{margin:0;font:600 12px/1 system-ui,sans-serif;letter-spacing:.32em;text-transform:uppercase;color:#8a7a6c}
.rk-h{margin:10px auto 0;font-family:Lora,Georgia,serif;font-weight:400;font-size:clamp(28px,4vw,40px);color:var(--plum);border:0;padding:0;display:block}
.rk-h::after{display:none}
.rk-v{position:relative;height:clamp(290px,30vw,370px);margin-top:18px;touch-action:pan-y;cursor:grab}
.rk-rod{position:absolute;left:0;right:0;top:22px;height:3px;background:linear-gradient(#cfc6bd,#a79d93);border-radius:2px;box-shadow:0 2px 3px rgba(0,0,0,.08)}
.rk-t{position:absolute;top:0;left:0;display:flex;gap:clamp(6px,1.5vw,18px);will-change:transform}
.hang{position:relative;flex:0 0 auto;width:clamp(120px,17vw,190px);padding-top:8px;text-decoration:none;transform-origin:50% 22px;transition:filter .3s}
.hang .hg{display:block;width:46%;margin:0 auto -3px;position:relative;z-index:2}
.hang img{display:block;width:100%;height:auto;filter:drop-shadow(0 10px 10px rgba(59,36,51,.16));pointer-events:none;-webkit-user-select:none;user-select:none}
.hang .tag{position:absolute;top:56px;right:8%;z-index:3;background:var(--blue);color:#fff;font:600 12px/1 system-ui,sans-serif;padding:6px 8px;border-radius:3px;opacity:0;transition:opacity .3s}
.hang .tag::before{content:"";position:absolute;left:50%;top:-10px;height:10px;border-left:1px solid #9a8f86}
.hang.on .tag{opacity:1}
.hang.tote img{margin-top:12px;width:82%;margin-inline:auto}.hang.tote .tag{top:40%}
.hang:focus-visible{outline:3px solid var(--gold);outline-offset:4px;border-radius:8px}
.rk-now{min-height:1.6em;margin:4px 20px 0;font-size:17px;color:var(--ink)}.rk-now b{font-weight:600}.rk-now span{color:var(--blue)}
.rk-cta{margin:6px 0 0}.rk-cta a{font:600 12px/1 system-ui,sans-serif;letter-spacing:.24em;text-transform:uppercase;color:var(--plum);text-decoration:none;border-bottom:1px solid var(--gold);padding:12px 0 6px;display:inline-block}
.shelf{margin-top:26px;padding-top:30px;background:#FFFDF8}
.sh{--k:1;height:calc(400px*var(--k))}
.sh-board{position:absolute;left:0;right:0;top:calc(230px*var(--k));height:14px;background:linear-gradient(#c9a77c,#a9845a 70%,#8d6b45);box-shadow:0 8px 14px rgba(59,36,51,.18);border-radius:2px}
.sh .rk-t{height:100%;align-items:stretch;gap:clamp(14px,2.6vw,34px);padding-left:20px}
.sh .it{position:relative;flex:0 0 auto;height:100%;display:block;text-decoration:none}
.sh .it img{height:calc(var(--h)*1px*var(--k));width:auto;max-width:none;position:relative;filter:drop-shadow(0 8px 8px rgba(59,36,51,.16));pointer-events:none;-webkit-user-select:none;user-select:none}
.sh .stand,.sh .lean{padding-top:calc(230px*var(--k) - var(--h)*1px*var(--k));transform-origin:50% calc(230px*var(--k))}
.sh .lean img{transform:rotate(-4deg);transform-origin:50% 100%}
.sh .dangle{width:auto;padding-top:calc(230px*var(--k) + 14px + 26px);transform-origin:50% calc(230px*var(--k) + 14px)}
.sh .dangle::before{content:"";position:absolute;left:50%;top:calc(230px*var(--k) + 12px);height:30px;border-left:1.5px solid #b49a7c}
.sh .it:focus-visible{outline:3px solid var(--gold);outline-offset:4px;border-radius:8px}
@media (max-width:640px){.sh{--k:.78}}
@media (prefers-reduced-motion:reduce){.rk-t{position:static;overflow-x:auto;scroll-snap-type:x mandatory;padding:0 20px}.hang{scroll-snap-align:center}.rk-v{height:auto;cursor:auto}}
#draw{position:fixed;inset:0;z-index:60;display:grid;place-items:center;padding:16px;background:rgba(40,30,36,.42);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);opacity:0;transition:opacity .35s}
#draw[hidden]{display:none}#draw.in{opacity:1}
.dw{position:relative;width:min(560px,100%);max-height:calc(100vh - 32px);overflow:auto;background:#FBF6EC;border-radius:18px;box-shadow:0 30px 80px rgba(0,0,0,.3);padding:34px 26px 26px;text-align:center;transform:translateY(14px);transition:transform .35s}
#draw.in .dw{transform:none}.dw:focus,.dw-r:focus{outline:none}
.dw .x{position:absolute;top:10px;right:10px;width:44px;height:44px;border:0;background:none;font-size:26px;line-height:1;color:#6d6158;cursor:pointer;border-radius:50%}
.dw .x:focus-visible,.dw button:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
.dw-k{margin:0;font:600 11px/1.4 system-ui,sans-serif;letter-spacing:.3em;text-transform:uppercase;color:#8a7a6c}
.dw h2{display:block;margin:14px 0 0;padding:0;border:0;font-family:Lora,Georgia,serif;font-weight:500;font-size:clamp(34px,7vw,46px);line-height:1.08;color:#1f1a17}
.dw h2::after{display:none}.dw h2 i{display:block;color:var(--gold);font-weight:400}
.dw-s{margin:12px 0 0;color:#6d6158;font-size:16px}
.cards{display:flex;justify-content:center;gap:clamp(8px,3vw,18px);margin:26px 0 22px;perspective:900px}
.cd{width:clamp(84px,24vw,128px);aspect-ratio:5/7;border:0;padding:0;background:none;cursor:pointer;transition:transform .35s,opacity .35s}
.cd:nth-child(1){transform:rotate(-7deg) translateY(6px)}.cd:nth-child(3){transform:rotate(7deg) translateY(6px)}
.cd:hover{transform:translateY(-6px)}
.cd .in{position:relative;display:block;width:100%;height:100%;transform-style:preserve-3d;transition:transform .7s cubic-bezier(.3,.7,.2,1)}
.cd.flip .in{transform:rotateY(180deg)}
.cd .f,.cd .b{position:absolute;inset:0;border-radius:10px;-webkit-backface-visibility:hidden;backface-visibility:hidden;display:grid;place-items:center}
.cd .f{background:var(--plum);border:1px solid var(--gold);box-shadow:inset 0 0 0 5px var(--plum),inset 0 0 0 6px rgba(200,150,46,.7),0 10px 22px rgba(59,36,51,.28)}
.cd .f b{font-family:Yesteryear,cursive;font-weight:400;font-size:clamp(30px,8vw,44px);color:var(--gold)}
.cd .f::before,.cd .f::after{content:"\\2726";position:absolute;color:var(--gold);font-size:12px}.cd .f::before{top:9px;left:10px}.cd .f::after{bottom:9px;right:10px}
.cd .b{transform:rotateY(180deg);background:#fff;border:1px solid var(--gold);box-shadow:0 10px 22px rgba(59,36,51,.2);padding:8px;align-content:center;gap:4px}
.cd .b strong{font-family:Lora,Georgia,serif;font-size:clamp(17px,4.6vw,24px);line-height:1.05;color:#1f1a17}.cd .b small{font:600 9px/1.3 system-ui,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:var(--gold)}
.cards.done .cd:not(.flip){opacity:.35;filter:grayscale(.6);pointer-events:none}
.cards.done .cd.flip{transform:translateY(-4px) scale(1.06)}
.dw-r{min-height:0}.dw-r p{margin:8px 0 0}
.dw-r form{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}.dw-r input[type=email]{flex:1;min-width:180px;padding:12px;border:2px solid var(--gold);border-radius:10px;font:inherit;font-size:16px}
.dw .go{display:block;width:100%;margin-top:16px;padding:15px;border:0;border-radius:10px;background:#1f1a17;color:#fff;font:600 13px/1 system-ui,sans-serif;letter-spacing:.2em;text-transform:uppercase;cursor:pointer;text-decoration:none}
.dw .go.ok{background:var(--blue)}
.dw-code{display:flex;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap;margin:14px 0 0!important;padding:14px;border:2px dashed var(--gold);border-radius:12px;background:#fff}
.dw-code span{font:600 11px/1 system-ui,sans-serif;letter-spacing:.24em;text-transform:uppercase;color:#8a7a6c}.dw-code b{font-family:Lora,Georgia,serif;font-size:28px;letter-spacing:.08em;color:#1f1a17}
.dw-code .cp{min-height:44px;padding:0 16px;border:1px solid var(--plum);border-radius:999px;background:none;font:600 13px/1 system-ui,sans-serif;color:var(--plum);cursor:pointer}
@media (prefers-reduced-motion:reduce){#draw,.dw,.cd,.cd .in{transition:none}}
"""

JS = r"""
document.querySelectorAll('.rk-v').forEach(function(v){var t=v.querySelector('.rk-t'),its=[].slice.call(t.children),now=v.parentNode.querySelector('.rk-now');
var half=0,x=0,dir=+v.dataset.dir||-1,sp=.35,run=true,drag=null,last=performance.now(),cur=null,red=matchMedia('(prefers-reduced-motion: reduce)').matches;if(red)return;
function size(){var n=its.length/3;half=its[n].offsetLeft-its[0].offsetLeft}size();addEventListener('resize',size);if(dir>0)x=-half;
function paint(){var c=v.getBoundingClientRect().width/2,best=1e9,bi=null;its.forEach(function(el){var r=el.offsetLeft+el.offsetWidth/2+x,d=Math.abs(r-c),k=Math.max(0,1-d/(Math.max(el.offsetWidth,120)*1.3));
el.style.transform='scale('+(1+.38*k).toFixed(3)+')';el.style.zIndex=Math.round(k*10);el.style.filter=k<.05?'saturate(.85)':'';if(d<best){best=d;bi=el}});
if(bi!==cur){if(cur)cur.classList.remove('on');cur=bi;bi.classList.add('on');now.querySelector('b').textContent=bi.dataset.n;now.querySelector('span').textContent=bi.dataset.p}}
function step(ts){var dt=Math.min(50,ts-last);last=ts;if(run&&!drag)x+=dir*sp*dt/16;if(x<=-half)x+=half;if(x>0)x-=half;t.style.transform='translateX('+x+'px)';paint();requestAnimationFrame(step)}
v.addEventListener('mouseenter',function(){run=false});v.addEventListener('mouseleave',function(){run=true});
v.addEventListener('focusin',function(){run=false});v.addEventListener('focusout',function(){run=true});
v.addEventListener('pointerdown',function(e){drag={x:e.clientX,x0:x,m:0}});
addEventListener('pointermove',function(e){if(!drag)return;var d=e.clientX-drag.x;drag.m=Math.max(drag.m,Math.abs(d));x=drag.x0+d});
addEventListener('pointerup',function(){if(drag){var m=drag.m;setTimeout(function(){drag=null},0);if(m>6)v.dataset.dragged=1;else delete v.dataset.dragged}});
v.addEventListener('click',function(e){if(v.dataset.dragged){e.preventDefault();delete v.dataset.dragged}},true);
requestAnimationFrame(step)});
"""

DRAW_JS = r"""
(function(){var d=document.getElementById('draw');if(!d)return;var K='cp_draw_v1';try{if(localStorage.getItem(K))return}catch(e){}
var prev=null,shown=false;function open(){if(shown)return;shown=true;try{localStorage.setItem(K,'1')}catch(e){}prev=document.activeElement;d.hidden=false;
requestAnimationFrame(function(){d.classList.add('in')});d.querySelector('.dw').focus();if(window.gtag)gtag('event','lucky_draw_open')}
function close(){d.classList.remove('in');setTimeout(function(){d.hidden=true;if(prev&&prev.focus)prev.focus()},350)}
setTimeout(open,7000);addEventListener('scroll',function s(){if(scrollY>innerHeight*1.2){open();removeEventListener('scroll',s)}},{passive:true});
d.addEventListener('click',function(e){if(e.target===d)close()});d.querySelector('.x').addEventListener('click',close);
d.querySelector('#dw-go').addEventListener('click',function(){close()});
addEventListener('keydown',function(e){if(d.hidden)return;if(e.key==='Escape')close();if(e.key==='Tab'){var f=[].slice.call(d.querySelectorAll('button,a,input')).filter(function(n){return n.offsetParent&&!n.disabled});
var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});
var cp=d.querySelector('.cp');if(cp)cp.addEventListener('click',function(){try{navigator.clipboard.writeText(cp.dataset.c);cp.textContent='Copied'}catch(e){}});
var cs=d.querySelector('.cards'),r=d.querySelector('.dw-r'),go=d.querySelector('#dw-go');
[].forEach.call(cs.children,function(c){c.addEventListener('click',function(){if(cs.classList.contains('done'))return;c.classList.add('flip');cs.classList.add('done');
[].forEach.call(cs.children,function(o){o.disabled=o!==c});setTimeout(function(){r.hidden=false;go.textContent=go.dataset.after;go.classList.add('ok');if(go.dataset.href){go.outerHTML='<a class="go ok" id="dw-go" href="'+go.dataset.href+'" data-etsy="lucky-draw">'+go.dataset.after+'</a>'}
r.focus()},650);if(window.gtag)gtag('event','lucky_draw_pick')})})})();
"""


def draw(premio, mailerlite_action):
    """Ventana del Lucky Draw. premio = dict(front, small, text, after, href|None, form=bool)."""
    if not premio:
        return ''
    form = ''
    if premio.get('form') and mailerlite_action:
        form = (f'<form action="{E(mailerlite_action)}" method="post" target="cp_dw" onsubmit="var f=this;setTimeout(function(){{f.style.display=\'none\';var o=document.getElementById(\'dw-ok\');o.hidden=false;var g=document.getElementById(\'dw-go\');if(g)g.style.display=\'none\'}},600);if(window.gtag)gtag(\'event\',\'sign_up\',{{method:\'lucky_draw\'}})">'
                '<input type="email" name="fields[email]" required placeholder="Your email" aria-label="Your email"><input type="hidden" name="fields[language]" value="en">'
                '<input type="hidden" name="ml-submit" value="1"><input type="hidden" name="anticsrf" value="true">'
                '<button class="btn" type="submit" style="border:0;cursor:pointer">Send it</button></form>'
                '<iframe name="cp_dw" title="newsletter" hidden></iframe>')
        if premio.get('code'):
            form += (f'<div id="dw-ok" hidden><p class="dw-code"><span>Your code</span><b>{E(premio["code"])}</b>'
                     f'<button type="button" class="cp" data-c="{E(premio["code"])}">Copy</button></p><p>{E(premio["done"])}</p>'
                     f'<a class="go ok" href="{E(premio["shop"])}" data-etsy="lucky-draw">Shop on Etsy \u2192</a></div>')
        else:
            form += '<p id="dw-ok" hidden><b>Done!</b> Check your inbox in a minute.</p>'
    card = ('<button class="cd" type="button" aria-label="Pick card {n}"><span class="in"><span class="f"><b>CP</b></span>'
            f'<span class="b"><strong>{E(premio["front"])}</strong><small>{E(premio["small"])}</small></span></span></button>')
    href = f' data-href="{E(premio["href"])}"' if premio.get('href') else ''
    return (f'<div id="draw" role="dialog" aria-modal="true" aria-labelledby="dw-h" hidden><div class="dw" tabindex="-1">'
            '<button class="x" type="button" aria-label="Close">&times;</button>'
            '<p class="dw-k">Cozy Paws &middot; The lucky draw</p><h2 id="dw-h">Good taste.<i>Better luck.</i></h2>'
            '<p class="dw-s">Three cards, one little surprise. Pick one.</p>'
            '<div class="cards">' + ''.join(card.replace('{n}', str(i)) for i in (1, 2, 3)) + '</div>'
            f'<div class="dw-r" hidden tabindex="-1" aria-live="polite"><p>{premio["text"]}</p>{form}</div>'
            f'<button class="go" id="dw-go" type="button" data-after="{E(premio["after"])}"{href}>Just browsing</button>'
            '</div></div>')
