#!/usr/bin/env python3
"""Poster Open PO (Pre-Order) "It's Nyusu Time" untuk blast grup WhatsApp.

Pakai:  python3 scripts/build_po.py              (semua, render PNG + preview)
        python3 scripts/build_po.py terakhir     (hanya yang namanya mengandung "terakhir")
        python3 scripts/build_po.py --no-render  (HTML saja)

Hasil:  posts/po-4x5/*.png    1080x1350  (kirim di grup WhatsApp)
        posts/po-9x16/*.png   1080x1920  (Status WhatsApp)
        posts/src/po-*.html
        posts/preview-po.jpg

Untuk PO berikutnya: ganti PO_TUTUP dan PO_KIRIM di bawah, lalu jalankan ulang.
Harga, kontak, dan komponen diambil dari build_posts.py / build_singles.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_posts import (  # noqa: E402
    HANDLE, ICON_IG, ICON_TH, ICON_TT, ICON_WA, LOGO, NOTE, OUT, ROOT, SRC, WA,
    footer, ongkir, page, price_card, render, spots, sticker,
)
from build_singles import EXTRA_CSS, head, strip  # noqa: E402

# ---- jadwal PO: ubah di sini ---------------------------------------------------
PO_TUTUP = {"hari": "Selasa", "tgl": "1", "bulan": "Desember 2026", "singkat": "Selasa, 1 Des 2026"}
PO_KIRIM = {"hari": "Kamis", "tgl": "3", "bulan": "Desember 2026", "singkat": "Kamis, 3 Des 2026"}

FORMATS = {"po-4x5": (1080, 1350), "po-9x16": (1080, 1920)}

ARROW = ('<svg class="arr" viewBox="0 0 64 48" fill="none" stroke="#1A1A1A" stroke-width="10" stroke-linecap="round"'
         ' stroke-linejoin="round"><path d="M6 24h50M36 6l20 18-20 18"/></svg>')


def cal(cls, label, d):
    """kartu kalender sobek"""
    return f"""
<div class="cal {cls}">
  <div class="top">{label}</div>
  <div class="day">{d['hari'].upper()}</div>
  <div class="num">{d['tgl']}</div>
  <div class="mon">{d['bulan'].upper()}</div>
</div>"""


# ---- 11: open PO ------------------------------------------------------------------
def open_po(w, h, v):
    css = """
.content{padding:50px 70px 60px;justify-content:space-between}
h1{font-size:150px;white-space:nowrap}
.head-row .script{font-size:48px}
.sub{font-size:30px}
.when{display:flex;align-items:center;justify-content:space-between;width:100%}
.pics{position:relative;flex:none;width:300px;height:306px}
.pics .sticker{position:absolute}
.pics .a{left:0;top:0;width:230px;height:220px;transform:rotate(-5deg)}
.pics .b{right:0;bottom:0;width:200px;height:190px;transform:rotate(5deg);z-index:2}
.cal{flex:none;width:262px;border:6px solid var(--ink);border-radius:28px;overflow:hidden;background:#fff;text-align:center;
  box-shadow:10px 10px 0 var(--ink)}
.cal .top{position:relative;font-family:'Lilita';font-size:30px;letter-spacing:1.5px;line-height:1;padding:16px 0 13px;
  border-bottom:6px solid var(--ink)}
