#!/usr/bin/env python3
"""Seri poster Open PO #2 "It's Nyusu Time", gaya "Pagi di Peternakan".

Pakai:  python3 scripts/build_po2.py              (semua, render PNG + preview)
        python3 scripts/build_po2.py bayar        (hanya yang namanya mengandung "bayar")
        python3 scripts/build_po2.py --no-render  (HTML saja)

Hasil:  posts/po2-4x5/*.png    1080x1350  (grup WhatsApp, feed)
        posts/po2-9x16/*.png   1080x1920  (Status / Story)
        posts/src/po2-*.html
        posts/preview-po2.jpg

Untuk PO berikutnya: ganti PO_TUTUP, PO_KIRIM (dan REKENING bila perlu), lalu jalankan ulang.
Gaya di file ini sengaja terpisah dari build_posts.py; yang dipakai ulang hanya data dan ikon.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_posts import (  # noqa: E402
    FONTS, HANDLE, HARGA_PASTEUR, HARGA_RAW, ICON_IG, ICON_TH, ICON_TT, ICON_WA, IMG, LOGO, ONGKIR_GRATIS, OUT, ROOT,
    SRC, WA, render,
)

# ---- data PO: ubah di sini ------------------------------------------------------
PO_TUTUP = {"hari": "Minggu", "tgl": "13", "bulan": "Desember 2026", "bln": "Des"}
PO_KIRIM = {"hari": "Selasa", "tgl": "15", "bulan": "Desember 2026", "bln": "Des"}
ATAS_NAMA = "Nikko Febika"
REKENING = [("BCA", "7641648209"), ("GoPay", "085691977176"), ("Bank Jago", "109952711600")]

FORMATS = {"po2-4x5": (1080, 1350), "po2-9x16": (1080, 1920)}

NAVY, GRASS, GRASS_D, SUN = "#17324D", "#5DB548", "#2F7D32", "#FFD23F"


# ---- ilustrasi latar ---------------------------------------------------------------
def cloud(x, y, s=1.0, op=0.95):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s})" fill="#fff" opacity="{op}">'
            '<ellipse cx="0" cy="0" rx="96" ry="34"/><circle cx="-40" cy="-18" r="34"/><circle cx="8" cy="-36" r="46"/>'
            '<circle cx="54" cy="-14" r="30"/></g>')


def sun(x, y, r, rays=14):
    out = [f'<circle cx="{x}" cy="{y}" r="{r * 2.1:.0f}" fill="#fff" opacity=".3"/>']
    for i in range(rays):
        a = 360 / rays * i
        out.append(f'<rect x="{x - r * .07:.1f}" y="{y - r * 1.62:.1f}" width="{r * .14:.1f}" height="{r * .36:.1f}" '
                   f'rx="{r * .07:.1f}" fill="{SUN}" transform="rotate({a:.1f} {x} {y})"/>')
    out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{SUN}"/><circle cx="{x - r * .12:.0f}" cy="{y - r * .12:.0f}" '
               f'r="{r * .78:.0f}" fill="#FFE169"/>')
    return "".join(out)


def hills(w, h, top):
    back = (f'M0,{top + 70} C{w * .2:.0f},{top - 30} {w * .42:.0f},{top + 10} {w * .62:.0f},{top + 60} '
            f'S{w * .9:.0f},{top + 5} {w},{top + 40} L{w},{h} L0,{h}Z')
    front = (f'M0,{top + 150} C{w * .25:.0f},{top + 85} {w * .5:.0f},{top + 175} {w * .72:.0f},{top + 125} '
             f'S{w},{top + 105} {w},{top + 130} L{w},{h} L0,{h}Z')
    flowers = ""
    for fx, dy in [(.06, 215), (.2, 190), (.37, 235), (.55, 215), (.7, 195), (.86, 180), (.95, 225), (.13, 290),
                   (.46, 300), (.8, 285)]:
        cx, cy = w * fx, top + dy
        if cy < h - 10:
            flowers += (f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="9" fill="#fff"/>'
                        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="4" fill="{SUN}"/>')
    return f'<path d="{back}" fill="#8FD06F"/><path d="{front}" fill="{GRASS}"/>{flowers}'


def milk_wave(w, h, top):
    d = (f'M0,{top + 40} C{w * .16:.0f},{top - 30} {w * .3:.0f},{top + 70} {w * .5:.0f},{top + 30} '
         f'S{w * .82:.0f},{top - 20} {w},{top + 44} L{w},{h} L0,{h}Z')
    return f'<path d="{d}" fill="#fff" opacity=".55" transform="translate(0 -26)"/><path d="{d}" fill="#FFFDF7"/>'


def scene(w, h, parts):
    return f'<svg class="scene" viewBox="0 0 {w} {h}">{"".join(parts)}</svg>'


def burst(text, cls=""):
    """lencana bintang (sunburst)"""
    n, pts = 18, []
    for i in range(n * 2):
        a = math.pi * i / n
        r = 100 if i % 2 == 0 else 86
        pts.append(f"{100 + r * math.sin(a):.1f},{100 - r * math.cos(a):.1f}")
    return (f'<div class="burst {cls}"><svg viewBox="0 0 200 200"><polygon points="{" ".join(pts)}"/></svg>'
            f'<div class="bt">{text}</div></div>')


# ---- komponen ---------------------------------------------------------------------
ARROW = ('<svg viewBox="0 0 64 48" fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round" '
         'stroke-linejoin="round"><path d="M6 24h50M36 6l20 18-20 18"/></svg>')


def photo(img, cls=""):
    return f'<div class="photo {cls}"><img src="{IMG}{img}"></div>'


def milk_bags(cls=""):
    """foto kantong susu literan (images/kantong-susu.png, dibuat oleh extract_bag.py) di atas alas kayu"""
    return f"""<div class="photo bagc {cls}"><div class="grass"></div><div class="board"></div>
<div class="kontak"></div><img class="bag" src="{IMG}kantong-susu.png"></div>"""


def dates(tutup_label="PO DITUTUP"):
    return f"""
<div class="dates">
  <div class="d"><small>{tutup_label}</small><b>{PO_TUTUP['hari']}, {PO_TUTUP['tgl']}</b><em>{PO_TUTUP['bulan']}</em></div>
  <div class="d go"><small>SUSU DIKIRIM</small><b>{PO_KIRIM['hari']}, {PO_KIRIM['tgl']}</b><em>{PO_KIRIM['bulan']}</em></div>
  <div class="mid">{ARROW}</div>
