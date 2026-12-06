#!/usr/bin/env python3
"""5 poster tunggal tambahan "It's Nyusu Time" (di luar carousel launching).

Pakai:  python3 scripts/build_singles.py              (semua, render PNG)
        python3 scripts/build_singles.py stok         (hanya yang namanya mengandung "stok")
        python3 scripts/build_singles.py --no-render  (HTML saja)

Hasil:  posts/single-4x5/*.png    1080x1350
        posts/single-9x16/*.png   1080x1920
        posts/src/single-*.html

Komponen, harga, dan kontak diambil dari build_posts.py supaya tetap satu sumber.
Script ini tidak menyentuh PNG carousel.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_posts import (  # noqa: E402
    HARGA_PASTEUR, HARGA_RAW, HANDLE, ONGKIR_GRATIS, ongkir, HITAM, ICON_IG, ICON_TH, ICON_TT, ICON_WA, IMG, LOGO, NOTE, OUT, ROOT, SRC,
    WA, footer, page, price_card, render, spots, sticker,
)

FORMATS = {"single-4x5": (1080, 1350), "single-9x16": (1080, 1920)}


def spots_fill(w, h, seed, spec, fill):
    return spots(w, h, seed, spec).replace(f'fill="{HITAM}"', f'fill="{fill}"')


# ---- komponen tambahan -------------------------------------------------------
EXTRA_CSS = """
.head-row{display:flex;align-items:center;gap:24px;width:100%}
.head-row .logo{flex:none;width:190px;height:190px}
.head-row .script{font-size:44px;line-height:1.3}
.head-col{display:flex;flex-direction:column;align-items:center;text-align:center;width:100%}
.head-col .logo{width:220px;height:220px;margin-bottom:4px}
.head-col .script{font-size:52px;line-height:1.3}
.sub{font-size:30px;font-weight:700;line-height:1.15;margin-top:12px}

.burst{position:absolute;z-index:3;width:320px;height:320px;border-radius:50%;display:flex;flex-direction:column;
  align-items:center;justify-content:center;border:6px solid var(--ink);transform:rotate(-8deg);
  outline:4px dashed currentColor;outline-offset:-24px}
