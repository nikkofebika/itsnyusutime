#!/usr/bin/env python3
"""Grid 3 foto Instagram "Kami buka lagi!" (panorama nyambung, 3:4 per foto).

Pakai:  python3 scripts/build_grid.py

Satu kanvas 3240x1440 dirender, lalu dipotong jadi 3 foto 1080x1440:
  posts/grid-buka-lagi/upload-1-kanan.png   <- upload PERTAMA
  posts/grid-buka-lagi/upload-2-tengah.png
  posts/grid-buka-lagi/upload-3-kiri.png    <- upload TERAKHIR (tampil paling kiri)
  posts/grid-buka-lagi/panorama.png, preview-grid.jpg

Aturan: teks tidak boleh melewati garis potong x=1080 dan x=2160; yang menyeberang
hanya hiasan (bercak sapi, gelombang susu, garis rute antar).
"""
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_posts import (  # noqa: E402
    HARGA_PASTEUR, HARGA_RAW, HANDLE, HITAM, ICON_IG, ICON_TH, ICON_TT, ICON_WA, IMG, LOGO, NOTE, OUT, SRC, WA,
    ongkir, page, price_card, render, spots, sticker,
)

W, H, TILE = 3240, 1440, 1080
DEST = OUT / "grid-buka-lagi"
WAVE_Y = 1318  # puncak rata-rata gelombang susu


def milk_wave():
    """gelombang susu putih menerus sepanjang 3 foto, dengan tetesan kecil"""
    pts = []
    for x in range(0, W + 1, 20):
        y = WAVE_Y + 22 * math.sin(x / 190) + 10 * math.sin(x / 67 + 1.3)
        pts.append(f"{x},{y:.1f}")
    top = " L".join(pts)
    drips = ""
    for x in (300, 820, 1420, 1900, 2520, 3000):
        y = WAVE_Y + 22 * math.sin(x / 190) + 10 * math.sin(x / 67 + 1.3)
        drips += (f'<path d="M{x - 16},{y:.0f} C{x - 16},{y + 40:.0f} {x - 14},{y + 62:.0f} {x},{y + 62:.0f} '
                  f'C{x + 14},{y + 62:.0f} {x + 16},{y + 40:.0f} {x + 16},{y:.0f}Z" fill="#fff"/>')
    return (f'<svg class="wave" viewBox="0 0 {W} {H}">'
            f'<path d="M0,{H} L{top} L{W},{H}Z" fill="#fff" stroke="{HITAM}" stroke-width="7"/>{drips}'
            # garis rute antar putus-putus mengikuti gelombang
            f'<path d="M80,{WAVE_Y + 58} ' + " ".join(
                f"L{x},{WAVE_Y + 58 + 22 * math.sin(x / 190) + 10 * math.sin(x / 67 + 1.3):.1f}"
                for x in range(100, W - 60, 40)) +
            f'" fill="none" stroke="{HITAM}" stroke-width="5" stroke-dasharray="18 16" stroke-linecap="round" opacity=".35"/>'
            "</svg>")


def mini_contact():
    return f"""
<div class="mini"><span class="ic">{ICON_WA}</span><b>{WA}</b><span class="sep"></span>
  <span class="ic">{ICON_IG}</span><span class="ic">{ICON_TT}</span><span class="ic">{ICON_TH}</span><b>{HANDLE}</b></div>"""


