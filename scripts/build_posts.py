#!/usr/bin/env python3
"""Buat gambar posting IG / TikTok / Threads untuk "It's Nyusu Time".

Pakai:  python3 scripts/build_posts.py              (semua, render PNG)
        python3 scripts/build_posts.py --no-render  (HTML saja)

Hasil:  posts/feed-4x5/*.png    1080x1350  (feed IG, Threads)
        posts/story-9x16/*.png  1080x1920  (TikTok, Reels, Story)
        posts/src/*.html        sumber yang bisa diedit lalu dirender ulang

Butuh: font di fonts/, foto di images/, logo di logo-final/, dan google-chrome.
"""
import math
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "posts"
SRC = OUT / "src"

# ---- data jualan: ubah di sini kalau harga / kontak berubah -----------------
HARGA_PASTEUR = "26.000"
HARGA_RAW = "25.000"
WA = "0856-9197-7176"
HANDLE = "@its_nyusutime"
ONGKIR_GRATIS = "Citra Raya"  # area gratis ongkir; di luar area ongkir menyesuaikan jarak

# ---- palet dari logo --------------------------------------------------------
HITAM = "#1A1A1A"
KREM = "#F6F0E4"
PINK = "#F08A93"

FORMATS = {
    "feed-4x5": (1080, 1350),
    "story-9x16": (1080, 1920),
}

# path relatif dari posts/src/
IMG = "../../images/"
LOGO = "../../logo-final/its-nyusu-time-logo.png"
FONTS = "../../fonts/"

# ---- ikon (SVG inline) ------------------------------------------------------
ICON_WA = (
    '<svg viewBox="0 0 32 32"><path d="M16 3.5C9.1 3.5 3.5 9 3.5 15.9c0 2.4.7 4.6 1.9 6.5L3.5 28.5l6.3-1.8'
    'c1.8 1 3.9 1.6 6.2 1.6 6.9 0 12.5-5.6 12.5-12.4S22.9 3.5 16 3.5z" fill="none" stroke="currentColor" stroke-width="2.6"'
    ' stroke-linejoin="round"/><g transform="translate(8.6 8.6) scale(.62)"><path fill="currentColor" d="M6.62 10.79c1.44'
    ' 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1'
    ' 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z"/></g></svg>'
)
ICON_IG = (
    '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2.8"><rect x="5" y="5" width="22" height="22"'
    ' rx="6.5"/><circle cx="16" cy="16" r="5.2"/><circle cx="22.6" cy="9.4" r="1.4" fill="currentColor" stroke="none"/></svg>'
)
ICON_TT = (
    '<svg viewBox="0 0 32 32"><path fill="currentColor" d="M21.6 4h-4.3v15.9a3.7 3.7 0 1 1-3.7-3.7c.4 0 .8.1 1.1.2v-4.4'
    'a8 8 0 1 0 6.9 7.9v-8a10.2 10.2 0 0 0 5.9 1.9V9.5A5.9 5.9 0 0 1 21.6 4z"/></svg>'
)
ICON_TH = (
    '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2.7" stroke-linecap="round"><path d="M21.5 '
    '14.6c-.4-3.6-2.6-5.5-5.7-5.5-2.3 0-4 1-5 2.6"/><path d="M21.6 14.8c-3.8-.9-9.2-.6-9.2 3.1 0 3.6 6.5 3.8 8.4.6 1.3-2.2'
    ' 1.2-5.4 1-6.5"/><path d="M21.7 15.2c3.3 1.5 4.6 4.7 3.2 7.6-1.7 3.5-5.3 5.2-9 5.2C9.2 28 5 23.4 5 16S9.2 4 15.9 4c5.3'
    ' 0 8.9 2.7 10.3 7.1"/></svg>'
)


# ---- motif bercak sapi -------------------------------------------------------
def blob_path(cx, cy, r, rng, n=9):
    """bentuk bercak organik: titik polar acak dihaluskan Catmull-Rom"""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.18, 0.18)
        rr = r * rng.uniform(0.7, 1.05)
        pts.append((cx + rr * math.cos(a), cy + rr * 0.82 * math.sin(a)))
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + "Z"