</div>"""


def when():
    return (f'<div class="when">PO sampai <b>{PO_TUTUP["hari"]}, {PO_TUTUP["tgl"]} {PO_TUTUP["bln"]}</b>'
            f'<span>{ARROW}</span>dikirim <b>{PO_KIRIM["hari"]}, {PO_KIRIM["tgl"]} {PO_KIRIM["bln"]}</b></div>')


def prices():
    return f"""
<div class="prices">
  <div class="pc a"><div class="tag">MATANG · SIAP MINUM</div><div class="nm">Pasteurisasi</div>
    <div class="rp"><i>Rp</i>{HARGA_PASTEUR}<u>/liter</u></div></div>
  <div class="pc b"><div class="tag">MENTAH · REBUS DULU</div><div class="nm">Raw Milk</div>
    <div class="rp"><i>Rp</i>{HARGA_RAW}<u>/liter</u></div></div>
</div>"""


def pstrip():
    return f"""
<div class="pstrip">
  <div class="s"><small>Pasteurisasi<em>matang · per liter</em></small><b><i>Rp</i>{HARGA_PASTEUR}</b></div>
  <div class="s"><small>Raw Milk*<em>mentah · per liter</em></small><b><i>Rp</i>{HARGA_RAW}</b></div>
</div>"""


def chips(items):
    return '<div class="chips">' + "".join(f'<div class="chip"><i>✓</i>{t}</div>' for t in items) + "</div>"


NOTE = '<div class="note">*Raw milk (susu mentah) <b>wajib direbus dulu</b> sebelum diminum.</div>'
PERKS = ["Kemasan 1 liter", "Antar / COD", f"Gratis ongkir {ONGKIR_GRATIS}"]


def bar():
    return f"""
<div class="bar">
  <div class="bi"><span class="ic wa">{ICON_WA}</span><div><small>Pesan via WhatsApp</small><b>{WA}</b></div></div>
  <div class="bi"><span class="ic">{ICON_IG}</span><span class="ic">{ICON_TT}</span><span class="ic">{ICON_TH}</span>
    <div><small>Instagram · TikTok · Threads</small><b>{HANDLE}</b></div></div>
</div>"""


# ---- CSS dasar -----------------------------------------------------------------------
def base_css(w, h, v):
    pad = "110px 64px 290px" if v else "50px 64px 46px"
    return f"""
@font-face{{font-family:'Pacifico';src:url({FONTS}Pacifico-Regular.ttf)}}
@font-face{{font-family:'Baloo';src:url({FONTS}Baloo2-wght.ttf);font-weight:400 800}}
:root{{--navy:{NAVY};--grass:{GRASS};--grass-d:{GRASS_D};--sun:{SUN};--milk:#FFFDF7;--tint:#E6F5FC;--orange:#F4772E;
  --shadow:0 10px 0 rgba(23,50,77,.08),0 22px 40px rgba(23,50,77,.16)}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{w}px;height:{h}px;overflow:hidden}}