CSS = """
.canvas{background:linear-gradient(90deg,#FBF6EC 0,var(--cream) 30%,#F9E4DF 70%,#F7D3D4 100%)}
.content{display:block}
.wave{position:absolute;inset:0;width:100%;height:100%;z-index:1;pointer-events:none}
.panel{position:absolute;top:0;width:1080px;height:1440px;padding:70px 76px 0;z-index:2;display:flex;flex-direction:column;
  align-items:center}
.p1{left:0}.p2{left:1080px}.p3{left:2160px}

.mini{display:flex;align-items:center;gap:10px;background:var(--ink);color:#fff;border-radius:999px;padding:10px 26px 10px 12px;
  box-shadow:0 0 0 5px #fff,8px 8px 0 5px var(--pink)}
.mini .ic{display:grid;place-items:center;width:48px;height:48px;border-radius:50%;background:var(--pink);color:var(--ink)}
.mini .ic svg{width:32px;height:32px}
.mini b{font-family:'Lilita';font-weight:400;font-size:32px;margin-left:4px;white-space:nowrap}
.mini .sep{width:3px;height:40px;background:rgba(255,255,255,.3);margin:0 10px}

/* foto 1: pengumuman */
.p1{justify-content:flex-start}
.p1 .logo{width:400px;height:400px;margin-top:10px;filter:drop-shadow(10px 10px 0 rgba(26,26,26,.2))}
.p1 .script{font-size:76px;line-height:1.2;margin-top:6px}
.p1 h1{font-size:182px;text-align:center;line-height:.9}
.p1 h1 .l2{display:block;font-size:150px;margin-top:10px}
.p1 .sub{margin-top:56px;font-size:40px;font-weight:800;text-align:center;line-height:1.2}
.p1 .sub b{display:inline-block;background:var(--pink);border:5px solid var(--ink);border-radius:16px;padding:2px 18px;
  box-shadow:6px 6px 0 var(--ink);margin-top:10px}
.p1 .mini{margin-top:auto;margin-bottom:178px}

/* foto 2: produk & harga */
.p2 .script{font-size:54px;line-height:1.25}
.p2 h1{font-size:104px}
.collage{position:relative;width:100%;height:330px;margin-top:22px}
.collage .sticker{position:absolute}
.collage .a{left:0;top:30px;width:330px;height:270px;transform:rotate(-5deg)}
.collage .b{left:290px;top:0;width:350px;height:310px;transform:rotate(2deg);z-index:2}
.collage .c{right:0;top:28px;width:330px;height:275px;transform:rotate(4deg)}
.prices{display:flex;gap:36px;width:100%;margin-top:56px}
.prices .pcard{flex:1;padding:44px 20px 22px}
.prices .price{font-size:84px}
.chips{display:flex;gap:14px;margin-top:30px}
.chip{background:#fff;border:5px solid var(--ink);border-radius:999px;padding:6px 22px;font-weight:800;font-size:26px;
  box-shadow:6px 6px 0 var(--ink);white-space:nowrap}
.chip i{font-style:normal;color:var(--pink);margin-right:6px}
.p2 .note{margin-top:22px}
.p2 .mini{margin-top:auto;margin-bottom:178px}

/* foto 3: ayo order */
.p3 .script{font-size:80px;line-height:1.15;margin-top:30px}
.p3 h1{font-size:150px;text-align:center;line-height:.92}
.wa{width:100%;margin-top:64px;background:var(--ink);color:#fff;border:6px solid var(--ink);border-radius:34px;
  padding:26px 30px 28px;text-align:center;box-shadow:14px 14px 0 var(--pink)}
.wa .lbl{font-size:28px;font-weight:700;opacity:.8}
.wa .row{display:flex;align-items:center;justify-content:center;gap:16px;margin-top:6px}
.wa .ic{display:grid;place-items:center;border-radius:50%;background:var(--pink);color:var(--ink)}
.wa .row .ic{width:90px;height:90px}
.wa .row .ic svg{width:60px;height:60px}
.wa .num{font-family:'Lilita';font-size:86px;line-height:1;color:var(--pink);white-space:nowrap}
.wa .soc{display:flex;align-items:center;justify-content:center;gap:10px;margin-top:18px;padding-top:18px;
  border-top:3px dashed rgba(255,255,255,.3)}
.wa .soc .ic{width:58px;height:58px;background:#fff}
.wa .soc .ic svg{width:38px;height:38px}
.wa .soc b{font-family:'Lilita';font-weight:400;font-size:46px;margin-left:8px}
.p3 .ongkir{margin:56px 0 0;font-size:25px}
.p3 .chips{margin-top:36px}
.bubble{position:absolute;z-index:3;left:2330px;top:1120px;background:#fff;border:5px solid var(--ink);border-radius:26px;
  padding:12px 26px;font-family:'Lilita';font-size:40px;box-shadow:6px 6px 0 var(--ink);transform:rotate(-3deg)}
.bubble::after{content:"";position:absolute;right:-26px;top:34px;border:14px solid transparent;border-left:22px solid var(--ink)}
.bubble span{color:var(--pink);-webkit-text-stroke:2px var(--ink);paint-order:stroke fill}
.scooter{position:absolute;z-index:3;left:2840px;top:1182px;font-size:120px;transform:scaleX(-1) rotate(-4deg);
  filter:drop-shadow(6px 6px 0 rgba(26,26,26,.25))}
"""