.cal .top::before,.cal .top::after{content:"";position:absolute;top:50%;width:14px;height:14px;margin-top:-7px;border-radius:50%;
  background:#fff;border:3px solid var(--ink)}
.cal .top::before{left:14px}
.cal .top::after{right:14px}
.cal.tutup{transform:rotate(-3deg)}
.cal.tutup .top{background:var(--pink)}
.cal.kirim{transform:rotate(3deg);box-shadow:10px 10px 0 var(--pink)}
.cal.kirim .top{background:var(--ink);color:#fff}
.cal .day{font-family:'Lilita';font-size:42px;line-height:1;margin-top:12px}
.cal .num{font-family:'Lilita';font-size:148px;line-height:.92}
.cal .mon{font-weight:800;font-size:26px;line-height:1;letter-spacing:1px;padding:2px 0 14px}
.arr{flex:none;width:54px;height:40px}
.prices{display:flex;gap:40px;width:100%;margin-top:22px}
.prices .pcard{flex:1;padding:38px 24px 12px}
.prices .price{font-size:82px;margin-top:6px}
.cta{font-family:'Lilita';font-size:42px;line-height:1;background:var(--pink);border:6px solid var(--ink);border-radius:999px;
  padding:11px 40px 13px;box-shadow:8px 8px 0 var(--ink);transform:rotate(-2deg);white-space:nowrap}
""" + ("""
.content{padding:84px 80px 270px}
h1{font-size:162px}
.head-col .logo{width:180px;height:180px}
.head-col .script{font-size:52px}
.sub{font-size:33px;margin-top:14px}
.pics{width:290px;height:340px}
.pics .a{width:236px;height:240px}
.pics .b{width:206px;height:206px}
.cal{width:270px}
.cal .top{font-size:32px;padding:18px 0 15px}
.cal .day{font-size:44px;margin-top:16px}
.cal .num{font-size:160px}
.cal .mon{font-size:27px;padding:4px 0 18px}
.prices{margin-top:26px}
.prices .pcard{padding:44px 24px 18px}
.prices .price{font-size:90px;margin-top:8px}
.cta{font-size:44px}
""" if v else "")
    body = f"""
{head(v, 'Pre-Order dibuka!', 'OPEN PO', 'Susu sapi segar, asli dari peternakan')}
<div class="when">
  <div class="pics">{sticker('7.jpeg', 'a')}{sticker('9.jpeg', 'b')}</div>
  {cal('tutup', 'BATAS PO', PO_TUTUP)}
  {ARROW}
  {cal('kirim', 'DIKIRIM', PO_KIRIM)}
</div>
<div class="prices">{price_card('pasteur')}{price_card('raw')}</div>
<div class="cta">Pesan sekarang, susu datang {PO_KIRIM['hari']}!</div>
{NOTE}
{footer()}"""
    sp = [(0.0, 0.03, 100), (1.0, 0.02, 140), (1.0, 0.5, 80), (0.0, 0.6, 70), (0.05, 1.0, 130), (0.96, 1.0, 120)]
    if v:
        sp += [(0.5, 1.03, 120), (0.28, 0.98, 70), (0.74, 0.97, 60)]
    return page(w, h, EXTRA_CSS + css, body, spots(w, h, 123, sp))


# ---- 12: hari terakhir PO -----------------------------------------------------------
def terakhir(w, h, v):
    css = """
.canvas{background:radial-gradient(circle at 50% 30%,#F7A9B0 0,var(--pink) 70%)}
.content{padding:46px 70px 58px;justify-content:space-between}
.top{display:flex;align-items:center;justify-content:space-between;width:100%}
.top .logo{width:170px;height:170px}
.top .script{font-size:50px;text-align:right;line-height:1.25}
.stamp{position:relative;transform:rotate(-4deg);background:#fff;border:7px solid var(--ink);border-radius:26px;
  padding:14px 36px 18px;text-align:center;box-shadow:12px 12px 0 var(--ink)}
.stamp::before{content:"";position:absolute;inset:8px;border:4px dashed var(--ink);border-radius:18px;opacity:.5}
.stamp h1{font-family:'Lilita';font-weight:400;font-size:106px;line-height:.95;color:var(--ink);white-space:nowrap}
.stamp p{font-family:'Lilita';font-size:44px;color:#fff;background:var(--ink);display:inline-block;padding:2px 26px;
  border-radius:999px;margin-top:6px;transform:rotate(2deg);white-space:nowrap}
.dates{display:flex;width:100%;border:6px solid var(--ink);border-radius:28px;overflow:hidden;box-shadow:10px 10px 0 var(--ink)}
.dates .d{flex:1;padding:12px 16px 14px;text-align:center}
.dates small{display:block;font-family:'Lilita';font-size:26px;letter-spacing:2px;line-height:1.1}
.dates b{display:block;font-family:'Lilita';font-weight:400;font-size:42px;line-height:1.05;white-space:nowrap}
.dates .tutup{background:#fff}
.dates .kirim{background:var(--ink);color:#fff;border-left:6px solid var(--ink)}
.dates .kirim small{color:var(--pink)}
.photos{position:relative;width:100%;height:270px}
.photos .sticker{position:absolute;width:290px;height:250px;top:10px}
.photos .a{left:0;transform:rotate(-5deg)}
.photos .b{left:50%;margin-left:-145px;top:0;transform:rotate(2deg);z-index:2}
.photos .c{right:0;transform:rotate(5deg)}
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
.top .script{font-size:58px}
.stamp h1{font-size:112px}
.stamp p{font-size:48px}
.dates .d{padding:18px 16px 20px}
.dates b{font-size:44px}
.photos{height:430px}
.photos .sticker{width:320px;height:400px}
.photos .b{margin-left:-160px}
.wa .num{font-size:84px}
""" if v else "")
    body = f"""
<div class="top"><img class="logo" src="{LOGO}"><div class="script">Jangan sampai<br>kelewatan!</div></div>
<div class="stamp"><h1>HARI TERAKHIR</h1><p>PRE-ORDER SUSU SAPI</p></div>
<div class="dates">
  <div class="d tutup"><small>PO DITUTUP HARI INI</small><b>{PO_TUTUP['singkat']}</b></div>
  <div class="d kirim"><small>DIKIRIM</small><b>{PO_KIRIM['singkat']}</b></div>
</div>
<div class="photos">{sticker('3.jpeg', 'a')}{sticker('1.jpeg', 'b')}{sticker('4.jpeg', 'c')}</div>
{strip()}
<div class="wa">
  <div class="wa-ongkir">{ongkir()}</div>
  <div class="lbl">Chat sekarang sebelum PO ditutup!</div>
  <div class="row"><span class="ic">{ICON_WA}</span><span class="num">{WA}</span></div>
  <div class="soc"><span class="ic">{ICON_IG}</span><span class="ic">{ICON_TT}</span><span class="ic">{ICON_TH}</span>&nbsp;{HANDLE}</div>
</div>"""
    sp = [(1.0, 0.22, 90), (0.0, 0.42, 80), (1.0, 0.7, 70), (0.0, 1.0, 120), (1.0, 1.0, 120)]
    if v:
        sp += [(0.5, 1.03, 110), (0.0, 0.03, 90)]
    return page(w, h, EXTRA_CSS + css, body, spots(w, h, 131, sp))


POSTERS = [
    ("11-open-po", open_po),
    ("12-hari-terakhir-po", terakhir),
]


def preview():
    """contact sheet keempat gambar, buat dicek sekilas"""
    from PIL import Image

    th, gap, bg = 900, 30, (38, 38, 38)
    tiles = []
    for fmt in FORMATS:
        for name, _ in POSTERS:
            p = OUT / fmt / f"{name}.png"
            if p.exists():
                im = Image.open(p).convert("RGB")
                tiles.append(im.resize((round(im.width * th / im.height), th), Image.LANCZOS))
    if not tiles:
        return
    sheet = Image.new("RGB", (sum(t.width for t in tiles) + gap * (len(tiles) + 1), th + gap * 2), bg)
    x = gap
    for t in tiles:
        sheet.paste(t, (x, gap))
        x += t.width + gap
    out = OUT / "preview-po.jpg"
    sheet.save(out, quality=88)
    print(out.relative_to(ROOT))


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
    if do_render:
        preview()


if __name__ == "__main__":
    main()
