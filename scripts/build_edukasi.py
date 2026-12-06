#!/usr/bin/env python3
"""Seri edukasi "Susu Murni vs Susu Kemasan" untuk It's Nyusu Time (gaya infografis bersih).

Pakai:  python3 scripts/build_edukasi.py              (semua, render PNG + preview)
        python3 scripts/build_edukasi.py simpan       (hanya yang namanya mengandung "simpan")
        python3 scripts/build_edukasi.py --no-render  (HTML saja)

Hasil:  posts/edukasi-4x5/*.png         1080x1350  carousel feed IG & Threads
        posts/edukasi-9x16/*.png        1080x1920  carousel TikTok (mode foto) & Story
        posts/edukasi-single-4x5/*.png  poster tunggal feed
        posts/edukasi-single-9x16/*.png poster tunggal TikTok / Story
        posts/preview-edukasi.jpg, posts/preview-edukasi-single.jpg

Aturan isi: klaim harus benar. Susu UHT umumnya TIDAK pakai pengawet (awet karena suhu tinggi + kemasan
steril), jadi perbandingan memakai fakta komposisi, proses, kesegaran, dan asal-usul, tanpa menyebut merek.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_posts import (  # noqa: E402
    FONTS, HANDLE, HARGA_PASTEUR, HARGA_RAW, ICON_IG, ICON_TH, ICON_TT, ICON_WA, IMG, LOGO, ONGKIR_GRATIS, OUT, ROOT,
    SRC, WA, render,
)
from build_po2 import sheet  # noqa: E402

# ---- data produk (dari pemilik) ------------------------------------------------
SIMPAN = [  # tempat, keterangan, lama, lebar bar (%)
    ("Freezer", "dalam kondisi beku", "2 minggu", 100),
    ("Chiller", "suhu 0–4°C", "4–5 hari", 34),
    ("Kulkas", "rak dalam, bukan freezer", "3 hari", 22),
    ("Suhu ruang", "maksimal", "3–4 jam", 6),
]

INK, CREAM, PINK, PINK_L, GREEN, GREY = "#1A1A1A", "#FBF7EF", "#F08A93", "#FCE1E3", "#2E9A5A", "#8F887C"
BAG = IMG + "kantong-susu.png"

CAROUSEL_FMT = {"edukasi-4x5": (1080, 1350), "edukasi-9x16": (1080, 1920)}
SINGLE_FMT = {"edukasi-single-4x5": (1080, 1350), "edukasi-single-9x16": (1080, 1920)}
N_SLIDES = 7

# ---- ikon garis --------------------------------------------------------------------
def ico(d, extra=""):
    return (f'<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"'
            f' stroke-linejoin="round"><path d="{d}"/>{extra}</svg>')


I_DROP = ico("M16 4C16 4 7.5 13.5 7.5 19.5a8.5 8.5 0 0 0 17 0C24.5 13.5 16 4 16 4z", '<path d="M12 20a4 4 0 0 0 4 4"/>')
I_CLOCK = ico("M16 9v7l4.5 3", '<circle cx="16" cy="16" r="11.5"/>')
I_SPARK = ico("M16 4l2.6 7.4L26 14l-7.4 2.6L16 24l-2.6-7.4L6 14l7.4-2.6z", '<path d="M25 22v6M22 25h6"/>')
I_BARN = ico("M4.5 14L16 5.5 27.5 14M7 12.5V27h18V12.5", '<path d="M12.5 27v-7h7v7M12.5 20l7 7M19.5 20l-7 7"/>')
I_CHECK = ico("M7 16.5l5.8 5.8L25 10")
I_SNOW = ico("M16 4v24M5.6 10l20.8 12M5.6 22l20.8-12", '<path d="M13 6.5l3 2.5 3-2.5M13 25.5l3-2.5 3 2.5"/>')
I_THERMO = ico("M13 18.5V7a3 3 0 0 1 6 0v11.5a5.5 5.5 0 1 1-6 0z", '<path d="M16 12v10"/>')
I_FRIDGE = ico("M9 4h14a2 2 0 0 1 2 2v20a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zM7 13h18", '<path d="M11 8v2M11 17v4"/>')
I_SUN = ico("M16 3v3M16 26v3M3 16h3M26 16h3M6.8 6.8l2.1 2.1M23.1 23.1l2.1 2.1M6.8 25.2l2.1-2.1M23.1 8.9l2.1-2.1",
            '<circle cx="16" cy="16" r="6"/>')
I_FLAME = ico("M16 4c1 5 6 7 6 13a6 6 0 0 1-12 0c0-3 1.5-4.5 3-6 .3 2 1.3 3 2.5 3.5C15 11 14.5 7.5 16 4z")


def carton(cls=""):
    """kotak susu generik tanpa merek (abu-abu)"""
    return f"""<svg class="carton {cls}" viewBox="0 0 120 190">
  <path d="M14 60 L36 26 H84 L106 60 Z" fill="#D9D4CA" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
  <path d="M36 26 L60 60 L84 26" fill="none" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  <rect x="30" y="10" width="60" height="18" rx="3" fill="#C9C3B8" stroke="{INK}" stroke-width="5"/>
  <rect x="14" y="60" width="92" height="122" rx="5" fill="#ECE8E0" stroke="{INK}" stroke-width="5"/>
  <rect x="14" y="96" width="92" height="44" fill="#C9C3B8"/>
  <path d="M14 96h92M14 140h92" stroke="{INK}" stroke-width="4"/>
  <text x="60" y="127" text-anchor="middle" font-family="Lilita" font-size="26" fill="{INK}">UHT</text>
  <rect x="30" y="152" width="60" height="7" rx="3.5" fill="#B8B1A5"/><rect x="30" y="165" width="40" height="7" rx="3.5" fill="#B8B1A5"/>