def body():
    return f"""
{milk_wave()}
<div class="panel p1">
  <img class="logo" src="{LOGO}">
  <div class="script">Kabar gembira!</div>
  <h1 class="outline">KAMI<span class="l2">BUKA LAGI!</span></h1>
  <div class="sub">It's Nyusu Time siap melayani<br><b>pesananmu mulai hari ini 🥛</b></div>
  {mini_contact()}
</div>
<div class="panel p2">
  <div class="script">Susu segar literan</div>
  <h1 class="outline">MENU KAMI</h1>
  <div class="collage">{sticker('7.jpeg', 'a')}{sticker('13.jpeg', 'b')}{sticker('9.jpeg', 'c')}</div>
  <div class="prices">{price_card('pasteur')}{price_card('raw')}</div>
  <div class="chips"><div class="chip"><i>✔</i>Fresh setiap hari</div><div class="chip"><i>✔</i>Kemasan 1 liter</div></div>
  {NOTE}
  {mini_contact()}
</div>
<div class="panel p3">
  <div class="script">Yuk,</div>
  <h1 class="outline">ORDER<br>SEKARANG!</h1>
  <div class="wa">
    <div class="lbl">Chat WhatsApp untuk pesan</div>
    <div class="row"><span class="ic">{ICON_WA}</span><span class="num">{WA}</span></div>
    <div class="soc"><span class="ic">{ICON_IG}</span><span class="ic">{ICON_TT}</span><span class="ic">{ICON_TH}</span><b>{HANDLE}</b></div>
  </div>
  {ongkir()}
  <div class="chips"><div class="chip"><i>✔</i>Bisa antar / COD</div><div class="chip"><i>✔</i>Fresh setiap hari</div></div>
</div>
<div class="bubble">Diantar <span>sampai rumahmu!</span></div>
<div class="scooter">🛵</div>"""


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    SRC.mkdir(parents=True, exist_ok=True)
    # bercak: sebagian sengaja tepat di garis potong supaya nyambung antar foto
    sp = [
        (1080 / W, 0.035, 120), (2160 / W, 0.0, 110), (1080 / W, 0.55, 58), (2160 / W, 0.48, 58),
        (0.0, 0.08, 120), (1.0, 0.1, 130), (0.0, 0.62, 80), (1.0, 0.66, 80),
        (1080 / W, 0.95, 120), (2160 / W, 0.97, 110), (0.0, 1.0, 120), (1.0, 1.0, 120),
    ]
    html = SRC / "grid-buka-lagi.html"
    html.write_text(page(W, H, CSS, body(), spots(W, H, 123, sp)), encoding="utf-8")
    pano = DEST / "panorama.png"
    render(html, pano, W, H)

    im = Image.open(pano).convert("RGB")
    assert im.size == (W, H), im.size
    names = ["upload-3-kiri.png", "upload-2-tengah.png", "upload-1-kanan.png"]
    tiles = []
    for i, n in enumerate(names):
        t = im.crop((i * TILE, 0, (i + 1) * TILE, H))
        t.save(DEST / n)
        tiles.append(t)
        print((DEST / n).relative_to(OUT.parent))

    # simulasi profil IG: 3 kolom, celah 3px
    g = 3
    prev = Image.new("RGB", (3 * TILE + 2 * g, H), "white")
    for i, t in enumerate(tiles):
        prev.paste(t, (i * (TILE + g), 0))
    prev.thumbnail((1800, 1800))
    prev.save(DEST / "preview-grid.jpg", quality=90)


if __name__ == "__main__":
    main()