def spots(w, h, seed, spec):
    """spec: daftar (fx, fy, r) — posisi relatif kanvas (0..1), r dalam px"""
    rng = random.Random(seed)
    paths = []
    for fx, fy, r in spec:
        rot = rng.uniform(0, 180)
        cx, cy = fx * w, fy * h
        paths.append(f'<path d="{blob_path(cx, cy, r, rng)}" transform="rotate({rot:.0f} {cx:.0f} {cy:.0f})"/>')
    return f'<svg class="spots" viewBox="0 0 {w} {h}" fill="{HITAM}">{"".join(paths)}</svg>'


# ---- komponen ---------------------------------------------------------------
def ongkir():
    return (f'<div class="ongkir"><span class="moto">🛵</span><b>GRATIS ONGKIR</b> area {ONGKIR_GRATIS}'
            f'<span class="dot">·</span>luar area ongkir sesuai jarak</div>')


def footer():
    return f"""
<div class="contact">{ongkir()}
<div class="footer">
  <div class="ci">
    <span class="ic">{ICON_WA}</span>
    <div class="ct"><small>WhatsApp / Order</small><b>{WA}</b></div>
  </div>
  <div class="sep"></div>
  <div class="ci">
    <span class="ic">{ICON_IG}</span><span class="ic">{ICON_TT}</span><span class="ic">{ICON_TH}</span>
    <div class="ct"><small>Instagram · TikTok · Threads</small><b>{HANDLE}</b></div>
  </div>
</div></div>"""


def price_card(kind):
    if kind == "pasteur":
        return f"""
<div class="pcard dark">
  <div class="ptag">MATANG</div>
  <div class="pname">Susu Sapi<br><span>Pasteurisasi</span></div>
  <div class="price"><span class="rp">Rp</span>{HARGA_PASTEUR}</div>
  <div class="per">per liter</div>
</div>"""
    return f"""
<div class="pcard pink">
  <div class="ptag">MENTAH</div>
  <div class="pname">Susu Sapi<br><span>Raw Milk</span></div>
  <div class="price"><span class="rp">Rp</span>{HARGA_RAW}</div>
  <div class="per">per liter*</div>
</div>"""


def sticker(img, cls=""):
    return f'<div class="sticker {cls}"><img src="{IMG}{img}"></div>'


BADGES = [("1L", "Kemasan 1 Liter"), ("✓", "Fresh setiap hari"), ("COD", "Bisa antar / COD")]


def badges():
    return '<div class="badges">' + "".join(
        f'<div class="badge"><span class="bi">{i}</span>{t}</div>' for i, t in BADGES
    ) + "</div>"


NOTE = '<div class="note">*Raw milk (susu mentah) <b>wajib direbus dulu</b> sebelum diminum.</div>'