</svg>"""


# ---- komponen ------------------------------------------------------------------------
def header(i=None):
    pg = f'<div class="pg"><b>{i}</b>/{N_SLIDES}</div>' if i else ""
    return f"""<header class="hd"><img class="lg" src="{LOGO}"><div class="tag">Edukasi Susu</div>{pg}</header>"""


def socials():
    return (f'<span class="si">{ICON_IG}</span><span class="si">{ICON_TT}</span><span class="si">{ICON_TH}</span>'
            f'<b>{HANDLE}</b>')


def footer(i=None, cta="Geser"):
    """carousel: handle + titik halaman + Geser. poster tunggal (i=None): WA + handle."""
    if i is None:
        return f"""<footer class="ft single"><div class="fwa"><span class="si wa">{ICON_WA}</span><b>{WA}</b></div>
  <div class="fsoc">{socials()}</div></footer>"""
    dots = "".join(f'<i class="{"on" if n == i else ""}"></i>' for n in range(1, N_SLIDES + 1))
    return f"""<footer class="ft"><div class="fsoc">{socials()}</div><div class="dots">{dots}</div>
  <div class="sw">{cta} <span>&rarr;</span></div></footer>"""


def title(kick, h1, sub=""):
    s = f'<p class="sub">{sub}</p>' if sub else ""
    return f'<div class="ttl"><div class="kick">{kick}</div><h1>{h1}</h1>{s}</div>'


# ---- CSS dasar -------------------------------------------------------------------------
def base_css(w, h, v):
    return f"""
@font-face{{font-family:'Lilita';src:url({FONTS}LilitaOne-Regular.ttf)}}
@font-face{{font-family:'Pacifico';src:url({FONTS}Pacifico-Regular.ttf)}}
@font-face{{font-family:'Baloo';src:url({FONTS}Baloo2-wght.ttf);font-weight:400 800}}
:root{{--ink:{INK};--cream:{CREAM};--pink:{PINK};--pinkl:{PINK_L};--green:{GREEN};--grey:{GREY}}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{w}px;height:{h}px;overflow:hidden;background:var(--cream)}}
.canvas{{position:relative;width:{w}px;height:{h}px;overflow:hidden;font-family:'Baloo';color:var(--ink);background:var(--cream)}}
.bg{{position:absolute;inset:0;z-index:0}}
.content{{position:relative;z-index:1;width:100%;height:100%;display:flex;flex-direction:column;
  padding:{'140px 72px 250px' if v else '56px 68px 52px'};gap:{'34px' if v else '26px'}}}
.content>*{{flex-shrink:0}}
.grow{{flex:1 1 auto;display:flex;flex-direction:column;justify-content:{'space-evenly' if v else 'safe center'};
  gap:{'30px' if v else '22px'};min-height:0}}
.grow>*{{flex-shrink:0}}