.burst .k{font-weight:800;font-size:26px;letter-spacing:3px}
.burst .v{font-family:'Lilita';font-size:70px;line-height:1;white-space:nowrap}
.burst .v span{font-size:30px;vertical-align:top;position:relative;top:8px;margin-right:4px}
.burst .u{font-weight:800;font-size:26px}
.burst.ink{background:var(--ink);color:#fff;box-shadow:10px 10px 0 #fff}
.burst.pink{background:var(--pink);color:var(--ink);box-shadow:10px 10px 0 var(--ink)}

.stage{position:relative;width:100%}
.stage .sticker{position:absolute}

.chips{display:flex;flex-wrap:wrap;gap:16px;justify-content:center;width:100%}
.chip{background:#fff;border:5px solid var(--ink);border-radius:999px;padding:8px 24px;font-weight:800;font-size:27px;
  box-shadow:6px 6px 0 var(--ink);white-space:nowrap}
.chip i{font-style:normal;color:var(--pink);-webkit-text-stroke:1px var(--ink);margin-right:6px}

.strip{display:flex;width:100%;border:6px solid var(--ink);border-radius:28px;overflow:hidden;box-shadow:10px 10px 0 var(--ink)}
.seg{flex:1;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:14px 24px}
.seg.dark{background:var(--ink);color:#fff}
.seg.pink{background:var(--pink);color:var(--ink);border-left:6px solid var(--ink)}
.seg small{font-weight:800;font-size:25px;line-height:1.05}
.seg small em{display:block;font-style:normal;font-weight:600;font-size:20px;opacity:.8}
.seg b{font-family:'Lilita';font-weight:400;font-size:60px;line-height:1;white-space:nowrap}
.seg b span{font-size:28px;vertical-align:top;position:relative;top:6px;margin-right:3px}
"""


def burst(cls, label, price):
    return f'<div class="burst {cls}"><div class="k">{label}</div><div class="v"><span>Rp</span>{price}</div><div class="u">per liter</div></div>'


def chips(items):
    return '<div class="chips">' + "".join(f'<div class="chip"><i>✔</i>{t}</div>' for t in items) + "</div>"


def strip():
    return f"""
<div class="strip">
  <div class="seg dark"><small>Pasteurisasi<em>matang · per liter</em></small><b><span>Rp</span>{HARGA_PASTEUR}</b></div>
  <div class="seg pink"><small>Raw Milk*<em>mentah · per liter</em></small><b><span>Rp</span>{HARGA_RAW}</b></div>
</div>"""


def head(v, script, title, sub="", title_cls=""):
    cls = "head-col" if v else "head-row"
    sub_html = f'<div class="sub">{sub}</div>' if sub else ""
    return f"""
<header class="{cls}"><img class="logo" src="{LOGO}">
  <div class="ht"><div class="script">{script}</div><h1 class="outline {title_cls}">{title}</h1>{sub_html}</div>
</header>"""


def build(w, h, css, body, spot_svg):
    return page(w, h, EXTRA_CSS + css, body, spot_svg)


# ---- 06: versi gelap ------------------------------------------------------------
def dark(w, h, v):
    css = """
.canvas{background:radial-gradient(circle at 50% 30%,#2b2b2b 0,var(--ink) 65%);color:#fff}
.content{padding:56px 70px 60px;justify-content:space-between}
.outline{text-shadow:9px 9px 0 var(--pink)}
h1{font-size:96px}
.sub{color:#fff}
.hero{width:100%;height:400px;border-color:#fff;box-shadow:12px 12px 0 var(--pink)}
.hero img{object-position:center 60%}
.prices{display:flex;gap:40px;width:100%}
.prices .pcard{flex:1;border-color:#fff}
.pcard.dark{background:#fff;color:var(--ink);box-shadow:12px 12px 0 var(--pink)}
.pcard.dark .ptag{border-color:var(--ink)}
.pcard.pink{box-shadow:12px 12px 0 #fff}
.note{color:#fff}
.note b{color:var(--ink)}
.footer{box-shadow:0 0 0 6px #fff,10px 10px 0 6px var(--pink)}
""" + ("""
.content{padding:90px 80px 250px}
h1{font-size:104px}
.head-col .logo{width:190px;height:190px}
.hero{height:400px}
.pcard{padding:54px 24px 30px}
""" if v else "")
    body = f"""
{head(v, 'Fresh setiap hari!', 'SUSU SAPI<br>LITERAN' if v else 'SUSU SAPI LITERAN', 'Asli dari peternakan · kemasan 1 liter · bisa antar/COD')}
{sticker('8.jpeg', 'hero')}
<div class="prices">{price_card('pasteur')}{price_card('raw')}</div>
{NOTE}
{footer()}"""
    sp = [(0.0, 0.03, 110), (1.0, 0.06, 140), (1.0, 0.55, 80), (0.0, 0.5, 70), (0.04, 1.0, 130), (0.97, 1.0, 120)]
    if v:
        sp += [(0.5, 1.03, 120), (0.3, 0.98, 60)]
    return build(w, h, css, body, spots_fill(w, h, 66, sp, "#fff"))


# ---- 07 & 08: spotlight satu produk ----------------------------------------------
def spotlight(w, h, v, *, bg, script, title, sub, big, small, burst_html, chip_items, extra, mirror, seed, stage_h):
    big_side, small_side = ("right", "left") if mirror else ("left", "right")
    sh = stage_h[1] if v else stage_h[0]
    bw, bh = (700, sh - 80) if v else (620, sh - 50)
    sw, s_h = (400, 310) if v else (360, 270)
    css = f"""
.canvas{{background:{bg}}}
.content{{padding:56px 70px 60px;justify-content:space-between}}
h1{{font-size:{124 if v else 100}px;white-space:nowrap}}
.stage{{height:{sh}px}}
.stage .big{{{big_side}:0;top:30px;width:{bw}px;height:{bh}px;transform:rotate({3 if mirror else -3}deg)}}
.stage .small{{{small_side}:0;top:0;width:{sw}px;height:{s_h}px;transform:rotate({-4 if mirror else 4}deg);z-index:2}}
.stage .burst{{{small_side}:{30 if v else 24}px;bottom:{0 if v else -14}px}}
""" + ("""
.content{padding:100px 80px 270px}
.burst{width:340px;height:340px}
""" if v else "")
    body = f"""
{head(v, script, title, sub)}
<div class="stage">{sticker(big, 'big')}{sticker(small, 'small')}{burst_html}</div>
{chips(chip_items)}
{extra}
{footer()}"""
    sp = [(0.0, 0.04, 110), (1.0, 0.03, 130), (1.0, 0.5, 80), (0.0, 0.62, 70), (0.05, 1.0, 120), (0.96, 1.0, 120)]
    if v:
        sp += [(0.5, 1.03, 110)]
    return build(w, h, css, body, spots(w, h, seed, sp))


def pasteur(w, h, v):
    return spotlight(
        w, h, v, bg="radial-gradient(circle at 50% 40%,#F7A9B0 0,var(--pink) 70%)",
        script="Susu sapi", title="PASTEURISASI", sub="Sudah matang, siap diminum &amp; diolah",
        big="7.jpeg", small="10.jpg", burst_html=burst("ink", "CUMA", HARGA_PASTEUR),
        chip_items=["Sudah dipasteurisasi", "Fresh setiap hari", "Kemasan 1 liter", "Bisa antar / COD"],
        extra="", mirror=False, seed=77, stage_h=(620, 760),
    )


def rawmilk(w, h, v):
    tips_css = ""
    tips = f"""
<style>
.tips{{width:100%;background:var(--ink);color:#fff;border:6px solid var(--ink);border-radius:28px;padding:18px 26px 22px;
  box-shadow:10px 10px 0 var(--pink)}}
.tips h3{{font-family:'Lilita';font-weight:400;font-size:34px;color:var(--pink);text-align:center}}
.tips .row{{display:flex;justify-content:space-between;gap:14px;margin-top:12px}}
.tips .s{{flex:1;display:flex;align-items:center;gap:10px;font-weight:700;font-size:23px;line-height:1.1}}
.tips .s b{{flex:none;display:grid;place-items:center;width:46px;height:46px;border-radius:50%;background:var(--pink);
  color:var(--ink);font-family:'Lilita';font-weight:400;font-size:26px}}
</style>{tips_css}
<div class="tips"><h3>Wajib direbus dulu sebelum diminum ya!</h3>
  <div class="row">
    <div class="s"><b>1</b>Rebus sampai mendidih</div>
    <div class="s"><b>2</b>Dinginkan sebentar</div>
    <div class="s"><b>3</b>Siap diminum / simpan di kulkas</div>
  </div></div>"""
    return spotlight(
        w, h, v, bg="radial-gradient(circle at 50% 40%,#fffdf8 0,var(--cream) 62%)",
        script="Susu sapi mentah", title="RAW MILK", sub="Murni tanpa proses, segar dari peternakan",
        big="9.jpeg", small="5.jpeg", burst_html=burst("pink", "CUMA", HARGA_RAW),
        chip_items=["Murni tanpa proses", "Kemasan 1 liter", "Bisa antar / COD"],
        extra=tips, mirror=True, seed=88, stage_h=(470, 600),
    )


# ---- 09: dari peternakan ke rumah ----------------------------------------------------
def peternakan(w, h, v):
    css = """
.canvas{background:radial-gradient(circle at 50% 35%,#fffdf8 0,#EEF0DC 70%)}
.content{padding:56px 70px 60px;justify-content:space-between}
h1{font-size:88px}
.photos{position:relative;width:100%;height:330px}
.photos .sticker{position:absolute;width:470px;height:300px}
.photos .a{left:0;top:10px;transform:rotate(-3deg)}
.photos .b{right:0;top:20px;transform:rotate(3deg)}
.flow{display:flex;align-items:flex-start;justify-content:space-between;width:100%}
.step{width:270px;text-align:center}
.step .c{width:150px;height:150px;margin:0 auto;border-radius:50%;background:#fff;border:6px solid var(--ink);
  display:grid;place-items:center;font-size:76px;box-shadow:8px 8px 0 var(--ink)}
.step:nth-child(3) .c{background:var(--pink)}
.step h3{font-family:'Lilita';font-weight:400;font-size:32px;margin-top:16px;line-height:1}
.step p{font-size:22px;font-weight:600;line-height:1.15;margin-top:4px}
.arrow{flex:none;margin-top:58px;font-family:'Lilita';font-size:54px;color:var(--ink)}
""" + ("""
.content{padding:100px 80px 270px}
h1{font-size:104px}
.photos{height:420px}
.photos .sticker{width:500px;height:380px}
.photos .a{left:-20px}
.photos .b{right:-20px;top:30px}
""" if v else "")
    body = f"""
{head(v, 'Dari peternakan,', 'LANGSUNG KE<br>RUMAHMU!')}
<div class="photos">{sticker('12.jpg', 'a')}{sticker('11.jpg', 'b')}</div>
<div class="flow">
  <div class="step"><div class="c">🐄</div><h3>Peternakan</h3><p>Susu sapi segar asli dari peternak</p></div>
  <div class="arrow">&rarr;</div>
  <div class="step"><div class="c">🥛</div><h3>Kemasan 1 Liter</h3><p>Fresh setiap hari, siap kirim</p></div>
  <div class="arrow">&rarr;</div>
  <div class="step"><div class="c">🛵</div><h3>Sampai Rumah</h3><p>Gratis ongkir {ONGKIR_GRATIS}, luar area sesuai jarak</p></div>
</div>
{strip()}
{NOTE}
{footer()}"""
    sp = [(0.0, 0.03, 120), (1.0, 0.04, 120), (0.0, 0.55, 70), (1.0, 0.62, 80), (0.05, 1.0, 120), (0.96, 1.0, 120)]
    if v:
        sp += [(0.5, 1.03, 110)]
    return build(w, h, css, body, spots(w, h, 99, sp))


# ---- 10: stok ready hari ini ------------------------------------------------------------
def stok(w, h, v):
    css = """
.canvas{background:radial-gradient(circle at 50% 30%,#F7A9B0 0,var(--pink) 70%)}
.content{padding:50px 70px 60px;justify-content:space-between}
.top{display:flex;align-items:center;justify-content:space-between;width:100%}
.top .logo{width:180px;height:180px}
.top .script{font-size:50px;text-align:right;line-height:1.25}
.stamp{position:relative;transform:rotate(-5deg);background:#fff;border:7px solid var(--ink);border-radius:26px;
  padding:14px 40px 18px;text-align:center;box-shadow:12px 12px 0 var(--ink)}
.stamp::before{content:"";position:absolute;inset:8px;border:4px dashed var(--ink);border-radius:18px;opacity:.5}
.stamp h1{font-family:'Lilita';font-weight:400;font-size:120px;line-height:.95;color:var(--ink)}
.stamp p{font-family:'Lilita';font-size:50px;color:#fff;background:var(--ink);display:inline-block;padding:2px 26px;
  border-radius:999px;margin-top:6px;transform:rotate(2deg)}
.photos{position:relative;width:100%;height:380px}
.photos .sticker{position:absolute;width:290px;height:360px;top:10px}
.photos .a{left:0;transform:rotate(-6deg)}
.photos .b{left:50%;margin-left:-145px;top:0;transform:rotate(2deg);z-index:2}
.photos .c{right:0;transform:rotate(6deg)}
.wa{width:100%;background:var(--ink);color:#fff;border:6px solid var(--ink);border-radius:30px;padding:20px 30px;
  box-shadow:12px 12px 0 #fff;text-align:center}
.wa-ongkir{display:flex;justify-content:center;margin:-50px 0 12px}
.wa-ongkir .ongkir{margin:0}
.wa .lbl{font-family:'Lilita';font-size:32px;color:var(--pink)}
.wa .row{display:flex;align-items:center;justify-content:center;gap:16px;margin-top:4px}
.wa .ic{display:grid;place-items:center;width:78px;height:78px;border-radius:50%;background:var(--pink);color:var(--ink)}
.wa .ic svg{width:52px;height:52px}
.wa .num{font-family:'Lilita';font-size:78px;line-height:1}
.wa .soc{display:flex;align-items:center;justify-content:center;gap:10px;margin-top:12px;font-family:'Lilita';font-size:36px}
.wa .soc .ic{width:50px;height:50px;background:#fff}
.wa .soc .ic svg{width:32px;height:32px}
""" + ("""
.content{padding:100px 80px 270px}
.top .logo{width:220px;height:220px}
.stamp h1{font-size:140px}
.photos{height:520px}
.photos .sticker{width:320px;height:480px}
.photos .b{margin-left:-160px}
.wa .num{font-size:84px}
""" if v else "")
    body = f"""
<div class="top"><img class="logo" src="{LOGO}"><div class="script">Fresh<br>setiap hari!</div></div>
<div class="stamp"><h1>STOK READY</h1><p>HARI INI!</p></div>
<div class="photos">{sticker('3.jpeg', 'a')}{sticker('1.jpeg', 'b')}{sticker('4.jpeg', 'c')}</div>
{strip()}
<div class="wa">
  <div class="wa-ongkir">{ongkir()}</div>
  <div class="lbl">Chat sekarang, bisa antar / COD!</div>
  <div class="row"><span class="ic">{ICON_WA}</span><span class="num">{WA}</span></div>
  <div class="soc"><span class="ic">{ICON_IG}</span><span class="ic">{ICON_TT}</span><span class="ic">{ICON_TH}</span>&nbsp;{HANDLE}</div>
</div>"""
    sp = [(1.0, 0.25, 90), (0.0, 0.4, 80), (1.0, 0.7, 70), (0.0, 1.0, 120), (1.0, 1.0, 120)]
    if v:
        sp += [(0.5, 1.03, 110), (0.0, 0.03, 90)]
    return build(w, h, css, body, spots(w, h, 111, sp))


POSTERS = [
    ("06-dark-harga", dark),
    ("07-spotlight-pasteurisasi", pasteur),
    ("08-spotlight-rawmilk", rawmilk),
    ("09-dari-peternakan", peternakan),
    ("10-stok-ready", stok),
]


def main():
    do_render = "--no-render" not in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    SRC.mkdir(parents=True, exist_ok=True)
    for fmt, (w, h) in FORMATS.items():
        (OUT / fmt).mkdir(parents=True, exist_ok=True)
        for name, fn in POSTERS:
            if only and not any(o in name for o in only):
                continue
            html = SRC / f"{fmt}-{name}.html"
            html.write_text(fn(w, h, fmt.endswith("9x16")), encoding="utf-8")
            if do_render:
                png = OUT / fmt / f"{name}.png"
                render(html, png, w, h)
                print(png.relative_to(ROOT))


if __name__ == "__main__":
    main()