# ---- CSS dasar ---------------------------------------------------------------
def base_css(w, h):
    return f"""
@font-face{{font-family:'Lilita';src:url({FONTS}LilitaOne-Regular.ttf)}}
@font-face{{font-family:'Pacifico';src:url({FONTS}Pacifico-Regular.ttf)}}
@font-face{{font-family:'Baloo';src:url({FONTS}Baloo2-wght.ttf);font-weight:400 800}}
:root{{--ink:{HITAM};--cream:{KREM};--pink:{PINK};--W:{w}px;--H:{h}px}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{w}px;height:{h}px;overflow:hidden;background:var(--cream)}}
.canvas{{position:relative;width:{w}px;height:{h}px;overflow:hidden;font-family:'Baloo';color:var(--ink);
  background:radial-gradient(circle at 50% 38%,#fffdf8 0,var(--cream) 62%)}}
.spots{{position:absolute;inset:0;width:100%;height:100%;z-index:0}}
.content{{position:relative;z-index:1;width:100%;height:100%;display:flex;flex-direction:column;align-items:center}}
.content>*{{flex-shrink:0}}

.outline{{font-family:'Lilita';font-weight:400;color:#fff;-webkit-text-stroke:12px var(--ink);paint-order:stroke fill;
  text-shadow:9px 9px 0 var(--ink);letter-spacing:1px;line-height:.95}}
.script{{font-family:'Pacifico';color:var(--pink);-webkit-text-stroke:8px var(--ink);paint-order:stroke fill;
  text-shadow:5px 5px 0 var(--ink)}}

.sticker{{border:6px solid var(--ink);border-radius:30px;box-shadow:12px 12px 0 var(--ink);overflow:hidden;background:#fff}}
.sticker img{{display:block;width:100%;height:100%;object-fit:cover}}

.pcard{{position:relative;border:6px solid var(--ink);border-radius:30px;padding:46px 28px 26px;text-align:center}}
.pcard.dark{{background:var(--ink);color:#fff;box-shadow:12px 12px 0 var(--pink)}}
.pcard.pink{{background:var(--pink);color:var(--ink);box-shadow:12px 12px 0 var(--ink)}}
.ptag{{position:absolute;top:-26px;left:50%;transform:translateX(-50%) rotate(-3deg);font-family:'Lilita';font-size:30px;
  letter-spacing:2px;padding:6px 22px;border:5px solid var(--ink);border-radius:999px;white-space:nowrap}}
.dark .ptag{{background:var(--pink);color:var(--ink)}}
.pink .ptag{{background:#fff;color:var(--ink)}}
.pname{{font-weight:700;font-size:28px;line-height:1.05}}
.pname span{{font-family:'Lilita';font-weight:400;font-size:44px;display:block;margin-top:4px}}
.price{{font-family:'Lilita';font-size:92px;line-height:1;margin-top:12px;white-space:nowrap}}
.price .rp{{font-size:40px;vertical-align:top;margin-right:6px;position:relative;top:10px}}
.per{{font-weight:700;font-size:26px;margin-top:2px;opacity:.85}}

.badges{{display:flex;gap:16px;justify-content:center;flex-wrap:wrap}}
.badge{{display:flex;align-items:center;gap:12px;background:#fff;border:5px solid var(--ink);border-radius:999px;
  padding:6px 22px 6px 6px;font-weight:800;font-size:26px;box-shadow:6px 6px 0 var(--ink);white-space:nowrap}}
.bi{{display:grid;place-items:center;min-width:52px;height:52px;padding:0 8px;border-radius:999px;background:var(--ink);
  color:#fff;font-family:'Lilita';font-weight:400;font-size:24px}}
.note{{font-size:24px;font-weight:600;text-align:center}}
.note b{{font-weight:800;background:var(--pink);padding:0 8px;border-radius:8px}}

.contact{{width:100%;display:flex;flex-direction:column;align-items:center}}
.ongkir{{position:relative;z-index:2;margin-bottom:-12px;background:var(--pink);color:var(--ink);border:5px solid var(--ink);
  border-radius:999px;padding:5px 26px 7px;font-weight:700;font-size:24px;white-space:nowrap;transform:rotate(-1.2deg);
  box-shadow:5px 5px 0 var(--ink)}}
.ongkir b{{font-family:'Lilita';font-weight:400;font-size:28px;letter-spacing:.5px;margin-right:4px}}
.ongkir .moto{{margin-right:8px}}
.ongkir .dot{{margin:0 10px;font-weight:800}}
.contact .footer{{padding-top:28px}}
.footer{{display:flex;align-items:center;justify-content:center;gap:24px;width:100%;background:var(--ink);color:#fff;
  border-radius:28px;padding:18px 34px;box-shadow:0 0 0 6px #fff,10px 10px 0 6px var(--pink)}}
.ci{{display:flex;align-items:center;gap:10px}}
.ic{{display:grid;place-items:center;width:58px;height:58px;border-radius:50%;background:var(--pink);color:var(--ink)}}
.ic svg{{width:38px;height:38px}}
.ct{{display:flex;flex-direction:column;line-height:1.05;margin-left:6px}}
.ct small{{font-size:19px;font-weight:600;opacity:.75}}
.ct b{{font-family:'Lilita';font-weight:400;font-size:36px;letter-spacing:.5px;white-space:nowrap}}
.sep{{width:3px;align-self:stretch;background:rgba(255,255,255,.25);border-radius:2px}}
"""


def page(w, h, css, body, spot_svg):
    return f"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<style>{base_css(w, h)}{css}</style></head>
<body><div class="canvas">{spot_svg}<div class="content">{body}</div></div></body></html>"""


# ---- slide 1: poster harga utama --------------------------------------------
def poster(w, h, v):
    css = """