.hd{{display:flex;align-items:center;gap:18px}}
.hd .lg{{width:{'124px' if v else '108px'};height:{'124px' if v else '108px'}}}
.hd .tag{{font-weight:800;font-size:24px;letter-spacing:3px;text-transform:uppercase;padding:8px 20px;border:3px solid var(--ink);
  border-radius:999px;background:#fff}}
.hd .pg{{margin-left:auto;font-weight:700;font-size:26px;color:var(--grey)}}
.hd .pg b{{color:var(--ink);font-size:34px}}

.ttl .kick{{font-family:'Pacifico';color:var(--pink);font-size:{'50px' if v else '42px'};line-height:1.35}}
.ttl h1{{font-family:'Lilita';font-weight:400;font-size:96px;line-height:.98;letter-spacing:.5px}}
.ttl .sub{{font-size:{'34px' if v else '30px'};font-weight:600;line-height:1.25;margin-top:16px;max-width:900px}}
.mk{{background:linear-gradient(transparent 60%,var(--pink) 60%,var(--pink) 92%,transparent 92%);padding:0 6px;margin:0 -6px}}
.pk{{color:var(--pink)}}

.card{{background:#fff;border:3px solid var(--ink);border-radius:26px;box-shadow:7px 7px 0 var(--ink)}}
.icb{{flex:none;display:grid;place-items:center;border-radius:50%;background:var(--pinkl);color:var(--ink);border:3px solid var(--ink)}}
.icb svg{{width:58%;height:58%}}
.note{{font-size:{'21px' if v else '19px'};font-weight:500;line-height:1.3;color:#5d574e}}

.ft{{display:flex;align-items:center;gap:18px;border-top:3px solid var(--ink);padding-top:22px}}
.fsoc{{display:flex;align-items:center;gap:8px}}
.si{{display:grid;place-items:center;width:46px;height:46px;border-radius:50%;background:var(--ink);color:#fff}}
.si svg{{width:30px;height:30px}}
.si.wa{{background:var(--pink);color:var(--ink);width:54px;height:54px}}
.si.wa svg{{width:36px;height:36px}}
.fsoc b{{font-family:'Lilita';font-weight:400;font-size:32px;margin-left:6px}}
.dots{{display:flex;gap:9px;margin:0 auto}}
.dots i{{width:13px;height:13px;border-radius:50%;background:#D6CFC2}}
.dots i.on{{background:var(--pink);width:38px;border-radius:7px}}
.sw{{font-family:'Lilita';font-size:32px;background:var(--pink);border:3px solid var(--ink);border-radius:999px;padding:6px 24px}}
.ft.single{{justify-content:space-between}}
.fwa{{display:flex;align-items:center;gap:12px}}
.fwa b{{font-family:'Lilita';font-weight:400;font-size:44px}}
"""


def deco(w, h, v):
    """hiasan latar tipis: lingkaran pink pucat + beberapa bercak sapi kecil di sudut"""
    return f"""<svg class="bg" viewBox="0 0 {w} {h}">
  <circle cx="{w + 40}" cy="{-30}" r="300" fill="{PINK_L}"/>
  <circle cx="-120" cy="{h * .62:.0f}" r="220" fill="#F3ECDF"/>
  <path d="M{w - 40},{h * .5:.0f} c30,-50 90,-40 96,6 c6,40 -40,66 -70,56 c-40,-12 -46,-36 -26,-62z" fill="{INK}"/>
  <path d="M{w - 22},{h * .5 + 120:.0f} c10,-22 40,-22 44,-2 c3,18 -20,24 -32,18 c-14,-6 -16,-8 -12,-16z" fill="{INK}"/>
  <path d="M-30,{h * .2:.0f} c30,-40 80,-30 84,8 c4,34 -36,52 -60,44 c-30,-10 -40,-28 -24,-52z" fill="{INK}"/>
</svg>"""


def page(w, h, v, css, body):
    return f"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<style>{base_css(w, h, v)}{css}</style></head>
<body><div class="canvas">{deco(w, h, v)}<div class="content">{body}</div></div></body></html>"""


def pick(v, a, b):
    return b if v else a


# =========================================================================================
# 1. cover
# =========================================================================================
def s_cover(w, h, v, i=1):
    css = f"""
.ttl h1{{font-size:118px}}
.ttl h1 .l{{display:block;white-space:nowrap}}
.ttl h1 .vs{{display:inline-block;font-family:'Pacifico';font-size:.5em;color:var(--pink);margin-right:14px;
  position:relative;top:-14px}}
.duel{{position:relative;display:flex;justify-content:space-between;align-items:flex-end;gap:30px}}
.side{{flex:1;display:flex;flex-direction:column;align-items:center;text-align:center}}
.disc{{position:relative;width:{pick(v, '380px', '440px')};height:{pick(v, '380px', '440px')};border-radius:50%;border:4px solid var(--ink);
  display:grid;place-items:center;overflow:visible}}
.side.us .disc{{background:var(--pink)}}
.side.them .disc{{background:#E6E1D7}}
.side.us img{{height:{pick(v, '400px', '450px')};margin-top:-50px;filter:drop-shadow(8px 10px 0 rgba(26,26,26,.25))}}
.side .carton{{height:{pick(v, '280px', '310px')};filter:drop-shadow(8px 10px 0 rgba(26,26,26,.15))}}
.lbl{{margin-top:22px;font-family:'Lilita';font-size:{pick(v, '40px', '46px')};line-height:1}}
.lbl small{{display:block;font-family:'Baloo';font-weight:600;font-size:{pick(v, '25px', '28px')};margin-top:8px;color:#5d574e}}
.vsb{{position:absolute;left:50%;top:{pick(v, '150px', '170px')};transform:translateX(-50%) rotate(-6deg);z-index:2;
  width:110px;height:110px;border-radius:50%;background:var(--ink);color:#fff;display:grid;place-items:center;
  font-family:'Lilita';font-size:50px;border:5px solid #fff;box-shadow:0 0 0 4px var(--ink)}}
"""
    body = f"""{header(i)}
<div class="grow">
{title('Kenali dulu sebelum minum', '<span class="l">SUSU <span class="mk">MURNI</span></span><span class="l"><span class="vs">vs</span>SUSU KEMASAN</span>',
       'Sama-sama susu sapi, tapi beda komposisi, proses, dan kesegarannya. Yuk, cek bedanya!')}
<div class="duel">
  <div class="side us"><div class="disc"><img src="{BAG}"></div>
    <div class="lbl">Susu Murni<small>diperah di hari pengiriman</small></div></div>
  <div class="vsb">VS</div>
  <div class="side them"><div class="disc">{carton()}</div>
    <div class="lbl">Susu Kemasan<small>bisa berbulan-bulan di rak</small></div></div>
</div>
</div>
{footer(i)}"""
    return page(w, h, v, css, body)


# =========================================================================================
# 2. manfaat
# =========================================================================================
NUTRISI = [
    ("±8 g", "Protein", "Bantu bangun &amp; jaga otot"),
    ("±30%", "Fosfor", "Partner kalsium untuk tulang &amp; gigi"),
    ("±30%", "Vitamin B12", "Bantu bentuk sel darah merah"),
    ("±30%", "Vitamin B2", "Bantu ubah makanan jadi energi"),
    ("±340 mg", "Kalium", "Bantu jaga keseimbangan cairan"),
    ("0 g", "Gula tambahan", "Di susu murni, manisnya alami dari laktosa"),
]


def s_manfaat(w, h, v, i=2):
    css = f"""
.hero{{display:flex;align-items:center;gap:28px;background:var(--ink);color:#fff;border-radius:28px;padding:{pick(v, '26px 34px', '34px 38px')};
  box-shadow:8px 8px 0 var(--pink)}}
.hero .big{{font-family:'Lilita';font-size:{pick(v, '118px', '132px')};line-height:.9;color:var(--pink);white-space:nowrap}}
.hero .big small{{font-size:.45em}}
.hero p{{font-size:{pick(v, '32px', '36px')};font-weight:600;line-height:1.2}}
.hero p b{{font-family:'Lilita';font-weight:400;font-size:1.25em;display:block}}
.nut{{display:grid;grid-template-columns:1fr 1fr;gap:{pick(v, '18px', '22px')}}}
.nut .card{{padding:{pick(v, '18px 22px', '24px 26px')};box-shadow:5px 5px 0 var(--ink)}}
.nut .val{{font-family:'Lilita';font-size:{pick(v, '46px', '54px')};line-height:1;color:#D9586A}}
.nut h3{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '32px', '36px')};line-height:1.05;margin-top:4px}}
.nut p{{font-size:{pick(v, '22px', '25px')};font-weight:600;line-height:1.2;margin-top:4px;color:#4a453e}}
.nut .card.z{{background:var(--pinkl)}}
"""
    cards = "".join(
        f'<div class="card{" z" if n == len(NUTRISI) - 1 else ""}"><div class="val">{val}</div><h3>{nm}</h3><p>{d}</p></div>'
        for n, (val, nm, d) in enumerate(NUTRISI))
    body = f"""{header(i)}
{title('Segelas susu sapi isinya apa aja?', 'MANFAAT <span class="mk">SUSU SAPI</span>')}
<div class="grow">
<div class="hero"><div class="big">±30<small>%</small></div>
  <p><b>kebutuhan kalsium harian</b>dari 1 gelas (250 ml) susu sapi, buat tulang &amp; gigi yang kuat.</p></div>
<div class="nut">{cards}</div>
</div>
<p class="note">Perkiraan per 250 ml susu sapi utuh; % dibanding AKG dewasa (Permenkes No. 28/2019). Data gizi: USDA
FoodData Central. Kandungan tiap susu bisa sedikit berbeda.</p>
{footer(i)}"""
    return page(w, h, v, css, body)


# =========================================================================================
# 3. keunggulan
# =========================================================================================
KEUNGGULAN = [
    (I_DROP, "100% susu sapi", "Tanpa gula, perisa, penstabil, maupun pengawet. Isinya cuma susu."),
    (I_CLOCK, "Diperah di hari pengiriman", "Setiap PO, susu diperah di hari yang sama dengan hari kirimnya."),
    (I_SPARK, "Creamy &amp; gurih alami", "Rasa lembutnya asli dari susu, bukan dari perisa tambahan."),
    (I_BARN, "Langsung dari peternakan", "Dari peternakan ke rumahmu, bukan susu yang lama menunggu di rak."),
]


def s_keunggulan(w, h, v, i=3):
    css = f"""
.photos{{display:flex;gap:22px;height:{pick(v, '250px', '330px')}}}
.photos .ph{{flex:1;border:3px solid var(--ink);border-radius:24px;overflow:hidden;box-shadow:6px 6px 0 var(--ink)}}
.photos .ph img{{width:100%;height:100%;object-fit:cover;display:block}}
.list{{display:flex;flex-direction:column;gap:{pick(v, '16px', '22px')}}}
.row{{display:flex;align-items:center;gap:22px;padding:{pick(v, '16px 22px', '22px 26px')};box-shadow:5px 5px 0 var(--ink)}}
.row .icb{{width:{pick(v, '82px', '96px')};height:{pick(v, '82px', '96px')}}}
.row h3{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '36px', '42px')};line-height:1}}
.row p{{font-size:{pick(v, '24px', '27px')};font-weight:600;line-height:1.2;margin-top:6px;color:#4a453e}}
"""
    rows = "".join(f'<div class="card row"><div class="icb">{ic}</div><div><h3>{t}</h3><p>{d}</p></div></div>'
                   for ic, t, d in KEUNGGULAN)
    body = f"""{header(i)}
{title("Kenapa susu murni It's Nyusu Time?", '<span class="mk">100% SUSU</span>, TITIK.')}
<div class="grow">
<div class="photos"><div class="ph"><img src="{IMG}11.jpg"></div><div class="ph"><img src="{IMG}7.jpeg"></div></div>
<div class="list">{rows}</div>
</div>
{footer(i)}"""
    return page(w, h, v, css, body)


# =========================================================================================
# 4. tabel perbandingan
# =========================================================================================
BANDING = [
    ("Komposisi", "100% susu sapi, tanpa tambahan apa pun", "Varian tertentu ditambah gula, perisa &amp; penstabil"),
    ("Bahan dasar", "Susu sapi segar", "Sebagian dibuat dari susu bubuk yang dicairkan lagi"),
    ("Sampai ke kamu", "Di hari yang sama dengan diperah", "Bisa berminggu-minggu di gudang &amp; rak toko"),
    ("Proses", "Pasteurisasi (matang) atau mentah", "Dipanaskan suhu sangat tinggi (UHT ±140°C)"),
    ("Rasa", "Creamy &amp; gurih alami", "Seragam, ada aroma “matang” khas UHT"),
    ("Umur simpan", "3 hari di kulkas, tanda masih segar", "Berbulan-bulan sebelum kemasan dibuka"),
]


def compare_table(v, compact=False):
    pad = "11px 16px" if compact else pick(v, "16px 20px", "22px 22px")
    imh = ("84px", "74px") if compact else (pick(v, "96px", "120px"), pick(v, "84px", "104px"))
    return f"""
<style>
.tbl{{display:grid;grid-template-columns:{pick(v, '200px', '210px')} 1fr 1fr;border:3px solid var(--ink);border-radius:26px;overflow:hidden;
  background:#fff;box-shadow:7px 7px 0 var(--ink)}}
.tbl>div{{padding:{pad};border-top:2px solid #E5DED1;display:flex;align-items:center}}
.tbl .th{{border-top:none;flex-direction:column;justify-content:center;text-align:center;gap:6px;padding:18px 14px}}
.tbl .th b{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '30px', '33px')};line-height:1}}
.tbl .th small{{font-size:20px;font-weight:700;opacity:.75}}
.tbl .th img{{height:{imh[0]}}}
.tbl .th .carton{{height:{imh[1]}}}
.tbl .th.us{{background:var(--pink)}}
.tbl .th.them{{background:#ECE8E0}}
.tbl .th.k{{background:#fff}}
.tbl .k{{font-family:'Lilita';font-size:{pick(v, '27px', '30px')};line-height:1.05;background:#FBF7EF}}
.tbl .us{{background:#FFF1F2;font-weight:700}}
.tbl .them{{color:#5d574e;font-weight:600}}
.tbl .c{{font-size:{pick(v, '23px', '25px') if not compact else pick(v, '22px', '24px')};line-height:1.18;gap:12px}}
.tbl .c i{{flex:none;display:grid;place-items:center;width:34px;height:34px;border-radius:50%;font-style:normal}}
.tbl .us i{{background:var(--green);color:#fff}}
.tbl .us i svg{{width:24px;height:24px}}
.tbl .them i{{background:#D6CFC2;color:var(--ink);font-family:'Lilita';font-size:22px}}
</style>
<div class="tbl">
  <div class="th k"></div>
  <div class="th us"><img src="{BAG}"><b>Susu Murni</b><small>It's Nyusu Time</small></div>
  <div class="th them">{carton()}<b>Susu Kemasan</b><small>pabrik (UHT) umumnya</small></div>
  {''.join(f'<div class="k">{k}</div><div class="c us"><i>{I_CHECK}</i>{a}</div><div class="c them"><i>–</i>{b}</div>'
           for k, a, b in BANDING)}
</div>"""


def s_banding(w, h, v, i=4):
    body = f"""{header(i)}
{title('Kita bandingkan satu per satu', 'BEDANYA DI <span class="mk">MANA?</span>')}
<div class="grow">{compare_table(v)}</div>
<p class="note">Gambaran umum susu UHT di pasaran, tidak merujuk merek tertentu. Selalu cek label komposisi di
kemasan.</p>
{footer(i)}"""
    return page(w, h, v, "", body)


# =========================================================================================
# 5. mitos vs fakta
# =========================================================================================
MITOS = [
    ("Susu kemasan pasti pakai pengawet.",
     "Umumnya <b>tidak</b>. Awetnya karena dipanaskan suhu sangat tinggi lalu dikemas steril. Proses itu juga yang "
     "bikin rasanya beda dari susu segar."),
    ("Susu yang cepat basi kualitasnya jelek.",
     "Justru <b>tanda susu segar</b> tanpa tambahan apa pun. Asal disimpan dengan benar, tetap aman &amp; enak."),
    ("Semua susu kemasan itu susu segar.",
     "Sebagian dibuat dari <b>susu bubuk yang dicairkan lagi</b> (rekonstitusi). Cek bagian komposisi di label."),
]


def s_mitos(w, h, v, i=5):
    css = f"""
.mf{{display:flex;flex-direction:column;gap:{pick(v, '22px', '30px')}}}
.mf .card{{overflow:hidden;box-shadow:6px 6px 0 var(--ink)}}
.mf .m{{display:flex;align-items:center;gap:16px;padding:{pick(v, '16px 24px', '20px 26px')};background:#ECE8E0;border-bottom:3px solid var(--ink)}}
.mf .f{{display:flex;align-items:flex-start;gap:16px;padding:{pick(v, '18px 24px', '30px 28px')}}}
.mf .pill{{flex:none;font-family:'Lilita';font-size:24px;letter-spacing:1px;padding:4px 16px;border-radius:999px;border:3px solid var(--ink)}}
.mf .m .pill{{background:#fff;color:var(--grey)}}
.mf .f .pill{{background:var(--green);color:#fff;margin-top:4px}}
.mf .m p{{font-family:'Lilita';font-size:{pick(v, '32px', '40px')};line-height:1.1;color:#6f685d;text-decoration:line-through;
  text-decoration-thickness:3px;text-decoration-color:var(--pink)}}
.mf .f p{{font-size:{pick(v, '26px', '33px')};font-weight:600;line-height:1.25}}
.mf .f b{{font-weight:800;background:var(--pinkl);padding:0 6px;border-radius:6px}}
"""
    items = "".join(f'<div class="card"><div class="m"><span class="pill">MITOS</span><p>“{m}”</p></div>'
                    f'<div class="f"><span class="pill">FAKTA</span><p>{f}</p></div></div>' for m, f in MITOS)
    body = f"""{header(i)}
{title('Biar nggak salah paham', 'MITOS <span class="pk">vs</span> <span class="mk">FAKTA</span>')}
<div class="grow"><div class="mf">{items}</div></div>
{footer(i)}"""
    return page(w, h, v, css, body)


# =========================================================================================
# 6. cara simpan
# =========================================================================================
TIPS = [
    "Begitu susu sampai, langsung masukkan ke kulkas atau freezer.",
    "Simpan di rak dalam kulkas, jangan di pintu (suhunya naik-turun).",
    "Susu beku: cairkan di kulkas, kocok dulu sebelum diminum.",
    "<b>Raw milk wajib direbus</b> sampai mendidih sebelum diminum.",
]


def s_simpan(w, h, v, i=6):
    icons = [I_SNOW, I_THERMO, I_FRIDGE, I_SUN]
    css = f"""
.meter{{display:flex;flex-direction:column;gap:{pick(v, '16px', '22px')};padding:{pick(v, '24px 26px', '30px 30px')}}}
.mrow{{display:grid;grid-template-columns:{pick(v, '78px 270px 1fr', '88px 290px 1fr')};align-items:center;gap:18px}}
.mrow .icb{{width:{pick(v, '78px', '88px')};height:{pick(v, '78px', '88px')}}}
.mrow:nth-child(1) .icb{{background:#DDEBFA}}
.mrow:nth-child(4) .icb{{background:#FFE7B8}}
.mrow h3{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '36px', '40px')};line-height:1}}
.mrow h3 small{{display:block;font-family:'Baloo';font-weight:600;font-size:{pick(v, '20px', '22px')};color:#6f685d;margin-top:4px}}
.bar{{position:relative;height:{pick(v, '58px', '64px')};border-radius:999px;background:#F1ECE2;border:3px solid var(--ink);overflow:hidden}}
.bar i{{position:absolute;left:0;top:0;bottom:0;background:var(--pink);border-right:3px solid var(--ink)}}
.mrow:nth-child(1) .bar i{{background:#9CC6F0}}
.mrow:nth-child(4) .bar i{{background:#F5C25B}}
.bar b{{position:absolute;right:20px;top:50%;transform:translateY(-50%);font-family:'Lilita';font-weight:400;
  font-size:{pick(v, '32px', '36px')};white-space:nowrap}}
.tips{{background:var(--ink);color:#fff;border-radius:26px;padding:{pick(v, '22px 28px', '30px 32px')};box-shadow:7px 7px 0 var(--pink)}}
.tips h3{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '34px', '38px')};color:var(--pink);margin-bottom:8px}}
.tips li{{list-style:none;display:flex;gap:14px;align-items:flex-start;font-size:{pick(v, '24px', '28px')};font-weight:600;line-height:1.25;
  margin-top:{pick(v, '8px', '12px')}}}
.tips li i{{flex:none;width:30px;height:30px;margin-top:2px;border-radius:50%;background:var(--pink);color:var(--ink);display:grid;place-items:center}}
.tips li i svg{{width:22px;height:22px}}
.tips li b{{color:var(--pink);font-weight:800}}
"""
    rows = "".join(
        f'<div class="mrow"><div class="icb">{icons[n]}</div><h3>{t}<small>{d}</small></h3>'
        f'<div class="bar"><i style="width:{pct}%"></i><b>{lama}</b></div></div>'
        for n, (t, d, lama, pct) in enumerate(SIMPAN))
    tips = "".join(f"<li><i>{I_CHECK}</i><span>{t}</span></li>" for t in TIPS)
    body = f"""{header(i)}
{title('Biar tetap segar sampai tetes terakhir', 'CARA <span class="mk">SIMPAN</span> SUSU MURNI')}
<div class="grow">
<div class="card meter">{rows}</div>
<div class="tips"><h3>Tips simpan</h3><ul>{tips}</ul></div>
</div>
{footer(i)}"""
    return page(w, h, v, css, body)


# =========================================================================================
# 7. CTA order
# =========================================================================================
def s_order(w, h, v, i=7):
    css = f"""
.ttl h1{{font-size:{pick(v, '92px', '100px')}}}
.prod{{display:flex;flex-direction:{pick(v, 'row', 'column')};gap:26px}}
.pc{{flex:1;position:relative;padding:{pick(v, '26px 26px 24px', '22px 32px 20px')};overflow:hidden}}
.pc.dark{{background:var(--ink);color:#fff;box-shadow:7px 7px 0 var(--pink)}}
.pc .tg{{display:inline-block;font-family:'Lilita';font-size:22px;letter-spacing:1.5px;padding:3px 14px;border-radius:999px;
  border:3px solid var(--ink);background:var(--pinkl);color:var(--ink)}}
.pc.dark .tg{{background:var(--pink)}}
.pc h3{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '42px', '46px')};line-height:1;margin-top:12px}}
.pc .pr{{font-family:'Lilita';font-size:{pick(v, '76px', '88px')};line-height:1;margin-top:10px;white-space:nowrap}}
.pc .pr small{{font-size:.42em}}
.pc .pr .rp{{font-size:.45em;vertical-align:top;position:relative;top:8px;margin-right:4px}}
.pc p{{font-size:{pick(v, '22px', '25px')};font-weight:600;margin-top:8px;line-height:1.2}}
.pc p b{{background:var(--pink);color:var(--ink);padding:0 6px;border-radius:6px}}
.chips{{display:flex;flex-wrap:wrap;gap:12px}}
.chip{{display:flex;align-items:center;gap:10px;background:#fff;border:3px solid var(--ink);border-radius:999px;padding:6px 18px 6px 8px;
  font-weight:700;font-size:{pick(v, '23px', '26px')}}}
.chip i{{display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:var(--green);color:#fff}}
.chip i svg{{width:24px;height:24px}}
.wa{{position:relative;display:flex;align-items:center;gap:26px;background:var(--pink);border:3px solid var(--ink);border-radius:30px;
  padding:{pick(v, '22px 30px', '28px 34px')};box-shadow:8px 8px 0 var(--ink)}}
.wa .bag{{position:absolute;right:18px;bottom:-6px;height:{pick(v, '210px', '250px')};filter:drop-shadow(6px 8px 0 rgba(26,26,26,.25))}}
.wa .ic{{flex:none;display:grid;place-items:center;width:{pick(v, '88px', '98px')};height:{pick(v, '88px', '98px')};border-radius:50%;
  background:var(--ink);color:#fff}}
.wa .ic svg{{width:60%;height:60%}}
.wa small{{font-size:{pick(v, '24px', '27px')};font-weight:700}}
.wa b{{display:block;font-family:'Lilita';font-weight:400;font-size:{pick(v, '64px', '72px')};line-height:1}}
"""
    chips = "".join(f'<div class="chip"><i>{I_CHECK}</i>{t}</div>' for t in [
        "Kemasan 1 liter", "Antar / COD", f"Gratis ongkir {ONGKIR_GRATIS}", "Luar area ongkir sesuai jarak"])
    body = f"""{header(i)}
{title('Sudah tahu bedanya?', 'YUK, PINDAH KE <span class="mk">SUSU MURNI!</span>')}
<div class="grow">
<div class="prod">
  <div class="card pc dark"><span class="tg">MATANG</span><h3>Pasteurisasi</h3>
    <div class="pr"><span class="rp">Rp</span>{HARGA_PASTEUR}<small>/liter</small></div><p>Siap diminum langsung.</p></div>
  <div class="card pc"><span class="tg">MENTAH</span><h3>Raw Milk</h3>
    <div class="pr"><span class="rp">Rp</span>{HARGA_RAW}<small>/liter</small></div><p><b>Wajib direbus</b> sebelum diminum.</p></div>
</div>
<div class="chips">{chips}</div>
<div class="wa"><span class="ic">{ICON_WA}</span><div><small>Order via WhatsApp</small><b>{WA}</b></div>
  <img class="bag" src="{BAG}"></div>
</div>
{footer(i, 'Order')}"""
    return page(w, h, v, css, body)


CAROUSEL = [
    ("01-cover", s_cover), ("02-manfaat", s_manfaat), ("03-keunggulan", s_keunggulan), ("04-perbandingan", s_banding),
    ("05-mitos-fakta", s_mitos), ("06-cara-simpan", s_simpan), ("07-order", s_order),
]


# =========================================================================================
# poster tunggal
# =========================================================================================
def p_perbandingan(w, h, v):
    css = (f".ttl h1{{font-size:{pick(v, '84px', '92px')}}}.ttl h1 .l{{display:block;white-space:nowrap}}"
           ".ttl h1 .pk{font-family:'Pacifico';font-size:.55em;margin-right:14px;position:relative;top:-12px}")
    body = f"""{header()}
{title('Kenali sebelum minum', '<span class="l">SUSU <span class="mk">MURNI</span></span><span class="l"><span class="pk">vs</span>SUSU KEMASAN</span>')}
<div class="grow">{compare_table(v, compact=True)}</div>
<p class="note">Gambaran umum susu UHT di pasaran, tidak merujuk merek tertentu. Pasteurisasi Rp{HARGA_PASTEUR} · Raw milk
Rp{HARGA_RAW} per liter (raw milk wajib direbus).</p>
{footer()}"""
    return page(w, h, v, css, body)


def p_simpan(w, h, v):
    return s_simpan(w, h, v, i=None)  # i=None: tanpa nomor halaman, footer berisi kontak


def p_murni(w, h, v):
    css = f"""
.hero{{position:relative;display:flex;align-items:center;gap:20px}}
.hero .txt{{flex:1}}
.hero .kick{{font-family:'Pacifico';color:var(--pink);font-size:{pick(v, '44px', '52px')};line-height:1.3}}
.hero h1{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '170px', '190px')};line-height:.85}}
.hero h1 span{{display:block;font-size:.62em}}
.hero .disc{{flex:none;width:{pick(v, '360px', '430px')};height:{pick(v, '360px', '430px')};border-radius:50%;background:var(--pink);
  border:4px solid var(--ink);display:grid;place-items:center}}
.hero .disc img{{height:{pick(v, '400px', '450px')};margin-top:-40px;filter:drop-shadow(8px 10px 0 rgba(26,26,26,.25))}}
.no{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.no div{{display:flex;align-items:center;gap:14px;padding:{pick(v, '14px 20px', '18px 22px')};font-family:'Lilita';
  font-size:{pick(v, '32px', '36px')};box-shadow:5px 5px 0 var(--ink)}}
.no i{{flex:none;width:44px;height:44px;border-radius:50%;background:var(--ink);color:#fff;display:grid;place-items:center;
  font-style:normal;font-size:30px;line-height:1}}
.fresh{{display:flex;align-items:center;gap:20px;background:var(--ink);color:#fff;border-radius:26px;padding:{pick(v, '22px 28px', '26px 30px')};
  box-shadow:7px 7px 0 var(--pink)}}
.fresh .icb{{width:{pick(v, '80px', '90px')};height:{pick(v, '80px', '90px')};background:var(--pink)}}
.fresh h3{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '38px', '42px')};line-height:1}}
.fresh p{{font-size:{pick(v, '23px', '26px')};font-weight:600;opacity:.85;margin-top:6px}}
.price{{display:flex;gap:16px}}
.price div{{flex:1;padding:{pick(v, '14px 20px', '18px 22px')};box-shadow:5px 5px 0 var(--ink)}}
.price small{{font-weight:700;font-size:{pick(v, '22px', '24px')};color:#5d574e}}
.price b{{display:block;font-family:'Lilita';font-weight:400;font-size:{pick(v, '48px', '56px')};line-height:1}}
.price b span{{font-size:.5em}}
"""
    nos = "".join(f'<div class="card"><i>×</i>Tanpa {t}</div>' for t in ["gula", "perisa", "penstabil", "pengawet"])
    body = f"""{header()}
<div class="grow">
<div class="hero"><div class="txt"><div class="kick">Isinya cuma susu</div><h1>100%<span>SUSU.</span></h1></div>
  <div class="disc"><img src="{BAG}"></div></div>
<div class="no">{nos}</div>
<div class="fresh"><div class="icb">{I_CLOCK}</div><div><h3>Diperah di hari pengiriman</h3>
  <p>Langsung dari peternakan, bukan susu yang lama di rak.</p></div></div>
<div class="price"><div class="card"><small>Pasteurisasi (matang)</small><b>Rp{HARGA_PASTEUR}<span>/liter</span></b></div>
  <div class="card"><small>Raw milk (wajib direbus)</small><b>Rp{HARGA_RAW}<span>/liter</span></b></div></div>
</div>
{footer()}"""
    return page(w, h, v, css, body)


SINGLES = [("S1-perbandingan", p_perbandingan), ("S2-cara-simpan", p_simpan), ("S3-100-persen-susu", p_murni)]


# =========================================================================================
def preview():
    sheet([[OUT / fmt / f"{n}.png" for n, _ in CAROUSEL] for fmt in CAROUSEL_FMT], OUT / "preview-edukasi.jpg")
    sheet([[OUT / fmt / f"{n}.png" for n, _ in SINGLES] for fmt in SINGLE_FMT], OUT / "preview-edukasi-single.jpg")


def main():
    do_render = "--no-render" not in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    SRC.mkdir(parents=True, exist_ok=True)
    jobs = [(fmt, n, w, h, fn) for fmt, (w, h) in CAROUSEL_FMT.items() for n, fn in CAROUSEL]
    jobs += [(fmt, n, w, h, fn) for fmt, (w, h) in SINGLE_FMT.items() for n, fn in SINGLES]
    for fmt, name, w, h, fn in jobs:
        if only and not any(o in f"{fmt}-{name}" for o in only):
            continue
        (OUT / fmt).mkdir(parents=True, exist_ok=True)
        html = SRC / f"{fmt}-{name}.html"
        html.write_text(fn(w, h, fmt.endswith("9x16")), encoding="utf-8")
        if do_render:
            png = OUT / fmt / f"{name}.png"
            render(html, png, w, h)
            print(png.relative_to(ROOT))
    if do_render:
        preview()


if __name__ == "__main__":
    main()
