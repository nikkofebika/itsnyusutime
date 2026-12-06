#!/usr/bin/env python3
"""Grid 3 foto Instagram tema "Toko Susu Buka Lagi" (panorama nyambung, 3:4 per foto).

Pakai:  python3 scripts/build_grid2.py

Konsep: etalase toko It's Nyusu Time yang baru buka lagi.
  - kanopi garis pink-putih, lampu gantung, dan lantai motif sapi nyambung lintas 3 foto
  - kiri: papan gantung "BUKA LAGI!" + sapi menyapa
  - tengah: etalase kaca berisi produk + label harga
  - kanan: papan kapur cara pesan (WA, ongkir, COD)
Hasil di posts/grid-toko-buka/ (urutan upload: 1-kanan, 2-tengah, 3-kiri).
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_posts import (  # noqa: E402
    HARGA_PASTEUR, HARGA_RAW, HANDLE, HITAM, ICON_IG, ICON_TH, ICON_TT, ICON_WA, IMG, LOGO, ONGKIR_GRATIS, OUT, PINK,
    SRC, WA, blob_path, page, render,
)
from build_grid import mini_contact  # noqa: E402

W, H, TILE = 3240, 1440, 1080
DEST = OUT / "grid-toko-buka"
FLOOR_Y = 1262


# ---- dekorasi lintas foto -----------------------------------------------------------
def awning():
    sw, top, edge, r = 90, 44, 214, 45
    stripes, scallops = "", ""
    for i in range(W // sw):
        x = i * sw
        col = PINK if i % 2 == 0 else "#fff"
        stripes += f'<rect x="{x}" y="0" width="{sw}" height="{edge}" fill="{col}"/>'
        scallops += (f'<path d="M{x},{edge} A{r},{r} 0 0 0 {x + sw},{edge}Z" fill="{col}" stroke="{HITAM}" '
                     f'stroke-width="6" stroke-linejoin="round"/>')
    return (f'<rect x="0" y="{edge}" width="{W}" height="90" fill="url(#awnShade)"/>'
            f'{stripes}{scallops}'
            f'<line x1="0" y1="{edge}" x2="{W}" y2="{edge}" stroke="{HITAM}" stroke-width="3" opacity=".25"/>'
            f'<rect x="0" y="0" width="{W}" height="{top}" fill="{HITAM}"/>')


def lights():
    """kabel lampu melengkung di antara pengait tiap 540px; bohlam tiap ~90px"""
    hooks = list(range(0, W + 1, 540))
    y0, sag = 292, 64
    d = f"M{hooks[0]},{y0}"
    bulbs = ""
    for a, b in zip(hooks, hooks[1:]):
        mx = (a + b) / 2
        d += f" Q{mx},{y0 + 2 * sag} {b},{y0}"
        for k in range(1, 6):
            t = k / 6
            x = (1 - t) ** 2 * a + 2 * (1 - t) * t * mx + t * t * b
            y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * (y0 + 2 * sag) + t * t * y0
            bulbs += (f'<circle cx="{x:.0f}" cy="{y + 26:.0f}" r="34" fill="url(#glow)"/>'
                      f'<rect x="{x - 7:.0f}" y="{y - 2:.0f}" width="14" height="14" rx="3" fill="{HITAM}"/>'
                      f'<ellipse cx="{x:.0f}" cy="{y + 24:.0f}" rx="11" ry="14" fill="#FFE07A" stroke="{HITAM}" stroke-width="3"/>')
    hooks_svg = "".join(f'<circle cx="{x}" cy="{y0}" r="7" fill="{HITAM}"/>' for x in hooks)
    return f'<path d="{d}" fill="none" stroke="{HITAM}" stroke-width="4"/>{bulbs}{hooks_svg}'


def floor():
    rng = random.Random(2024)
    spec = [(140, 1360, 70), (520, 1330, 55), (1080, 1365, 80), (1560, 1320, 50), (1900, 1375, 65),
            (2160, 1340, 75), (2600, 1380, 60), (2980, 1325, 55), (3240, 1370, 70), (0, 1300, 40)]
    spots = "".join(f'<path d="{blob_path(x, y, r, rng)}"/>' for x, y, r in spec)
    return (f'<rect x="0" y="{FLOOR_Y}" width="{W}" height="{H - FLOOR_Y}" fill="#fff"/>'
            f'<g clip-path="url(#floorClip)" fill="{HITAM}">{spots}</g>'
            f'<rect x="0" y="{FLOOR_Y}" width="{W}" height="22" fill="{HITAM}" opacity=".12"/>'
            f'<line x1="0" y1="{FLOOR_Y}" x2="{W}" y2="{FLOOR_Y}" stroke="{HITAM}" stroke-width="8"/>')


def scene():
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="#FFE9A0" stop-opacity=".9"/>'
            f'<stop offset="1" stop-color="#FFE9A0" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="awnShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{HITAM}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{HITAM}" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="floorClip"><rect x="0" y="{FLOOR_Y}" width="{W}" height="{H - FLOOR_Y}"/></clipPath></defs>')
    return (f'<svg class="scene" viewBox="0 0 {W} {H}">{defs}{floor()}{awning()}</svg>'
            f'<svg class="scene lights" viewBox="0 0 {W} {H}">{lights()}</svg>')


CSS = """
.canvas{background:
  repeating-linear-gradient(90deg,rgba(240,138,147,.07) 0 44px,transparent 44px 88px),
  linear-gradient(180deg,#FFF8EC 0,#FBEFE0 100%)}
.content{display:block}
.scene{position:absolute;inset:0;width:100%;height:100%;z-index:0}
.scene.lights{z-index:1}
.panel{position:absolute;top:0;width:1080px;height:1440px;z-index:2}
.p1{left:0}.p2{left:1080px}.p3{left:2160px}
.mini{display:flex;align-items:center;gap:10px;background:var(--ink);color:#fff;border-radius:999px;padding:10px 26px 10px 12px;
  box-shadow:0 0 0 5px #fff,8px 8px 0 5px var(--pink);white-space:nowrap}
.mini .ic{display:grid;place-items:center;width:48px;height:48px;border-radius:50%;background:var(--pink);color:var(--ink)}
.mini .ic svg{width:32px;height:32px}
.mini b{font-family:'Lilita';font-weight:400;font-size:32px;margin-left:4px}
.mini .sep{width:3px;height:40px;background:rgba(255,255,255,.3);margin:0 10px}
.panel .mini{position:absolute;left:50%;top:1176px;transform:translateX(-50%)}

/* ---------- kiri: papan BUKA LAGI ---------- */
.strings{position:absolute;inset:0;width:1080px;height:1440px}
.sign{position:absolute;left:100px;top:418px;width:880px;height:440px;transform:rotate(-2.5deg);transform-origin:50% 0;
  background:var(--pink);border:8px solid var(--ink);border-radius:30px;box-shadow:14px 14px 0 var(--ink);
  display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.sign::before{content:"";position:absolute;inset:14px;border:4px dashed rgba(255,255,255,.85);border-radius:20px}
.sign .nail{position:absolute;top:22px;width:22px;height:22px;border-radius:50%;background:var(--ink)}
.sign .nail.l{left:150px}.sign .nail.r{right:150px}
.sign .brand{font-family:'Pacifico';font-size:52px;color:#fff;-webkit-text-stroke:9px var(--ink);paint-order:stroke fill;
  text-shadow:5px 5px 0 var(--ink);line-height:1.2;margin-top:18px}
.sign h1{font-size:150px;margin-top:4px}
.sign .ribbon{margin-top:22px;background:var(--ink);color:#fff;font-family:'Lilita';font-size:40px;letter-spacing:2px;
  padding:6px 34px;border-radius:999px;transform:rotate(2deg)}
.cow{position:absolute;left:70px;top:900px;width:270px;height:270px;filter:drop-shadow(8px 8px 0 rgba(26,26,26,.2))}
.bubble{position:absolute;left:380px;top:930px;width:620px;background:#fff;border:6px solid var(--ink);border-radius:30px;
  padding:20px 30px;font-size:34px;font-weight:700;line-height:1.2;box-shadow:8px 8px 0 var(--ink)}
.bubble::before{content:"";position:absolute;left:-34px;top:46px;border:16px solid transparent;border-right:28px solid var(--ink)}
.bubble b{font-family:'Lilita';font-weight:400;font-size:44px;color:var(--pink);-webkit-text-stroke:2px var(--ink);paint-order:stroke fill}

/* ---------- tengah: etalase ---------- */
.p2 .head{position:absolute;top:396px;left:0;width:100%;text-align:center}
.head .script{font-size:56px;line-height:1.2}
.head h1{font-size:104px}
.window{position:absolute;left:84px;top:606px;width:912px;height:430px;background:var(--ink);border:14px solid var(--ink);
  border-radius:22px;display:grid;grid-template-columns:1fr 1fr;gap:14px;box-shadow:14px 14px 0 rgba(26,26,26,.18)}
.pane{position:relative;overflow:hidden;border-radius:8px;background:#fff}
.pane img{width:100%;height:100%;object-fit:cover;display:block}
.pane::after{content:"";position:absolute;inset:0;
  background:linear-gradient(118deg,transparent 18%,rgba(255,255,255,.42) 20%,rgba(255,255,255,.12) 27%,transparent 29%,
  transparent 36%,rgba(255,255,255,.3) 37.5%,transparent 41%)}
.tag{position:absolute;z-index:2;bottom:22px;left:50%;width:330px;margin-left:-165px;background:#fff;border:6px solid var(--ink);
  border-radius:18px;padding:14px 16px 12px;text-align:center;box-shadow:7px 7px 0 var(--ink)}
.tag.raw{background:var(--pink)}
.tag::before{content:"";position:absolute;top:12px;left:50%;width:16px;height:16px;margin-left:-8px;border-radius:50%;
  background:var(--cream);border:4px solid var(--ink)}
.tag .t1{font-family:'Lilita';font-size:30px;margin-top:24px;letter-spacing:1px}
.tag .t2{font-family:'Lilita';font-size:66px;line-height:1;white-space:nowrap}
.tag .t2 span{font-size:30px;vertical-align:top;position:relative;top:6px;margin-right:3px}
.tag .t3{font-weight:800;font-size:20px}
.tag.l{transform:rotate(-4deg)}.tag.r{transform:rotate(4deg)}
.ledge{position:absolute;left:62px;top:1040px;width:956px;height:36px;background:var(--pink);border:6px solid var(--ink);
  border-radius:10px;box-shadow:8px 8px 0 var(--ink)}
.p2 .chips{position:absolute;top:1098px;left:0;width:100%;display:flex;justify-content:center;gap:14px}
.chip{background:#fff;border:5px solid var(--ink);border-radius:999px;padding:4px 20px;font-weight:800;font-size:24px;
  box-shadow:5px 5px 0 var(--ink);white-space:nowrap}
.chip i{font-style:normal;color:var(--pink);margin-right:6px}

/* ---------- kanan: papan kapur ---------- */
.p3 .head{position:absolute;top:396px;left:0;width:100%;text-align:center}
.board{position:absolute;left:120px;top:612px;width:840px;height:520px;background:
  radial-gradient(circle at 20% 30%,rgba(255,255,255,.05) 0,transparent 40%),
  radial-gradient(circle at 80% 70%,rgba(255,255,255,.04) 0,transparent 45%),#2B2E2C;
  border:20px solid var(--pink);border-radius:26px;box-shadow:0 0 0 7px var(--ink),14px 14px 0 7px var(--ink);
  color:#fff;text-align:center;padding:22px 30px;z-index:2}
.board .c1{font-family:'Pacifico';font-size:38px;opacity:.95}
.board .row{display:flex;align-items:center;justify-content:center;gap:14px;margin-top:4px}
.board .ic{display:grid;place-items:center;border-radius:50%;background:var(--pink);color:var(--ink)}
.board .row .ic{width:72px;height:72px}.board .row .ic svg{width:48px;height:48px}
.board .num{font-family:'Lilita';font-size:74px;line-height:1;white-space:nowrap}
.board .soc{display:flex;align-items:center;justify-content:center;gap:8px;margin-top:12px}
.board .soc .ic{width:46px;height:46px;background:#fff}.board .soc .ic svg{width:30px;height:30px}
.board .soc b{font-family:'Lilita';font-weight:400;font-size:38px;margin-left:8px}
.board hr{border:0;border-top:4px dashed rgba(255,255,255,.4);margin:18px 30px 14px}
.board .free{font-family:'Lilita';font-size:58px;color:var(--pink);line-height:1}
.board .c2{font-size:30px;font-weight:700;margin-top:4px}
.board .c3{font-size:24px;font-weight:600;opacity:.8;margin-top:2px}
.board .c4{display:inline-block;margin-top:12px;font-family:'Lilita';font-size:32px;border:3px solid #fff;border-radius:999px;
  padding:2px 22px}
.leg{position:absolute;top:1100px;width:30px;height:170px;background:var(--pink);border:6px solid var(--ink);border-radius:8px;z-index:1}
.leg.l{left:230px;transform:rotate(9deg)}.leg.r{right:230px;transform:rotate(-9deg)}
.mat{position:absolute;left:300px;top:1300px;width:480px;height:86px;background:var(--pink);border:6px solid var(--ink);
  border-radius:14px;display:grid;place-items:center;font-family:'Lilita';font-size:34px;letter-spacing:3px;color:var(--ink);
  box-shadow:6px 6px 0 var(--ink);z-index:2}
"""


def body():
    strings = (f'<svg class="strings" viewBox="0 0 1080 1440"><g stroke="{HITAM}" stroke-width="5" stroke-linecap="round">'
               f'<line x1="250" y1="250" x2="262" y2="440"/><line x1="830" y1="250" x2="800" y2="414"/></g>'
               f'<circle cx="250" cy="250" r="9" fill="{HITAM}"/><circle cx="830" cy="250" r="9" fill="{HITAM}"/></svg>')
    return f"""
{scene()}
<div class="panel p1">
  {strings}
  <div class="sign"><span class="nail l"></span><span class="nail r"></span>
    <div class="brand">It's Nyusu Time</div>
    <h1 class="outline">BUKA LAGI!</h1>
    <div class="ribbon">MULAI HARI INI</div>
  </div>
  <img class="cow" src="{LOGO}">
  <div class="bubble"><b>Moo!</b> Kangen susu segar?<br>Sekarang kamu bisa pesan lagi! 🥛</div>
  {mini_contact()}
</div>
<div class="panel p2">
  <div class="head"><div class="script">Etalase hari ini</div><h1 class="outline">SUSU SEGAR</h1></div>
  <div class="window">
    <div class="pane"><img src="{IMG}7.jpeg">
      <div class="tag l"><div class="t1">PASTEURISASI</div><div class="t2"><span>Rp</span>{HARGA_PASTEUR}</div><div class="t3">per liter · matang</div></div></div>
    <div class="pane"><img src="{IMG}9.jpeg">
      <div class="tag raw r"><div class="t1">RAW MILK</div><div class="t2"><span>Rp</span>{HARGA_RAW}</div><div class="t3">per liter · wajib direbus</div></div></div>
  </div>
  <div class="ledge"></div>
  <div class="chips"><div class="chip"><i>✔</i>Fresh setiap hari</div><div class="chip"><i>✔</i>Kemasan 1 liter</div>
    <div class="chip"><i>✔</i>Asli dari peternakan</div></div>
  {mini_contact()}
</div>
<div class="panel p3">
  <div class="head"><div class="script">Yuk mampir &amp;</div><h1 class="outline">ORDER!</h1></div>
  <div class="leg l"></div><div class="leg r"></div>
  <div class="board">
    <div class="c1">Pesan lewat WhatsApp</div>
    <div class="row"><span class="ic">{ICON_WA}</span><span class="num">{WA}</span></div>
    <div class="soc"><span class="ic">{ICON_IG}</span><span class="ic">{ICON_TT}</span><span class="ic">{ICON_TH}</span><b>{HANDLE}</b></div>
    <hr>
    <div class="free">GRATIS ONGKIR</div>
    <div class="c2">area {ONGKIR_GRATIS}</div>
    <div class="c3">luar area: ongkir menyesuaikan jarak</div>
    <div class="c4">✔ Bisa antar / COD</div>
  </div>
  <div class="mat">SELAMAT DATANG</div>
</div>"""


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    SRC.mkdir(parents=True, exist_ok=True)
    html = SRC / "grid-toko-buka.html"
    html.write_text(page(W, H, CSS, body(), ""), encoding="utf-8")
    pano = DEST / "panorama.png"
    render(html, pano, W, H)
    im = Image.open(pano).convert("RGB")
    assert im.size == (W, H), im.size
    tiles = []
    for i, n in enumerate(["upload-3-kiri.png", "upload-2-tengah.png", "upload-1-kanan.png"]):
        t = im.crop((i * TILE, 0, (i + 1) * TILE, H))
        t.save(DEST / n)
        tiles.append(t)
        print((DEST / n).relative_to(OUT.parent))
    g = 3
    prev = Image.new("RGB", (3 * TILE + 2 * g, H), "white")
    for i, t in enumerate(tiles):
        prev.paste(t, (i * (TILE + g), 0))
    prev.thumbnail((1800, 1800))
    prev.save(DEST / "preview-grid.jpg", quality=90)


if __name__ == "__main__":
    main()
