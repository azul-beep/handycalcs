"""Perchero animado y "Lucky Draw" de la portada de Cozy Paws.

Diseño tomado del reel que mandó Azu (8 dic 2026, tienda vintage-rack de Whop): una barra fina de punta a punta
con la ropa real de la tienda colgada en perchas, que corre despacio; la prenda del centro se agranda.
Y una ventana con 3 cartas: tocás una, se da vuelta y muestra el premio.
Las fotos salen de data/etsy-img/ (las que tienen fondo blanco liso se recortan solas, sin fondo).
"""
import hashlib
import html
import json
import os

E = html.escape
ROPA = ('sweatshirt', 'hoodie', 'shirt', 'tee', 'crewneck', 'sweater', 'tote')
MAX = 10


def _fondo_blanco(im):
    w, h = im.size
    return all(min(im.getpixel(p)) > 242 for p in [(3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4)])


def _recorte(src, dst):
    """Saca el fondo blanco que toca los bordes y recorta justo a la prenda. Devuelve (ancho, alto) o None."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(src).convert('RGB')
    if not _fondo_blanco(im):
        return None
    w, h = im.size
    mark = im.copy()
    for xy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if min(mark.getpixel(xy)) > 238:
            ImageDraw.floodfill(mark, xy, (255, 0, 255), thresh=14)
    r, g, b = mark.split()
    from PIL import ImageChops
    fucsia = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 if v == 255 else 0), g.point(lambda v: 255 if v == 0 else 0)),
                                 b.point(lambda v: 255 if v == 255 else 0))
    alpha = fucsia.point(lambda v: 0 if v else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    bb = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
    if not bb:
        return None
    im.putalpha(alpha)
    im = im.crop(bb)
    im.thumbnail((520, 520), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=86)
    return im.size


def _huella(src):
    """Huella chica del dibujo del centro, para no colgar dos veces el mismo diseño."""
    from PIL import Image
    im = Image.open(src).convert('L')
    w, h = im.size
    c = Image.open(src).convert('RGB').crop((int(w * .3), int(h * .25), int(w * .7), int(h * .65)))
    color = c.resize((1, 1), Image.BOX).getpixel((0, 0))
    im = im.crop((int(w * .3), int(h * .25), int(w * .7), int(h * .65))).resize((8, 8))
    px = list(im.getdata())
    m = sum(px) / len(px)
    return sum(1 << i for i, v in enumerate(px) if v > m), color


def prendas(prods, data, out):
    os.makedirs(os.path.join(out, 'img', 'rack'), exist_ok=True)
    elegidas, huellas = [], []
    for p in prods:
        if not p['sku'].startswith('e-') or not any(k in p['short'].lower() for k in ROPA):
            continue
        src = os.path.join(data, 'img', p['imagen'])
        if not os.path.exists(src):
            continue
        hu = _huella(src)
        if any(bin(hu[0] ^ o[0]).count('1') < 14 and sum(abs(a - b) for a, b in zip(hu[1], o[1])) < 24 for o in huellas):
            continue
        dst = os.path.join(out, 'img', 'rack', p['sku'] + '.webp')
        size = _recorte(src, dst)
        if not size:
            continue
        huellas.append(hu)
        elegidas.append((p, size))
        if len(elegidas) >= MAX:
            break
    return elegidas


HANGER = ('<svg class="hg" viewBox="0 0 120 60" aria-hidden="true"><path d="M60 30V18a8 8 0 1 1 8-8" fill="none" stroke="#9a8f86" stroke-width="3" stroke-linecap="round"/>'
          '<path d="M60 30L8 54h104z" fill="none" stroke="#9a8f86" stroke-width="3" stroke-linejoin="round"/></svg>')


def block(prods, data, out, shop):
    items = prendas(prods, data, out)
    if len(items) < 4:
        return ''
    li = ''
    for p, (w, h) in items:
        tote = 'tote' in p['short'].lower()  # la bolsa cuelga de sus manijas, sin percha
        li += (f'<a class="hang{" tote" if tote else ""}" href="/p/{p["slug"]}/" data-n="{E(p["short"])}" data-p="${E(p["precio"])}">{"" if tote else HANGER}'
               f'<img src="/img/rack/{p["sku"]}.webp" alt="{E(p["short"])}" width="{w}" height="{h}" loading="lazy" draggable="false">'
               f'<span class="tag">${E(p["precio"])}</span></a>')
    copia = li.replace('<a class="hang', '<a aria-hidden="true" tabindex="-1" class="hang')
    return f'''<section class="rack" aria-label="The rack: our pet-lover apparel">
<p class="rk-k">The rack</p><h2 class="rk-h">Fresh off the hanger</h2>
<div class="rk-v"><div class="rk-rod"></div><div class="rk-t">{li}{copia * 2}</div></div>
<p class="rk-now" aria-live="polite"><b></b> <span></span></p>
<p class="rk-cta"><a href="{E(shop)}" data-etsy="rack">Browse the whole rack on Etsy →</a></p>
</section>'''


CSS = """
.rack{width:100vw;margin:34px 0 10px calc(50% - 50vw);background:#FFFDF8;border-block:1px solid var(--line);padding:34px 0 26px;text-align:center;overflow:hidden}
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
(function(){var v=document.querySelector('.rk-v');if(!v)return;var t=v.querySelector('.rk-t'),its=[].slice.call(t.children),now=document.querySelector('.rk-now');
var half=0,x=0,sp=.35,run=true,drag=null,last=performance.now(),cur=null,red=matchMedia('(prefers-reduced-motion: reduce)').matches;if(red)return;
function size(){var n=its.length/3;half=its[n].offsetLeft-its[0].offsetLeft}size();addEventListener('resize',size);
function paint(){var c=v.getBoundingClientRect().width/2,best=1e9,bi=null;its.forEach(function(el){var r=el.offsetLeft+el.offsetWidth/2+x,d=Math.abs(r-c),k=Math.max(0,1-d/(el.offsetWidth*1.3));
el.style.transform='scale('+(1+.38*k).toFixed(3)+')';el.style.zIndex=Math.round(k*10);el.style.filter=k<.05?'saturate(.85)':'';if(d<best){best=d;bi=el}});
if(bi!==cur){if(cur)cur.classList.remove('on');cur=bi;bi.classList.add('on');now.querySelector('b').textContent=bi.dataset.n;now.querySelector('span').textContent=bi.dataset.p}}
function step(ts){var dt=Math.min(50,ts-last);last=ts;if(run&&!drag)x-=sp*dt/16;if(x<=-half)x+=half;if(x>0)x-=half;t.style.transform='translateX('+x+'px)';paint();requestAnimationFrame(step)}
v.addEventListener('mouseenter',function(){run=false});v.addEventListener('mouseleave',function(){run=true});
v.addEventListener('focusin',function(){run=false});v.addEventListener('focusout',function(){run=true});
v.addEventListener('pointerdown',function(e){drag={x:e.clientX,x0:x,m:0}});
addEventListener('pointermove',function(e){if(!drag)return;var d=e.clientX-drag.x;drag.m=Math.max(drag.m,Math.abs(d));x=drag.x0+d});
addEventListener('pointerup',function(){if(drag){var m=drag.m;setTimeout(function(){drag=null},0);if(m>6)v.dataset.dragged=1;else delete v.dataset.dragged}});
v.addEventListener('click',function(e){if(v.dataset.dragged){e.preventDefault();delete v.dataset.dragged}},true);
requestAnimationFrame(step)})();
"""

DRAW_JS = r"""
(function(){var d=document.getElementById('draw');if(!d)return;var K='cp_draw_v1';try{if(localStorage.getItem(K))return}catch(e){}
var prev=null,shown=false,pend=false;function busy(){var c=document.getElementById('cc');return c&&c.style.display==='block'}
addEventListener('cc-done',function(){if(pend)setTimeout(open,3000)});
function open(){if(shown)return;if(busy()){pend=true;return}shown=true;try{localStorage.setItem(K,'1')}catch(e){}prev=document.activeElement;d.hidden=false;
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