.canvas{{position:relative;width:{w}px;height:{h}px;overflow:hidden;font-family:'Baloo';color:var(--navy);
  background:linear-gradient(180deg,#86CFF3 0%,#BFE6F7 38%,#EEF9FE 74%,#F7FCFF 100%)}}
.canvas.warm{{background:linear-gradient(180deg,#FFAE6B 0%,#FFD08A 36%,#FFEBC0 70%,#FFF8E6 100%)}}
.canvas.deep{{background:linear-gradient(180deg,#1F8FD0 0%,#55B6E8 34%,#A9DDF5 60%)}}
.scene{{position:absolute;inset:0;width:100%;height:100%}}
.content{{position:relative;z-index:1;width:100%;height:100%;display:flex;flex-direction:column;justify-content:space-between;
  padding:{pad}}}
.content>*{{flex-shrink:0}}
.logo{{display:block;filter:drop-shadow(0 10px 18px rgba(23,50,77,.25))}}
.script{{font-family:'Pacifico';color:var(--grass-d);line-height:1.25}}
.h{{font-weight:800;line-height:.86;letter-spacing:-3px;color:var(--navy)}}
.photo{{border-radius:50%;overflow:hidden;border:14px solid #fff;box-shadow:0 22px 44px rgba(23,50,77,.28);background:#fff}}
.photo img{{display:block;width:100%;height:100%;object-fit:cover}}
.bagc{{position:relative;background:linear-gradient(180deg,#3FA9E3 0%,#A9DDF5 72%)}}
.bagc .grass{{position:absolute;left:-20%;right:-20%;bottom:-18%;height:34%;border-radius:50%;background:var(--grass)}}
.bagc .board{{position:absolute;left:8%;right:8%;bottom:4%;height:17%;border-radius:50%;
  background:radial-gradient(ellipse at 50% 40%,#E6BE8A 0%,#D3A56B 70%,#B98545 100%);box-shadow:0 7px 0 #A9763A,0 16px 18px rgba(23,50,77,.25)}}
.bagc .kontak{{position:absolute;left:25%;right:25%;bottom:8.5%;height:5%;border-radius:50%;background:rgba(60,35,10,.5);
  filter:blur(7px)}}
.bagc .bag{{position:absolute;left:50%;bottom:10.5%;height:80%;width:auto;transform:translateX(-50%)}}

.burst{{position:relative;width:220px;height:220px;display:grid;place-items:center;filter:drop-shadow(0 12px 18px rgba(23,50,77,.25))}}
.burst svg{{position:absolute;inset:0;width:100%;height:100%;fill:var(--sun)}}
.burst.orange svg{{fill:var(--orange)}}
.burst.orange .bt{{color:#fff}}
.burst .bt{{position:relative;text-align:center;font-weight:800;line-height:1;color:var(--navy)}}

.dates{{position:relative;display:flex;width:100%;border-radius:40px;filter:drop-shadow(0 16px 22px rgba(23,50,77,.18))}}
.dates .d{{flex:1;padding:20px 24px 22px;text-align:center;background:var(--milk);border-radius:40px 0 0 40px}}
.dates .d.go{{background:var(--grass-d);color:#fff;border-radius:0 40px 40px 0}}
.dates small{{display:block;font-weight:800;font-size:25px;letter-spacing:3px;opacity:.72;line-height:1.2}}
.dates b{{display:block;font-weight:800;font-size:68px;line-height:1.02;letter-spacing:-1px;white-space:nowrap}}
.dates em{{display:block;font-style:normal;font-weight:700;font-size:28px;line-height:1.1}}
.dates .mid{{position:absolute;left:50%;top:50%;width:86px;height:86px;margin:-43px 0 0 -43px;border-radius:50%;
  background:var(--sun);color:var(--navy);display:grid;place-items:center;box-shadow:0 0 0 9px #fff}}
.dates .mid svg{{width:46px;height:36px}}

.when{{align-self:center;display:flex;align-items:center;gap:14px;background:var(--milk);border-radius:999px;
  padding:14px 36px;font-weight:700;font-size:31px;line-height:1.1;white-space:nowrap;box-shadow:var(--shadow)}}
.when b{{font-weight:800;color:var(--grass-d)}}
.when span{{display:grid;place-items:center;width:46px;height:46px;border-radius:50%;background:var(--sun)}}
.when span svg{{width:26px;height:20px}}

.prices{{display:flex;gap:28px;width:100%}}
.pc{{flex:1;position:relative;background:var(--milk);border-radius:40px;padding:36px 16px 16px;text-align:center;
  box-shadow:var(--shadow)}}
.pc .tag{{position:absolute;top:-22px;left:50%;transform:translateX(-50%);font-weight:800;font-size:23px;letter-spacing:2px;
  line-height:1;padding:11px 22px 9px;border-radius:999px;white-space:nowrap}}
.pc.a .tag{{background:var(--sun);color:var(--navy)}}
.pc.b .tag{{background:var(--grass-d);color:#fff}}
.pc .nm{{font-weight:800;font-size:40px;line-height:1.05}}
.rp{{font-weight:800;font-size:86px;line-height:1;letter-spacing:-2px;white-space:nowrap}}
.rp i{{font-style:normal;font-size:36px;letter-spacing:0;vertical-align:top;position:relative;top:10px;margin-right:4px}}
.rp u{{text-decoration:none;font-size:30px;font-weight:700;letter-spacing:0;opacity:.65;margin-left:2px}}

.pstrip{{display:flex;width:100%;background:var(--milk);border-radius:34px;box-shadow:var(--shadow)}}
.pstrip .s{{flex:1;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:14px 28px}}
.pstrip .s+.s{{border-left:4px dashed rgba(23,50,77,.16)}}
.pstrip small{{font-weight:800;font-size:28px;line-height:1.05}}
.pstrip small em{{display:block;font-style:normal;font-weight:600;font-size:21px;opacity:.7}}
.pstrip b{{font-weight:800;font-size:60px;line-height:1;letter-spacing:-1px;white-space:nowrap}}
.pstrip b i{{font-style:normal;font-size:27px;letter-spacing:0;vertical-align:top;position:relative;top:7px;margin-right:3px}}

.chips{{display:flex;gap:14px;justify-content:center;flex-wrap:wrap;width:100%}}
.chip{{display:flex;align-items:center;gap:10px;background:rgba(255,255,255,.94);border-radius:999px;padding:8px 22px 8px 9px;
  font-weight:700;font-size:26px;line-height:1;white-space:nowrap;box-shadow:0 8px 16px rgba(23,50,77,.12)}}
.chip i{{display:grid;place-items:center;width:38px;height:38px;border-radius:50%;background:var(--grass);color:#fff;
  font-style:normal;font-size:22px;font-weight:800}}
.note{{font-size:24px;font-weight:600;text-align:center;line-height:1.2}}
.note b{{font-weight:800;background:var(--sun);padding:1px 9px;border-radius:9px}}

.bar{{display:flex;align-items:center;justify-content:space-between;width:100%;background:var(--navy);color:#fff;
  border-radius:38px;padding:17px 30px 17px 20px;box-shadow:0 16px 30px rgba(23,50,77,.35)}}
.bi{{display:flex;align-items:center;gap:9px}}
.bi>div{{margin-left:6px;line-height:1.05}}
.bi small{{display:block;font-size:19px;font-weight:600;opacity:.78}}
.bi b{{display:block;font-weight:800;font-size:36px;white-space:nowrap}}
.ic{{display:grid;place-items:center;flex:none;width:54px;height:54px;border-radius:50%;background:#fff;color:var(--navy)}}
.ic svg{{width:34px;height:34px}}
.ic.wa{{width:66px;height:66px;background:#2BD46A;color:#fff}}
.ic.wa svg{{width:44px;height:44px}}
"""


def page(w, h, v, css, body, parts, cls=""):
    return f"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<style>{base_css(w, h, v)}{css}</style></head>
<body><div class="canvas {cls}">{scene(w, h, parts)}<div class="content">{body}</div></div></body></html>"""


# ---- 21: open PO ------------------------------------------------------------------------
def open_po(w, h, v):
    css = """
.hero{position:relative;width:100%;height:520px}
.hero .logo{width:150px;height:150px}
.hero .script{font-size:54px;margin-top:8px}
.hero .h{font-size:196px;margin-top:-6px}
.hero .photo{position:absolute;right:-6px;top:56px;width:430px;height:430px}
.hero .burst{position:absolute;right:300px;top:330px;transform:rotate(-10deg)}
.hero .bt{font-size:35px}
.hero .bt em{display:block;font-family:'Pacifico';font-style:normal;font-weight:400;font-size:38px;margin-bottom:4px}
""" + ("""
.hero{height:640px}
.hero .logo{width:180px;height:180px}
.hero .script{font-size:62px;margin-top:14px}
.hero .h{font-size:204px}
.hero .photo{top:120px;width:420px;height:420px}
.hero .burst{width:240px;height:240px;right:300px;top:420px}
.hero .bt{font-size:40px}
.hero .bt em{font-size:44px}
.dates .d{padding:30px 24px 32px}
.dates b{font-size:74px}
.pc{padding:46px 16px 26px}
.pc .nm{font-size:44px}
.rp{font-size:92px}
.note{font-size:26px}
""" if v else "")
    body = f"""
<div class="hero">
  <img class="logo" src="{LOGO}">
  <div class="script">Susu sapi segar</div>
  <h1 class="h">OPEN<br>PO</h1>
  {milk_bags()}
  {burst('<em>Pre-Order</em>DIBUKA!')}
</div>
{dates()}
{prices()}
{NOTE}
{chips(PERKS)}
{bar()}"""
    top = h - (520 if v else 270)
    parts = [sun(w - 150, 190 if v else 140, 120), cloud(430, 150 if v else 96, 1.0), cloud(90, 480 if v else 400, .7, .8),
             cloud(w - 60, 640 if v else 560, .9, .85), hills(w, h, top)]
    return page(w, h, v, css, body, parts)


# ---- komponen "info lengkap" untuk poster harian ------------------------------------------------
def hmin(n):
    return burst(f'<small>PO TUTUP</small>H-{n}', 'orange hm')


def variants():
    """dua jenis susu, masing-masing dengan foto produk"""
    return f"""
<div class="vts">
  <div class="vt a"><div class="th"><img src="{IMG}7.jpeg"></div><div class="tx"><span class="tag">MATANG</span>
    <div class="nm">Pasteurisasi</div><div class="rp"><i>Rp</i>{HARGA_PASTEUR}<u>/liter</u></div>
    <div class="ds">Siap diminum langsung</div></div></div>
  <div class="vt b"><div class="th"><img src="{IMG}9.jpeg"></div><div class="tx"><span class="tag">MENTAH</span>
    <div class="nm">Raw Milk</div><div class="rp"><i>Rp</i>{HARGA_RAW}<u>/liter</u></div>
    <div class="ds"><b>Wajib direbus dulu</b></div></div></div>
</div>"""


def pay_compact():
    cells = "".join(f'<div class="cell"><b>{b}</b><span>{n}</span></div>' for b, n in REKENING)
    return f"""
<div class="payc">
  <div class="ph"><h2>Bayar transfer</h2><span>a.n. {ATAS_NAMA}</span><em>atau <b>COD</b> saat diantar</em></div>
  <div class="cells">{cells}</div>
</div>"""


DAILY_CSS = """
.burst.hm .bt{font-size:58px}
.burst.hm .bt small{display:block;font-size:20px;letter-spacing:2px;margin-bottom:2px}
.vts{display:flex;gap:24px;width:100%}
.vt{flex:1;display:flex;align-items:center;gap:14px;background:var(--milk);border-radius:36px;padding:14px 14px 14px 16px;
  box-shadow:var(--shadow)}
.vt .th{flex:none;width:122px;height:122px;border-radius:50%;overflow:hidden;border:6px solid #fff;
  box-shadow:0 6px 14px rgba(23,50,77,.22)}
.vt .th img{display:block;width:100%;height:100%;object-fit:cover}
.vt .tag{display:inline-block;font-weight:800;font-size:19px;letter-spacing:2px;line-height:1;padding:6px 13px 4px;border-radius:999px}
.vt.a .tag{background:var(--sun)}
.vt.b .tag{background:var(--grass-d);color:#fff}
.vt .nm{font-weight:800;font-size:32px;line-height:1.05;margin-top:4px}
.vt .rp{font-size:56px}
.vt .rp i{font-size:26px;top:6px}
.vt .rp u{font-size:22px}
.vt .ds{font-weight:600;font-size:21px;line-height:1.1}
.vt .ds b{font-weight:800;background:var(--sun);padding:1px 8px;border-radius:8px}
.payc{width:100%;background:var(--milk);border-radius:36px;padding:16px 20px 18px;box-shadow:var(--shadow)}
.payc .ph{display:flex;align-items:center;gap:12px}
.payc h2{font-weight:800;font-size:31px;line-height:1}
.payc .ph span{font-weight:800;font-size:22px;line-height:1;background:var(--grass-d);color:#fff;border-radius:999px;
  padding:9px 18px 7px;white-space:nowrap}
.payc .ph em{margin-left:auto;font-style:normal;font-weight:700;font-size:24px;line-height:1;white-space:nowrap}
.payc .ph em b{font-weight:800;background:var(--sun);padding:1px 8px;border-radius:8px}
.cells{display:flex;gap:12px;margin-top:12px}
.cell{flex:1;background:var(--tint);border-radius:20px;padding:9px 6px 9px;text-align:center}
.cell b{display:inline-block;background:var(--navy);color:#fff;border-radius:10px;padding:5px 14px 3px;font-weight:800;font-size:22px;
  line-height:1.1}
.cell span{display:block;font-weight:800;font-size:33px;letter-spacing:1px;line-height:1.1;margin-top:5px}
"""
DAILY_CSS_V = """
.burst.hm .bt{font-size:66px}
.burst.hm .bt small{font-size:23px}
.vt{padding:22px 14px 22px 16px}
.vt .th{width:132px;height:132px}
.vt .nm{font-size:34px}
.vt .rp{font-size:58px}
.payc{padding:24px 22px 26px}
.payc h2{font-size:34px}
.cells{margin-top:18px}
.cell{padding:16px 6px}
.cell span{font-size:34px}
.dates .d{padding:28px 24px 30px}
.dates b{font-size:74px}
.when{font-size:33px;padding:18px 38px}
"""


VS_CSS = """
.vs{position:relative;display:flex;gap:36px;width:100%}
.vc{flex:1;display:flex;flex-direction:column;background:var(--milk);border-radius:44px;overflow:hidden;box-shadow:var(--shadow)}
.vc .ph{height:200px}
.vc .ph img{display:block;width:100%;height:100%;object-fit:cover}
.vc .bd{position:relative;padding:34px 24px 16px;text-align:center}
.vc .tag{position:absolute;top:-24px;left:50%;transform:translateX(-50%);font-weight:800;font-size:26px;letter-spacing:3px;
  line-height:1;padding:12px 26px 10px;border-radius:999px;white-space:nowrap;box-shadow:0 0 0 7px var(--milk)}
.vc.a .tag{background:var(--sun)}
.vc.b .tag{background:var(--grass-d);color:#fff}
.vc .nm{font-weight:800;font-size:48px;line-height:1}
.vc ul{list-style:none;margin:10px 0 8px;font-weight:600;font-size:26px;line-height:1.1;text-align:left}
.vc li{display:flex;align-items:center;gap:11px;padding:5px 0}
.vc li::before{content:"✓";flex:none;display:grid;place-items:center;width:34px;height:34px;border-radius:50%;
  background:var(--grass);color:#fff;font-size:20px;font-weight:800}
.vc li.warn{font-weight:800}
.vc li.warn::before{content:"!";background:var(--orange)}
.vc .rp{font-size:74px;border-top:4px dashed rgba(23,50,77,.14);padding-top:10px}
.atau{position:absolute;left:50%;top:146px;width:108px;height:108px;margin-left:-54px;border-radius:50%;background:var(--sun);
  display:grid;place-items:center;font-family:'Pacifico';font-size:34px;box-shadow:0 0 0 10px #fff,0 16px 24px rgba(23,50,77,.25);
  transform:rotate(-8deg)}
"""


def vs_cards():
    return f"""
<div class="vs">
  <div class="vc a"><div class="ph"><img src="{IMG}7.jpeg"></div><div class="bd"><div class="tag">MATANG</div>
    <div class="nm">Pasteurisasi</div>
    <ul><li>Sudah dipasteurisasi</li><li>Siap diminum langsung</li><li>Praktis buat diolah</li></ul>
    <div class="rp"><i>Rp</i>{HARGA_PASTEUR}<u>/liter</u></div></div></div>
  <div class="vc b"><div class="ph"><img src="{IMG}9.jpeg"></div><div class="bd"><div class="tag">MENTAH</div>
    <div class="nm">Raw Milk</div>
    <ul><li>Murni tanpa proses</li><li>Segar dari peternakan</li><li class="warn">Wajib direbus dulu</li></ul>
    <div class="rp"><i>Rp</i>{HARGA_RAW}<u>/liter</u></div></div></div>
  <div class="atau">atau</div>
</div>"""


PAY_CSS = """
.steps{display:flex;gap:20px;width:100%;margin-top:16px}
.st{flex:1;position:relative;background:var(--milk);border-radius:32px;padding:38px 12px 16px;text-align:center;box-shadow:var(--shadow)}
.st .n{position:absolute;top:-28px;left:50%;margin-left:-30px;width:60px;height:60px;border-radius:50%;background:var(--sun);
  display:grid;place-items:center;font-weight:800;font-size:36px;line-height:1;box-shadow:0 0 0 6px #fff}
.st h3{font-weight:800;font-size:31px;line-height:1.05}
.st p{font-weight:600;font-size:22px;line-height:1.15;margin-top:4px}
.st p b{font-weight:800;color:var(--grass-d);white-space:nowrap}
.pay{width:100%;background:var(--milk);border-radius:40px;padding:18px 26px 20px;box-shadow:var(--shadow)}
.pay .ph{display:flex;align-items:center;justify-content:space-between;gap:16px}
.pay .ph h2{font-weight:800;font-size:34px;line-height:1}
.pay .ph span{font-weight:800;font-size:25px;line-height:1;background:var(--grass-d);color:#fff;border-radius:999px;padding:10px 22px 8px;
  white-space:nowrap}
.row{display:flex;align-items:center;justify-content:space-between;gap:20px;margin-top:10px;background:var(--tint);
  border-radius:22px;padding:8px 26px 8px 10px}
.row .bk{flex:none;width:230px;text-align:center;background:var(--navy);color:#fff;border-radius:15px;padding:8px 0 6px;
  font-weight:800;font-size:31px;line-height:1.1}
.row .no{font-weight:800;font-size:50px;line-height:1;letter-spacing:3px}
.pay .cod{margin-top:10px;text-align:center;font-weight:600;font-size:25px;line-height:1.15}
.pay .cod b{font-weight:800;background:var(--sun);padding:1px 10px;border-radius:9px}
"""


def steps():
    return f"""
<div class="steps">
  <div class="st"><div class="n">1</div><h3>Chat WhatsApp</h3><p>ke <b>{WA}</b></p></div>
  <div class="st"><div class="n">2</div><h3>Sebut pesanan</h3><p>Jenis susu &amp; jumlah liter</p></div>
  <div class="st"><div class="n">3</div><h3>Bayar</h3><p>Transfer atau COD</p></div>
</div>"""


def pay_full():
    rows = "".join(f'<div class="row"><span class="bk">{b}</span><span class="no">{n}</span></div>' for b, n in REKENING)
    return f"""
<div class="pay">
  <div class="ph"><h2>Transfer ke rekening</h2><span>a.n. {ATAS_NAMA}</span></div>
  {rows}
  <div class="cod">Mau bayar di tempat? Bisa <b>COD</b> saat susu diantar.</div>
</div>"""


# ---- 22: pilih yang mana (Selasa) -------------------------------------------------------------
def pilih(w, h, v):
    css = DAILY_CSS + VS_CSS + """
.hd{position:relative;display:flex;align-items:center;gap:22px;width:100%}
.hd .logo{flex:none;width:150px;height:150px}
.hd .script{font-size:44px}
.hd .h{font-size:96px;letter-spacing:-2px;line-height:.9}
.hd .burst{position:absolute;right:0;top:6px;width:200px;height:200px;transform:rotate(8deg)}
""" + (DAILY_CSS_V + """
.hd .logo{width:170px;height:170px}
.hd .script{font-size:41px}
.hd .h{font-size:104px}
.hd .burst{width:196px;height:196px;top:30px;right:-14px}
.vc .ph{height:290px}
.atau{top:236px}
.vc .bd{padding:42px 24px 24px}
.vc .nm{font-size:52px}
.vc ul{margin:18px 0 14px;font-size:28px}
.vc li{padding:8px 0}
.vc .rp{font-size:80px;padding-top:16px}
""" if v else "")
    body = f"""
<div class="hd"><img class="logo" src="{LOGO}">
  <div><div class="script">Pasteurisasi atau raw milk?</div><h1 class="h">PILIH YANG<br>MANA?</h1></div>{hmin(5)}</div>
{vs_cards()}
{when()}
{pay_compact()}
{bar()}"""
    top = h - (520 if v else 250)
    parts = [cloud(600, 60 if v else 20, .8, .8), cloud(60, 330 if v else 250, .7, .7), cloud(w - 40, 420 if v else 300, .7, .7),
             hills(w, h, top)]
    return page(w, h, v, css, body, parts)


# ---- 23: cara pesan & bayar (Kamis) -------------------------------------------------------------
def bayar(w, h, v):
    css = DAILY_CSS + PAY_CSS + """
.hd{position:relative;display:flex;align-items:center;gap:22px;width:100%;min-height:236px}
.hd .logo{flex:none;width:150px;height:150px}
.hd .script{font-size:42px}
.hd .h{font-size:88px;letter-spacing:-2px;line-height:.9}
.hd .photo{position:absolute;right:0;top:0;width:226px;height:226px;border-width:10px}
.hd .burst{position:absolute;right:160px;top:106px;width:150px;height:150px;transform:rotate(-10deg)}
.hd .burst.hm .bt{font-size:46px}
.hd .burst.hm .bt small{font-size:15px}
""" + (DAILY_CSS_V + """
.hd{min-height:270px}
.hd .logo{width:140px;height:140px}
.hd .script{font-size:40px}
.hd .h{font-size:84px}
.hd .photo{width:226px;height:226px}
.hd .burst{right:150px;top:126px;width:160px;height:160px}
.hd .burst.hm .bt{font-size:52px}
.st{padding:48px 12px 26px}
.st h3{font-size:33px}
.st p{font-size:24px}
.pay{padding:28px 28px 30px}
.pay .ph h2{font-size:38px}
.row{margin-top:16px;padding:14px 26px 14px 12px}
.row .bk{padding:14px 0 12px}
.row .no{font-size:56px}
.pay .cod{margin-top:18px;font-size:28px}
""" if v else "")
    body = f"""
<div class="hd"><img class="logo" src="{LOGO}">
  <div><div class="script">Gampang, cuma 3 langkah</div><h1 class="h">CARA PESAN<br>&amp; BAYAR</h1></div>
  {milk_bags()}{hmin(3)}</div>
{steps()}
{variants()}
{pay_full()}
{when()}
{bar()}"""
    top = h - (520 if v else 250)
    parts = [cloud(560, 60 if v else 24, .8, .8), cloud(40, 420 if v else 300, .7, .7), cloud(w - 30, 520 if v else 420, .7, .7),
             hills(w, h, top)]
    return page(w, h, v, css, body, parts)


# ---- 24: besok terakhir (Sabtu) -------------------------------------------------------------------
def besok(w, h, v):
    css = DAILY_CSS + """
.script{color:#B4380F}
.hd{position:relative;width:100%;min-height:400px}
.hd .logo{width:130px;height:130px}
.hd .script{font-size:50px;margin-top:6px}
.hd .h{font-size:126px;letter-spacing:-3px;line-height:.88}
.hd .photo{position:absolute;right:0;top:0;width:290px;height:290px}
.hd .burst{position:absolute;right:206px;top:150px;width:170px;height:170px;transform:rotate(-12deg)}
.hd .burst.hm .bt{font-size:50px}
.hd .burst.hm .bt small{font-size:17px}
.hd p{font-weight:700;font-size:31px;line-height:1.15;margin-top:14px}
.hd p b{font-weight:800;background:#fff;padding:2px 14px;border-radius:12px}
.dates .d{padding:14px 24px 16px}
.dates b{font-size:62px}
""" + (DAILY_CSS_V + """
.hd{min-height:520px}
.hd .logo{width:170px;height:170px}
.hd .script{font-size:50px;margin-top:14px}
.hd .h{font-size:146px}
.hd .photo{width:300px;height:300px}
.hd .burst{right:20px;top:270px;width:190px;height:190px}
.hd .burst.hm .bt{font-size:58px}
.hd p{font-size:35px;margin-top:22px}
""" if v else "")
    body = f"""
<div class="hd"><img class="logo" src="{LOGO}">
  <div class="script">Jangan sampai kelewatan</div><h1 class="h">BESOK<br>TERAKHIR!</h1>
  <p>Pre-Order susu sapi segar ditutup <b>besok</b></p>
  {milk_bags()}{hmin(1)}</div>
{dates('PO DITUTUP BESOK')}
{variants()}
{pay_compact()}
{bar()}"""
    top = h - (520 if v else 250)
    parts = [sun(w / 2, top + 120, 210, 18), cloud(520, 90 if v else 40, .9, .7), cloud(w - 70, 620 if v else 470, .8, .6),
             hills(w, h, top)]
    return page(w, h, v, css, body, parts, "warm")


# ---- 25: hari terakhir (Minggu) --------------------------------------------------------------------
WA_CSS = """
.wablk{width:100%;background:var(--navy);color:#fff;border-radius:40px;padding:18px 30px 20px;text-align:center;
  box-shadow:0 18px 34px rgba(23,50,77,.35)}
.wablk .lb{font-weight:800;font-size:28px;line-height:1.1;color:var(--sun)}
.wablk .nr{display:flex;align-items:center;justify-content:center;gap:16px;margin-top:4px}
.wablk .nr .ic{width:72px;height:72px}
.wablk .nr .ic svg{width:48px;height:48px}
.wablk .nr b{font-weight:800;font-size:80px;line-height:1;letter-spacing:-1px}
.wablk .so{display:flex;align-items:center;justify-content:center;gap:9px;margin-top:8px;font-weight:800;font-size:31px;line-height:1}
.wablk .so .ic{width:46px;height:46px}
.wablk .so .ic svg{width:29px;height:29px}
.wablk .so span.tx{margin-left:8px}
"""


def wa_block(label):
    return f"""
<div class="wablk">
  <div class="lb">{label}</div>
  <div class="nr"><span class="ic wa">{ICON_WA}</span><b>{WA}</b></div>
  <div class="so"><span class="ic">{ICON_IG}</span><span class="ic">{ICON_TT}</span><span class="ic">{ICON_TH}</span>
    <span class="tx">{HANDLE}</span></div>
</div>"""


def terakhir(w, h, v):
    css = DAILY_CSS + WA_CSS + """
.script{color:var(--sun);text-shadow:0 4px 0 rgba(23,50,77,.25)}
.hd{position:relative;width:100%;min-height:452px}
.hd .logo{width:130px;height:130px}
.hd .script{font-size:50px;margin-top:6px}
.hd .h{font-size:126px;letter-spacing:-3px;line-height:.88;color:#fff;
  text-shadow:0 7px 0 rgba(23,50,77,.28),0 18px 34px rgba(23,50,77,.25)}
.hd p{display:inline-block;margin-top:20px;background:var(--navy);color:#fff;border-radius:999px;padding:11px 28px 9px;
  font-weight:800;font-size:30px;line-height:1.1}
.hd p b{color:var(--sun)}
.hd .photo{position:absolute;right:0;top:0;width:280px;height:280px}
.hd .burst{position:absolute;right:196px;top:160px;width:176px;height:176px;transform:rotate(-12deg)}
.burst.hm.hi .bt{font-size:36px}
.burst.hm.hi .bt small{font-size:17px}
.dates .d{padding:14px 24px 16px;background:var(--tint)}
.dates .d.go{background:var(--grass-d)}
.dates b{font-size:62px}
.dates .mid{box-shadow:0 0 0 9px var(--milk)}
.vt,.payc{background:var(--tint);box-shadow:none}
.cell{background:#fff}
""" + (DAILY_CSS_V + """
.hd{min-height:590px}
.hd .logo{width:170px;height:170px}
.hd .script{font-size:58px;margin-top:14px}
.hd .h{font-size:146px}
.hd p{font-size:34px;margin-top:28px}
.hd .photo{width:300px;height:300px}
.hd .burst{right:20px;top:270px;width:190px;height:190px}
.burst.hm.hi .bt{font-size:39px}
.dates .d{background:var(--tint)}
.dates .d.go{background:var(--grass-d)}
.wablk{padding:28px 30px 30px}
.wablk .lb{font-size:32px}
.wablk .nr b{font-size:90px}
.wablk .so{margin-top:14px;font-size:35px}
""" if v else "")
    body = f"""
<div class="hd"><img class="logo" src="{LOGO}">
  <div class="script">Kesempatan terakhir!</div><h1 class="h">HARI<br>TERAKHIR</h1>
  <p>PO susu sapi segar ditutup <b>hari ini</b></p>
  {milk_bags()}{burst('<small>PO TUTUP</small>HARI INI', 'orange hm hi')}</div>
{dates('PO DITUTUP HARI INI')}
{variants()}
{pay_compact()}
{wa_block('Chat sekarang sebelum PO ditutup')}"""
    wave = 745 if v else 520
    parts = [sun(110, 40 if v else -10, 120, 16), cloud(520, 80 if v else 40, .9, .9), cloud(w - 40, 640 if v else 420, .8, .75),
             milk_wave(w, h, wave)]
    if v:
        parts.append(hills(w, h, h - 330))
    return page(w, h, v, css, body, parts, "deep")


POSTERS = [
    ("21-open-po", open_po),
    ("22-pilih-yang-mana", pilih),
    ("23-cara-pesan-bayar", bayar),
    ("24-besok-terakhir", besok),
    ("25-hari-terakhir", terakhir),
]


# ---- carousel Instagram (5 slide, 4:5) ----------------------------------------------------------------
CAR_CSS = """
.cnt{background:#fff;border-radius:999px;padding:13px 24px 11px;font-weight:800;font-size:28px;line-height:1;
  box-shadow:0 8px 16px rgba(23,50,77,.2)}
.chd{display:flex;align-items:center;gap:22px;width:100%}
.chd .logo{flex:none;width:150px;height:150px}
.chd .script{font-size:46px}
.chd .h{font-size:98px;letter-spacing:-2px;line-height:.9}
.cfoot{display:flex;align-items:center;justify-content:space-between;width:100%}
.cfoot .hn{display:flex;align-items:center;gap:10px;background:var(--navy);color:#fff;border-radius:999px;padding:9px 28px 9px 10px;
  font-weight:800;font-size:31px;line-height:1;box-shadow:0 12px 22px rgba(23,50,77,.3)}
.cfoot .hn .ic{width:46px;height:46px}
.cfoot .hn .ic svg{width:29px;height:29px}
.cfoot .gs{display:flex;align-items:center;gap:12px;background:var(--sun);border-radius:999px;padding:15px 28px 13px;
  font-weight:800;font-size:31px;line-height:1;box-shadow:0 12px 22px rgba(23,50,77,.25)}
.cfoot .gs svg{width:34px;height:26px}
"""
N_SLIDE = 5


def chd(script, title):
    return (f'<div class="chd"><img class="logo" src="{LOGO}"><div><div class="script">{script}</div>'
            f'<h1 class="h">{title}</h1></div></div>')


def cfoot(i, cta="Geser"):
    return (f'<div class="cfoot"><div class="hn"><span class="ic">{ICON_IG}</span>{HANDLE}</div>'
            f'<div class="cnt">{i}/{N_SLIDE}</div><div class="gs">{cta}{ARROW}</div></div>')


def car_page(w, h, css, body, parts, cls=""):
    return page(w, h, False, DAILY_CSS + CAR_CSS + css, body, parts, cls)


def c1(w, h):
    css = """
.top .logo{width:150px;height:150px}
.ttl{text-align:center;margin-top:-30px}
.ttl .script{font-size:60px}
.ttl .h{font-size:206px;letter-spacing:-5px;white-space:nowrap}
.ttl p{font-weight:700;font-size:34px;line-height:1.1;margin-top:14px}
.stage{position:relative;align-self:center;width:470px;height:470px}
.stage .photo{width:470px;height:470px}
.stage .burst{position:absolute;left:-150px;bottom:10px;width:230px;height:230px;transform:rotate(-10deg)}
.stage .bt{font-size:36px}
.stage .bt em{display:block;font-family:'Pacifico';font-style:normal;font-weight:400;font-size:40px;margin-bottom:4px}
.stage .b2{left:auto;right:-150px;bottom:auto;top:20px;transform:rotate(9deg)}
.stage .b2 .bt{font-size:30px}
.stage .b2 .bt b{display:block;font-size:54px;line-height:1}
"""
    body = f"""
<div class="top"><img class="logo" src="{LOGO}"></div>
<div class="ttl"><div class="script">Susu sapi segar</div><h1 class="h">OPEN PO</h1>
  <p>Asli dari peternakan, kemasan 1 liter</p></div>
<div class="stage">{milk_bags()}{burst('<em>Pre-Order</em>DIBUKA!')}
  {burst(f'mulai<b>Rp25rb</b>per liter', 'orange b2')}</div>
{when()}
{cfoot(1)}"""
    parts = [sun(w - 150, 150, 110), cloud(420, 110, 1.0), cloud(70, 470, .7, .8), cloud(w - 50, 600, .9, .85), hills(w, h, h - 250)]
    return car_page(w, h, css, body, parts)


def c2(w, h):
    css = VS_CSS + """
.vc .ph{height:300px}
.atau{top:246px}
.vc .bd{padding:38px 24px 22px}
.vc ul{margin:14px 0 12px;font-size:27px}
"""
    body = f"""
{chd('Ada dua pilihan', 'PILIH<br>SUSUMU')}
{vs_cards()}
{chips(PERKS)}
{cfoot(2)}"""
    parts = [sun(w - 60, 210, 90), cloud(600, 40, .8, .8), cloud(60, 280, .7, .7), hills(w, h, h - 250)]
    return car_page(w, h, css, body, parts)


def c3(w, h):
    css = """
.pics{display:flex;gap:28px;width:100%}
.pics div{flex:1;height:300px;border-radius:40px;overflow:hidden;border:10px solid #fff;box-shadow:0 18px 34px rgba(23,50,77,.22)}
.pics div:first-child{transform:rotate(-2deg)}
.pics div:last-child{transform:rotate(2deg)}
.pics img{display:block;width:100%;height:100%;object-fit:cover}
.why{display:grid;grid-template-columns:1fr 1fr;gap:22px;width:100%}
.wy{display:flex;align-items:center;gap:16px;background:var(--milk);border-radius:34px;padding:20px 18px;box-shadow:var(--shadow)}
.wy i{flex:none;display:grid;place-items:center;width:84px;height:84px;border-radius:50%;background:var(--sun);font-style:normal;
  font-weight:800;font-size:25px;line-height:1}
.wy:nth-child(2) i,.wy:nth-child(3) i{background:var(--grass-d);color:#fff}
.wy h3{font-weight:800;font-size:31px;line-height:1.05}
.wy p{font-weight:600;font-size:22px;line-height:1.15;margin-top:4px}
"""
    pts = [("ASLI", "Asli dari peternakan", "Susu sapi segar, langsung dari peternak."),
           ("1L", "Kemasan 1 liter", "Pas buat keluarga, gampang disimpan."),
           ("COD", "Diantar ke rumah", "Bayar transfer atau COD saat diantar."),
           ("Rp0", "Gratis ongkir", f"Area {ONGKIR_GRATIS}. Luar area sesuai jarak.")]
    grid = "".join(f'<div class="wy"><i>{i}</i><div><h3>{t}</h3><p>{d}</p></div></div>' for i, t, d in pts)
    body = f"""
{chd('Kenapa harus', 'NYUSU<br>TIME?')}
<div class="pics"><div><img src="{IMG}12.jpg"></div><div><img src="{IMG}11.jpg"></div></div>
<div class="why">{grid}</div>
{cfoot(3)}"""
    parts = [sun(w - 60, 210, 90), cloud(600, 40, .8, .8), cloud(60, 280, .7, .7), hills(w, h, h - 250)]
    return car_page(w, h, css, body, parts)


def c4(w, h):
    css = PAY_CSS + """
.st{padding:42px 12px 20px}
.pay{padding:24px 28px 26px}
.row{margin-top:14px;padding:12px 26px 12px 12px}
.row .no{font-size:56px}
.pay .cod{margin-top:14px;font-size:27px}
"""
    body = f"""
{chd('Gampang, cuma 3 langkah', 'CARA PESAN<br>&amp; BAYAR')}
{steps()}
{pay_full()}
{when()}
{cfoot(4)}"""
    parts = [sun(w - 60, 210, 90), cloud(620, 40, .8, .8), cloud(40, 300, .7, .7), hills(w, h, h - 250)]
    return car_page(w, h, css, body, parts)


def c5(w, h):
    css = WA_CSS + """
.chd{position:relative;min-height:250px}
.chd .photo{position:absolute;right:0;top:0;width:250px;height:250px}
.wablk{padding:24px 30px 26px}
.wablk .nr b{font-size:92px}
"""
    body = f"""
<div class="chd"><img class="logo" src="{LOGO}"><div><div class="script">Yuk, amankan susumu</div>
  <h1 class="h">PESAN<br>SEKARANG!</h1></div>{milk_bags()}</div>
{dates()}
{variants()}
{wa_block('Chat WhatsApp untuk pesan')}
{cfoot(5, 'Pesan sekarang')}"""
    parts = [cloud(560, 30, .8, .8), cloud(40, 330, .7, .7), cloud(w - 30, 430, .7, .7), hills(w, h, h - 250)]
    return car_page(w, h, css, body, parts)


CAROUSEL = [("01-cover", c1), ("02-pilih-susumu", c2), ("03-kenapa", c3), ("04-cara-pesan-bayar", c4), ("05-pesan-sekarang", c5)]
CAR_DIR, CAR_SIZE = "po2-carousel", (1080, 1350)


def sheet(rows, out, th=760, gap=24):
    from PIL import Image

    tiled = []
    for paths in rows:
        tiles = []
        for p in paths:
            if p.exists():
                im = Image.open(p).convert("RGB")
                tiles.append(im.resize((round(im.width * th / im.height), th), Image.LANCZOS))
        if tiles:
            tiled.append(tiles)
    if not tiled:
        return
    width = max(sum(t.width for t in r) + gap * (len(r) + 1) for r in tiled)
    img = Image.new("RGB", (width, (th + gap) * len(tiled) + gap), (38, 38, 38))
    y = gap
    for r in tiled:
        x = gap
        for t in r:
            img.paste(t, (x, y))
            x += t.width + gap
        y += th + gap
    img.save(out, quality=88)
    print(out.relative_to(ROOT))


def preview():
    sheet([[OUT / fmt / f"{name}.png" for name, _ in POSTERS] for fmt in FORMATS], OUT / "preview-po2.jpg")
    sheet([[OUT / CAR_DIR / f"{name}.png" for name, _ in CAROUSEL]], OUT / "preview-po2-carousel.jpg")


def main():
    do_render = "--no-render" not in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    SRC.mkdir(parents=True, exist_ok=True)
    jobs = [(fmt, name, w, h, (lambda fn=fn, w=w, h=h, fmt=fmt: fn(w, h, fmt.endswith("9x16"))))
            for fmt, (w, h) in FORMATS.items() for name, fn in POSTERS]
    jobs += [(CAR_DIR, name, *CAR_SIZE, (lambda fn=fn: fn(*CAR_SIZE))) for name, fn in CAROUSEL]
    for fmt, name, w, h, make in jobs:
        if only and not any(o in f"{fmt}-{name}" for o in only):
            continue
        (OUT / fmt).mkdir(parents=True, exist_ok=True)
        html = SRC / f"{fmt}-{name}.html"
        html.write_text(make(), encoding="utf-8")
        if do_render:
            png = OUT / fmt / f"{name}.png"
            render(html, png, w, h)
            print(png.relative_to(ROOT))
    if do_render:
        preview()


if __name__ == "__main__":
    main()