.content{padding:54px 70px 60px;justify-content:space-between}
.ph{display:flex;align-items:center;gap:26px;width:100%}
.ph .logo{width:250px;height:250px;flex:none;filter:drop-shadow(8px 8px 0 rgba(26,26,26,.18))}
.ph-text{flex:1}
.ph .script{font-size:44px;line-height:1.3}
.ph h1{font-size:104px;margin-top:2px}
.ph .sub{font-size:30px;font-weight:700;margin-top:14px;line-height:1.15}
.collage{position:relative;width:100%;height:330px}
.collage .sticker{position:absolute}
.collage .a{left:0;top:30px;width:330px;height:270px;transform:rotate(-5deg)}
.collage .b{left:300px;top:0;width:340px;height:310px;transform:rotate(2deg);z-index:2}
.collage .c{right:0;top:28px;width:330px;height:275px;transform:rotate(4deg)}
.prices{display:flex;gap:40px;width:100%;margin-top:14px}
.prices .pcard{flex:1}
""" + ("""
.content{padding:96px 80px 270px}
.ph{flex-direction:column;text-align:center;gap:4px}
.ph .logo{width:250px;height:250px}
.ph .script{font-size:46px}
.ph h1{font-size:104px;white-space:nowrap}
.ph .sub{margin-top:10px}
.collage{height:390px}
.collage .a{left:-10px;top:44px;width:340px;height:300px}
.collage .b{left:250px;top:0;width:420px;height:370px}
.collage .c{right:-10px;top:50px;width:340px;height:300px}
.pcard{padding:52px 24px 28px}
.badges{gap:12px}
.badge{font-size:22px;padding-right:16px;gap:8px}
.bi{min-width:46px;height:46px;font-size:21px}
""" if v else "")
    body = f"""
<header class="ph">
  <img class="logo" src="{LOGO}">
  <div class="ph-text">
    <div class="script">Fresh setiap hari!</div>
    <h1 class="outline">SUSU SAPI SEGAR</h1>
    <div class="sub">Asli dari peternakan, dalam kemasan 1 liter</div>
  </div>
</header>
<div class="collage">{sticker('7.jpeg','a')}{sticker('13.jpeg','b')}{sticker('9.jpeg','c')}</div>
<div class="prices">{price_card('pasteur')}{price_card('raw')}</div>
{badges()}
{NOTE}
{footer()}"""
    sp = [(0.02, 0.05, 110), (0.98, 0.02, 150), (1.0, 0.45, 90), (0.0, 0.62, 80), (0.06, 1.0, 140), (0.96, 0.99, 120)]
    if v:
        sp += [(0.5, 1.03, 120), (0.28, 0.98, 70), (0.74, 0.97, 60)]
    return page(w, h, css, body, spots(w, h, 11, sp))


# ---- slide 2: carousel hook ---------------------------------------------------
def hook(w, h, v):
    css = """
.content{padding:70px 70px 60px;justify-content:space-between}
.hero{position:relative;width:100%;height:500px;margin-top:6px}
.hero .sticker{position:absolute;right:10px;top:0;width:680px;height:470px;transform:rotate(3deg)}
.hero .logo{position:absolute;left:-10px;bottom:-20px;width:340px;height:340px;transform:rotate(-8deg);z-index:2;
  filter:drop-shadow(10px 10px 0 rgba(26,26,26,.25))}
.title{text-align:center}
.title .script{font-size:72px;line-height:1.1}
.title h1{font-size:150px;margin-top:-4px;white-space:nowrap}
.lead{font-size:40px;font-weight:700;text-align:center;line-height:1.2}
.lead b{display:inline-block;margin-top:10px;background:var(--pink);padding:2px 16px;border-radius:14px;border:4px solid var(--ink);
  box-shadow:5px 5px 0 var(--ink)}
.swipe{font-family:'Lilita';font-size:36px;background:#fff;border:5px solid var(--ink);border-radius:999px;padding:6px 30px;
  box-shadow:6px 6px 0 var(--ink)}
""" + ("""
.content{padding:120px 80px 300px}
.hero{height:680px}
.hero .sticker{width:800px;height:580px;right:-10px}
.hero .logo{width:420px;height:420px;bottom:-10px}
.title .script{font-size:90px}
.title h1{white-space:normal;font-size:172px}
""" if v else "")
    body = f"""
<div class="hero">{sticker('13.jpeg')}<img class="logo" src="{LOGO}"></div>
<div class="title"><div class="script">It's</div><h1 class="outline">NYUSU TIME!</h1></div>
<div class="lead">Susu sapi segar literan,<br><b>sekarang bisa dipesan!</b></div>
{badges()}
<div class="swipe">Geser buat lihat harga &rarr;</div>
{footer()}"""
    sp = [(0.0, 0.03, 120), (0.55, -0.02, 90), (1.0, 0.6, 110), (0.0, 0.7, 100), (0.95, 1.0, 130), (0.1, 1.0, 90)]
    if v:
        sp += [(0.5, 1.02, 110)]
    return page(w, h, css, body, spots(w, h, 22, sp))


# ---- slide 3: produk & harga ---------------------------------------------------
def produk(w, h, v):
    css = """
.content{padding:56px 60px 60px;justify-content:space-between}
.head{text-align:center}
.head .script{font-size:46px;line-height:1.3}
.head h1{font-size:96px}
.cards{display:flex;gap:44px;width:100%}
.prod{flex:1;display:flex;flex-direction:column;border:6px solid var(--ink);border-radius:32px;overflow:hidden;
  box-shadow:12px 12px 0 var(--ink);background:#fff}
.prod.dark{box-shadow:12px 12px 0 var(--pink)}
.prod .ph{height:330px;border-bottom:6px solid var(--ink)}
.prod .ph img{width:100%;height:100%;object-fit:cover;display:block}
.prod .info{position:relative;flex:1;padding:44px 24px 26px;text-align:center}
.prod.dark .info{background:var(--ink);color:#fff}
.prod.pink .info{background:var(--pink)}
.prod .ptag{top:-28px}
.prod.dark .ptag{background:var(--pink);color:var(--ink)}
.prod.pink .ptag{background:#fff}
.prod .desc{font-size:24px;font-weight:600;line-height:1.2;margin-top:12px}
.prod .desc b{font-weight:800}
.prod .price{font-size:84px}
""" + ("""
.content{padding:110px 80px 300px}
.head h1{font-size:110px}
.cards{flex-direction:column;gap:56px}
.prod{flex-direction:row;height:540px}
.prod .ph{height:auto;width:380px;border-bottom:none;border-right:6px solid var(--ink)}
.prod .info{display:flex;flex-direction:column;justify-content:center;padding:30px 26px}
.prod .ptag{top:26px;left:auto;right:22px;transform:rotate(4deg)}
.prod .pname{text-align:left;margin-top:30px}
.prod .info{text-align:left}
.prod .price{font-size:96px}
""" if v else "")

    def prod(kind, img, tag, name, price, desc):
        return f"""
<div class="prod {kind}">
  <div class="ph"><img src="{IMG}{img}"></div>
  <div class="info">
    <div class="ptag">{tag}</div>
    <div class="pname">Susu Sapi<br><span>{name}</span></div>
    <div class="price"><span class="rp">Rp</span>{price}</div>
    <div class="per">per liter</div>
    <div class="desc">{desc}</div>
  </div>
</div>"""

    body = f"""
<div class="head"><div class="script">Pilih susumu!</div><h1 class="outline">2 PILIHAN SEGAR</h1></div>
<div class="cards">
{prod('dark', '7.jpeg', 'MATANG', 'Pasteurisasi', HARGA_PASTEUR, 'Sudah dipasteurisasi.<br>Praktis untuk diminum &amp; diolah.')}
{prod('pink', '9.jpeg', 'MENTAH', 'Raw Milk', HARGA_RAW, 'Murni tanpa proses.<br><b>Wajib direbus dulu</b> sebelum diminum.')}
</div>
{badges()}
{footer()}"""
    sp = [(0.0, 0.04, 120), (1.0, 0.05, 130), (0.0, 0.55, 70), (1.0, 0.7, 80), (0.04, 1.0, 120), (0.97, 1.0, 110)]
    if v:
        sp += [(0.5, 1.03, 120)]
    return page(w, h, css, body, spots(w, h, 33, sp))


# ---- slide 4: kenapa Nyusu Time -------------------------------------------------
def kenapa(w, h, v):
    css = """
.content{padding:56px 70px 60px;justify-content:space-between}
.head{text-align:center}
.head .script{font-size:46px;line-height:1.3}
.head h1{font-size:96px}
.photos{position:relative;width:100%;height:360px}
.photos .sticker{position:absolute;height:330px}
.photos .a{left:0;top:16px;width:460px;transform:rotate(-3deg)}
.photos .b{right:0;top:6px;width:460px;transform:rotate(3deg)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:26px;width:100%}
.pt{display:flex;align-items:center;gap:18px;background:#fff;border:5px solid var(--ink);border-radius:26px;padding:24px 20px;
  box-shadow:8px 8px 0 var(--ink)}
.pt .i{flex:none;display:grid;place-items:center;width:96px;height:96px;border-radius:50%;border:5px solid var(--ink);
  font-family:'Lilita';font-size:30px;background:var(--pink);color:var(--ink)}
.pt:nth-child(2) .i,.pt:nth-child(3) .i{background:var(--ink);color:#fff}
.pt h3{font-family:'Lilita';font-weight:400;font-size:36px;line-height:1}
.pt p{font-size:24px;font-weight:600;line-height:1.15;margin-top:6px}
""" + ("""
.content{padding:110px 80px 300px}
.head h1{font-size:110px}
.photos{height:540px}
.photos .a{left:-10px;top:0;width:580px;height:310px}
.photos .b{right:-10px;top:220px;width:580px;height:310px;z-index:2}
.pt{padding:18px 20px}
.grid{grid-template-columns:1fr;gap:22px}
.pt .i{width:90px;height:90px}
""" if v else "")
    pts = [
        ("ASLI", "Asli dari peternakan", "Susu sapi segar, langsung dari peternak."),
        ("FRESH", "Fresh setiap hari", "Stok baru setiap hari, bukan susu lama."),
        ("1L", "Kemasan 1 liter", "Pas buat keluarga, gampang disimpan di kulkas."),
        ("COD", "Bisa antar / COD", "Gratis ongkir area Citra Raya, luar area sesuai jarak."),
    ]
    grid = "".join(f'<div class="pt"><div class="i">{i}</div><div><h3>{t}</h3><p>{d}</p></div></div>' for i, t, d in pts)
    body = f"""
<div class="head"><div class="script">Kenapa harus</div><h1 class="outline">NYUSU TIME?</h1></div>
<div class="photos">{sticker('12.jpg','a')}{sticker('11.jpg','b')}</div>
<div class="grid">{grid}</div>
{footer()}"""
    sp = [(0.0, 0.05, 130), (1.0, 0.03, 120), (1.0, 0.5, 80), (0.0, 0.45, 70), (0.05, 1.0, 120), (0.96, 1.0, 120)]
    if v:
        sp += [(0.5, 1.03, 120)]
    return page(w, h, css, body, spots(w, h, 44, sp))


# ---- slide 5: cara order ---------------------------------------------------------
def order(w, h, v):
    css = """
.content{padding:56px 70px 64px;justify-content:space-between}
.top{display:flex;align-items:center;gap:24px;width:100%}
.top .logo{width:220px;height:220px;flex:none}
.top .script{font-size:46px;line-height:1.3}
.top h1{font-size:110px}
.steps{display:flex;flex-direction:column;gap:22px;width:100%}
.st{display:flex;align-items:center;gap:22px;background:#fff;border:5px solid var(--ink);border-radius:26px;padding:16px 24px;
  box-shadow:8px 8px 0 var(--ink)}
.st .n{flex:none;display:grid;place-items:center;width:84px;height:84px;border-radius:50%;background:var(--ink);color:#fff;
  font-family:'Lilita';font-size:50px;border:5px solid var(--ink)}
.st:nth-child(2) .n{background:var(--pink);color:var(--ink)}
.st h3{font-family:'Lilita';font-weight:400;font-size:38px;line-height:1}
.st p{font-size:24px;font-weight:600;margin-top:4px}
.big{width:100%;background:var(--ink);color:#fff;border:6px solid var(--ink);border-radius:34px;padding:30px 36px;
  box-shadow:14px 14px 0 var(--pink);text-align:center}
.big-ongkir{display:flex;justify-content:center;margin:-62px 0 18px}
.big-ongkir .ongkir{margin:0;font-size:26px}
.big .wa{display:flex;align-items:center;justify-content:center;gap:18px}
.big .ic{width:92px;height:92px}
.big .ic svg{width:60px;height:60px}
.big .num{font-family:'Lilita';font-size:84px;line-height:1;color:var(--pink)}
.big .lbl{font-size:26px;font-weight:700;opacity:.8;margin-bottom:10px}
.big .soc{display:flex;align-items:center;justify-content:center;gap:12px;margin-top:20px;padding-top:20px;
  border-top:3px dashed rgba(255,255,255,.3)}
.big .soc .ic{width:62px;height:62px;background:#fff}
.big .soc .ic svg{width:40px;height:40px}
.big .soc b{font-family:'Lilita';font-weight:400;font-size:50px;margin-left:10px}
.cta{font-family:'Lilita';font-size:46px;background:var(--pink);border:6px solid var(--ink);border-radius:999px;
  padding:10px 46px;box-shadow:8px 8px 0 var(--ink);transform:rotate(-2deg)}
""" + ("""
.content{padding:110px 80px 300px}
.top{flex-direction:column;text-align:center;gap:6px}
.top .logo{width:300px;height:300px}
.top h1{font-size:130px}
.big .num{font-size:92px}
""" if v else "")
    body = f"""
<div class="top"><img class="logo" src="{LOGO}">
  <div><div class="script">Gampang banget!</div><h1 class="outline">CARA ORDER</h1></div></div>
<div class="steps">
  <div class="st"><div class="n">1</div><div><h3>Chat WhatsApp kami</h3><p>Klik / simpan nomor di bawah ini.</p></div></div>
  <div class="st"><div class="n">2</div><div><h3>Pilih susu &amp; jumlah liter</h3><p>Pasteurisasi Rp{HARGA_PASTEUR} · Raw Milk Rp{HARGA_RAW}</p></div></div>
  <div class="st"><div class="n">3</div><div><h3>Diantar / COD</h3><p>Gratis ongkir area {ONGKIR_GRATIS}, luar area sesuai jarak.</p></div></div>
</div>
<div class="big">
  <div class="big-ongkir">{ongkir()}</div>
  <div class="lbl">WhatsApp / Order</div>
  <div class="wa"><span class="ic">{ICON_WA}</span><span class="num">{WA}</span></div>
  <div class="soc"><span class="ic">{ICON_IG}</span><span class="ic">{ICON_TT}</span><span class="ic">{ICON_TH}</span><b>{HANDLE}</b></div>
</div>
<div class="cta">ORDER SEKARANG!</div>"""
    sp = [(1.0, 0.04, 140), (0.0, 0.35, 70), (1.0, 0.45, 80), (0.0, 0.98, 130), (1.0, 1.0, 120)]
    if v:
        sp += [(0.5, 1.03, 120), (0.0, 0.03, 100)]
    return page(w, h, css, body, spots(w, h, 55, sp))


SLIDES = [
    ("01-poster-harga", poster),
    ("02-carousel-hook", hook),
    ("03-carousel-produk", produk),
    ("04-carousel-kenapa", kenapa),
    ("05-carousel-order", order),
]


def render(html_path, png_path, w, h):
    subprocess.run(
        ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
         "--allow-file-access-from-files", "--virtual-time-budget=8000", "--force-device-scale-factor=1",
         f"--window-size={w},{h}", f"--screenshot={png_path}", f"file://{html_path}"],
        check=True, capture_output=True, timeout=120,
    )


def main():
    do_render = "--no-render" not in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    SRC.mkdir(parents=True, exist_ok=True)
    for fmt, (w, h) in FORMATS.items():
        (OUT / fmt).mkdir(parents=True, exist_ok=True)
        for name, fn in SLIDES:
            if only and not any(o in name for o in only):
                continue
            html = SRC / f"{fmt}-{name}.html"
            html.write_text(fn(w, h, fmt == "story-9x16"), encoding="utf-8")
            if do_render:
                png = OUT / fmt / f"{name}.png"
                render(html, png, w, h)
                print(png.relative_to(ROOT))


if __name__ == "__main__":
    main()
