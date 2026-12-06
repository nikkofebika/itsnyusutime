#!/usr/bin/env python3
"""Carousel FAQ "Tanya Jawab Nyusu Time" (gaya infografis, satu keluarga dengan build_edukasi.py).

Pakai:  python3 scripts/build_faq.py              (semua, render PNG + preview)
        python3 scripts/build_faq.py bayar        (hanya yang namanya mengandung "bayar")
        python3 scripts/build_faq.py --no-render  (HTML saja)

Hasil:  posts/faq-4x5/faq-*.png   1080x1350  carousel feed IG & Threads
        posts/faq-9x16/faq-*.png  1080x1920  carousel TikTok (mode foto) & Story
        posts/preview-faq.jpg

Satu pertanyaan per slide, tanpa nomor urut, supaya urutan bebas diatur saat posting.
Isi FAQ ada di daftar FAQ di bawah: ubah teksnya di sana lalu jalankan ulang.
Jawaban sengaja tidak memuat klaim yang belum dikonfirmasi pemilik (minimal order, izin/sertifikat).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_posts import HANDLE, HARGA_PASTEUR, HARGA_RAW, ICON_IG, ICON_WA, LOGO, ONGKIR_GRATIS, OUT, ROOT, SRC, WA, render  # noqa: E402
from build_po2 import ATAS_NAMA, REKENING, sheet  # noqa: E402
from build_edukasi import BAG, I_CHECK, SIMPAN, page, pick, socials  # noqa: E402

FORMATS = {"faq-4x5": (1080, 1350), "faq-9x16": (1080, 1920)}


# ---- isi FAQ: (topik slide, [(pertanyaan, jawaban-html), (pertanyaan, jawaban-html)]) ------------------
def chips(items, cls=""):
    return f'<div class="chips {cls}">' + "".join(f"<span>{t}</span>" for t in items) + "</div>"


def simpan_table():
    return '<div class="mini">' + "".join(
        f'<div><b>{t}</b><small>{d}</small><em>{lama}</em></div>' for t, d, lama, _ in SIMPAN) + "</div>"


def pilih_susu():
    return f"""<div class="two">
  <div class="opt dark"><span class="tg">MATANG</span><b>Pasteurisasi</b><p>Siap diminum langsung, paling praktis.</p>
    <em>Rp{HARGA_PASTEUR}<small>/liter</small></em></div>
  <div class="opt"><span class="tg">MENTAH</span><b>Raw Milk</b><p>Buat yang biasa merebus atau mengolah sendiri.</p>
    <em>Rp{HARGA_RAW}<small>/liter</small></em></div></div>"""


def langkah_order():
    steps = ["Chat WhatsApp atau DM Instagram kami", "Sebut jenis susu &amp; jumlah liter",
             "Susu diperah &amp; diantar sesuai jadwal PO"]
    return ('<ol class="steps">' + "".join(f"<li><i>{n}</i>{t}</li>" for n, t in enumerate(steps, 1)) + "</ol>"
            '<p class="sm">Jadwal PO selalu kami umumkan di feed &amp; Story Instagram.</p>')


def rekening():
    rows = "".join(f'<div><span>{b}</span><b>{no}</b></div>' for b, no in REKENING)
    return (f'<div class="rek">{rows}</div><p class="sm">Semua rekening a.n. <b>{ATAS_NAMA}</b>. '
            f'Mau bayar di tempat? Bisa <b>COD</b> saat susu diantar.</p>')


FAQ = [  # (nama file, topik, pertanyaan, jawaban-html), disusun sesuai urutan rekomendasi
    ("pilihan-susu", "Pilihan susu", "Pasteurisasi atau raw milk, pilih yang mana?", pilih_susu()),
    ("cara-rebus-raw-milk", "Pilihan susu", "Raw milk harus direbus? Caranya gimana?",
     "<b>Wajib direbus!</b> Tuang ke panci bersih, panaskan dengan api sedang sambil diaduk sampai mendidih. "
     "Dinginkan, lalu simpan di kulkas."),
    ("beda-susu-kemasan", "Perbandingan", "Apa bedanya susu murni sama susu kemasan?",
     "Susu murni kami <b>100% susu sapi</b>, diperah di hari pengiriman, tanpa tambahan apa pun. Susu kemasan "
     "pabrik umumnya lewat proses UHT supaya awet berbulan-bulan, dan sebagian varian ditambah gula, perisa, atau "
     "penstabil."),
    ("pengawet", "Perbandingan", "Susu kemasan pakai pengawet, ya?",
     "Umumnya <b>nggak</b>. Awetnya karena dipanaskan suhu sangat tinggi (±140°C) lalu dikemas steril. Bedanya "
     "dengan susu murni ada di proses &amp; kesegaran, bukan pengawet."),
    ("tanpa-tambahan", "Isi &amp; kesegaran", "Ada tambahan gula, perisa, atau pengawet?",
     "<b>Nggak ada sama sekali.</b> Isinya 100% susu sapi. Yang matang cuma dipasteurisasi, tanpa bahan tambahan "
     "apa pun."),
    ("cepat-basi", "Isi &amp; kesegaran", "Kok lebih cepat basi dibanding susu kotak?",
     "Justru itu <b>tanda segar!</b> Tanpa proses UHT dan tanpa tambahan apa pun, umurnya memang pendek. Simpan "
     "dingin biar tetap awet."),
    ("tahan-berapa-lama", "Penyimpanan", "Susunya tahan berapa lama?", simpan_table()),
    ("cara-mencairkan", "Penyimpanan", "Susu beku cara mencairkannya gimana?",
     "Pindahkan ke kulkas semalaman sampai cair, <b>kocok dulu</b>, lalu segera habiskan. Jangan dibekukan ulang "
     "ya."),
    ("lapisan-krim", "Rasa", "Kenapa ada lapisan krim di atas susu?",
     "Kalau ada lapisan krim, itu <b>lemak susu alami</b> yang naik ke permukaan. Kocok sebelum diminum biar rata "
     "&amp; makin creamy."),
    ("rasa-beda", "Rasa", "Rasanya kok beda dari susu kotak?",
     "Susu segar rasanya <b>lebih creamy &amp; gurih alami</b>, tanpa aroma “matang” khas UHT. Rasanya juga bisa "
     "sedikit beda tergantung pakan &amp; musim, namanya juga alami."),
    ("anak-ibu-hamil", "Keamanan", "Aman buat anak &amp; ibu hamil?",
     "Aman, asal pilih <b>pasteurisasi</b> atau <b>raw milk yang sudah direbus</b>. Bayi di bawah 1 tahun belum "
     "disarankan minum susu sapi sebagai minuman utama, konsultasikan dengan dokter ya."),
    ("diolah-jadi-apa", "Olahan", "Bisa diolah jadi apa aja?",
     chips(["Kopi susu", "Teh susu", "Smoothie", "Puding", "Yogurt", "Kue &amp; roti", "Es krim", "Susu jahe"])),
    ("sistem-po", "Order", "Apakah It's Nyusu Time pakai sistem PO?",
     "<b>Iya, kami pakai sistem PO (pre-order).</b> Susu diperah di hari pengiriman sesuai jumlah pesanan, jadi "
     "belum bisa beli langsung tanpa PO. Jadwal PO selalu kami umumkan di feed &amp; Story Instagram."),
    ("setelah-po-tutup", "Order", "Bisa pesan setelah PO ditutup?",
     "<b>Pada dasarnya nggak bisa</b>, tapi coba chat kami dulu aja! Masih bisa atau nggak tergantung total PO yang "
     "masuk hari itu dan jumlah susu yang bisa diperah di peternakan."),
    ("cara-pesan", "Order", "Cara pesannya gimana?", langkah_order()),
    ("pembayaran", "Pembayaran", "Bayarnya pakai apa?", rekening()),
    ("ongkir", "Pengiriman", "Ongkirnya berapa?",
     f"<b>Gratis ongkir area {ONGKIR_GRATIS}.</b> Di luar area, ongkir menyesuaikan lokasi, langsung tanya via "
     "DM atau WhatsApp ya."),
    ("antar-cod", "Pengiriman", "Bisa diantar &amp; COD?",
     "<b>Bisa!</b> Susu diantar ke rumahmu. Bayarnya boleh transfer atau COD saat susu sampai."),
]


# ---- komponen ---------------------------------------------------------------------------
def header():
    return f'<header class="hd"><img class="lg" src="{LOGO}"><div class="tag">FAQ</div></header>'


def footer(cta="Geser"):
    sw = f'<div class="sw">{cta} <span>&rarr;</span></div>' if cta else ""
    return f'<footer class="ft"><div class="fsoc">{socials()}</div>{sw}</footer>'


def faq_css(v):
    return f"""
.topic .kick{{font-family:'Pacifico';color:var(--pink);font-size:{pick(v, '44px', '50px')};line-height:1.3}}
.topic h1{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '84px', '92px')};line-height:1}}
.qa{{display:flex;flex-direction:column;gap:{pick(v, '26px', '34px')}}}
.q{{position:relative;display:flex;align-items:center;gap:22px;background:var(--pink);border:4px solid var(--ink);
  border-radius:40px 40px 40px 10px;padding:{pick(v, '26px 34px 26px 24px', '32px 38px 32px 28px')};box-shadow:8px 8px 0 var(--ink)}}
.q .no{{flex:none;display:grid;place-items:center;width:{pick(v, '96px', '108px')};height:{pick(v, '96px', '108px')};border-radius:50%;
  background:var(--ink);color:#fff;font-family:'Lilita';font-size:{pick(v, '62px', '70px')};line-height:1}}
.q h3{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '58px', '64px')};line-height:1.05}}
.a{{position:relative;align-self:flex-end;width:96%;display:flex;gap:20px;background:#fff;border:4px solid var(--ink);
  border-radius:40px 40px 10px 40px;padding:{pick(v, '30px 34px 32px 26px', '36px 38px 38px 30px')};box-shadow:8px 8px 0 var(--ink)}}
.a .av{{flex:none;width:{pick(v, '84px', '92px')};height:{pick(v, '84px', '92px')};border-radius:50%;border:3px solid var(--ink);
  background:#fff;overflow:hidden}}
.a .av img{{width:100%;height:100%;object-fit:cover}}
.a .body{{flex:1;min-width:0;font-size:{pick(v, '38px', '43px')};font-weight:600;line-height:1.3}}
.a .body b{{font-weight:800;background:var(--pinkl);padding:0 6px;border-radius:8px}}
.a .sm{{font-size:{pick(v, '28px', '32px')};margin-top:16px;color:#4a453e}}

.two{{display:flex;flex-direction:column;gap:16px}}
.opt{{border:3px solid var(--ink);border-radius:24px;padding:{pick(v, '16px 22px', '22px 26px')};background:#FBF7EF}}
.opt.dark{{background:var(--ink);color:#fff}}
.opt .tg{{display:inline-block;font-family:'Lilita';font-size:{pick(v, '24px', '27px')};letter-spacing:1px;padding:2px 14px;border-radius:999px;
  border:3px solid var(--ink);background:var(--pinkl);color:var(--ink)}}
.opt.dark .tg{{background:var(--pink)}}
.a .body .opt>b{{display:block;font-family:'Lilita';font-weight:400;font-size:{pick(v, '44px', '50px')};margin-top:8px;background:none;padding:0}}
.opt p{{font-size:{pick(v, '30px', '33px')};line-height:1.2;margin-top:2px}}
.opt em{{display:block;font-style:normal;font-family:'Lilita';font-size:{pick(v, '50px', '56px')};margin-top:8px}}
.opt em small{{font-size:.5em}}

.mini{{display:flex;flex-direction:column;gap:14px}}
.mini div{{display:grid;grid-template-columns:1fr auto;align-items:center;border:3px solid var(--ink);border-radius:22px;
  padding:{pick(v, '12px 22px', '18px 24px')};background:#FBF7EF}}
.a .body .mini b{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '40px', '46px')};background:none;padding:0;line-height:1}}
.mini small{{grid-row:2;font-size:{pick(v, '24px', '27px')};color:#6f685d;line-height:1.1}}
.mini em{{grid-row:1/3;grid-column:2;font-style:normal;font-family:'Lilita';font-size:{pick(v, '46px', '52px')};color:#D9586A}}

.chips{{display:flex;flex-wrap:wrap;gap:14px}}
.chips span{{border:3px solid var(--ink);border-radius:999px;padding:6px 22px;background:var(--pinkl);font-weight:700;
  font-size:{pick(v, '34px', '38px')}}}

.steps{{list-style:none;display:flex;flex-direction:column;gap:{pick(v, '12px', '18px')}}}
.steps li{{display:flex;align-items:center;gap:16px}}
.steps i{{flex:none;display:grid;place-items:center;width:58px;height:58px;border-radius:50%;background:var(--ink);color:#fff;
  font-style:normal;font-family:'Lilita';font-size:30px}}

.ft .sw{{margin-left:auto}}
.more{{display:flex;align-items:center;justify-content:center;gap:14px;align-self:center;border:3px dashed var(--ink);
  border-radius:999px;padding:8px 26px 8px 10px;font-weight:700;font-size:{pick(v, '26px', '30px')}}}
.more b{{font-family:'Lilita';font-weight:400;font-size:1.2em}}
.rek{{display:flex;flex-direction:column;gap:{pick(v, '12px', '16px')}}}
.rek div{{display:flex;align-items:center;justify-content:space-between;border:3px solid var(--ink);border-radius:20px;
  padding:{pick(v, '8px 14px 8px 10px', '12px 16px 12px 12px')};background:#FBF7EF}}
.rek span{{font-weight:800;font-size:{pick(v, '26px', '29px')};background:var(--ink);color:#fff;border-radius:12px;padding:4px 16px;
  min-width:170px;text-align:center}}
.a .body .rek div b{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '44px', '50px')};letter-spacing:1px;background:none;
  padding:0}}
"""


# ---- opening --------------------------------------------------------------------
def s_open(w, h, v):
    qs = ["Raw milk harus direbus?", "Tahan berapa hari?", "Pakai pengawet nggak?", "Bayarnya gimana?"]
    css = f"""
.hero{{position:relative}}
.hero .kick{{font-family:'Pacifico';color:var(--pink);font-size:{pick(v, '48px', '54px')};line-height:1.3}}
.hero h1{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '250px', '290px')};line-height:.85;letter-spacing:4px}}
.hero h1 span{{color:var(--pink);-webkit-text-stroke:5px var(--ink);paint-order:stroke fill}}
.hero .sub{{font-family:'Lilita';font-size:{pick(v, '50px', '56px')};line-height:1.05;margin-top:12px}}
.hero .sub small{{display:block;font-family:'Baloo';font-weight:600;font-size:{pick(v, '28px', '31px')};margin-top:10px;color:#4a453e}}
.stage{{position:relative;height:{pick(v, '470px', '640px')}}}
.stage .disc{{position:absolute;right:20px;bottom:0;width:{pick(v, '400px', '460px')};height:{pick(v, '400px', '460px')};
  border-radius:50%;background:var(--pink);border:4px solid var(--ink)}}
.stage .bag{{position:absolute;right:{pick(v, '70px', '80px')};bottom:20px;height:{pick(v, '440px', '520px')};
  filter:drop-shadow(8px 10px 0 rgba(26,26,26,.25))}}
.stage .bub{{position:absolute;left:0;display:flex;align-items:center;gap:12px;background:#fff;border:3px solid var(--ink);
  border-radius:26px 26px 26px 6px;padding:{pick(v, '12px 22px 12px 12px', '14px 24px 14px 14px')};box-shadow:5px 5px 0 var(--ink);
  font-family:'Lilita';font-size:{pick(v, '36px', '44px')};white-space:nowrap;z-index:2}}
.stage .bub i{{display:grid;place-items:center;width:46px;height:46px;border-radius:50%;background:var(--pink);
  border:3px solid var(--ink);font-style:normal;font-size:28px}}
.stage .bub:nth-child(odd){{transform:rotate(-2deg)}}
.stage .bub:nth-child(even){{transform:rotate(1.5deg)}}
"""
    tops = [0, 1, 2, 3]
    gap = 116 if not v else 156
    bubs = "".join(f'<div class="bub" style="top:{20 + n * gap}px;left:{[0, 40, 10, 60][n]}px"><i>?</i>{q}</div>'
                   for n, q in zip(tops, qs))
    body = f"""{header()}
<div class="grow">
<div class="hero"><div class="kick">Yang sering ditanya</div><h1>FAQ<span>.</span></h1>
  <div class="sub">Tanya Jawab Susu Murni<small>Semua yang kamu perlu tahu soal susu It's Nyusu Time, dari pilihan susu
  sampai cara order.</small></div></div>
<div class="stage">{bubs}<div class="disc"></div><img class="bag" src="{BAG}"></div>
</div>
{footer()}"""
    return page(w, h, v, faq_css(v) + css, body)


# Isi tanya jawab diperbesar otomatis (maks 1,3x) sampai slide terisi; baris "Masih ada pertanyaan?"
# dibuang kalau tidak muat.
FIT = """<script>document.fonts.ready.then(() => {
  const g = document.querySelector('.grow'), q = document.querySelector('.qa'), m = document.querySelector('.more');
  const over = () => {
    const kids = [...g.children], gap = parseFloat(getComputedStyle(g).rowGap) || 0;
    const used = kids.reduce((t, k) => t + k.getBoundingClientRect().height, 0) + gap * (kids.length - 1);
    return used > g.clientHeight - 30;
  };
  if (over()) m.remove();
  for (let z = 1.02; z <= 1.3 && !over(); z += 0.02) q.style.zoom = z;
  if (over()) q.style.zoom = Math.max(1, parseFloat(q.style.zoom || 1) - 0.02);
});</script>"""


# ---- slide tanya jawab (1 pertanyaan per slide) ------------------------------------------
def s_faq(topic, q, a):
    def make(w, h, v):
        body = f"""{header()}
<div class="topic"><div class="kick">Tanya jawab</div><h1>{topic}</h1></div>
<div class="grow"><div class="qa"><div class="q"><span class="no">?</span><h3>{q}</h3></div>
  <div class="a"><span class="av"><img src="{LOGO}"></span><div class="body">{a}</div></div></div>
  <div class="more"><span class="si wa">{ICON_WA}</span>Masih ada pertanyaan? Chat <b>{WA}</b></div></div>
{footer()}"""
        return page(w, h, v, faq_css(v), body).replace("</body>", FIT + "</body>")

    return make


# ---- penutup --------------------------------------------------------------------
def s_close(w, h, v):
    css = f"""
.end .kick{{font-family:'Pacifico';color:var(--pink);font-size:{pick(v, '46px', '52px')};line-height:1.3}}
.end h1{{font-family:'Lilita';font-weight:400;font-size:{pick(v, '104px', '112px')};line-height:.95}}
.end p{{font-size:{pick(v, '30px', '34px')};font-weight:600;line-height:1.25;margin-top:16px;max-width:880px}}
.ways{{display:flex;flex-direction:column;gap:{pick(v, '20px', '26px')}}}
.way{{display:flex;align-items:center;gap:24px;border:3px solid var(--ink);border-radius:30px;padding:{pick(v, '22px 28px', '28px 32px')};
  box-shadow:8px 8px 0 var(--ink)}}
.way.wa{{background:var(--pink)}}
.way.ig{{background:#fff}}
.way .ic{{flex:none;display:grid;place-items:center;width:{pick(v, '92px', '104px')};height:{pick(v, '92px', '104px')};border-radius:50%;
  background:var(--ink);color:#fff}}
.way .ic svg{{width:62%;height:62%}}
.way small{{font-size:{pick(v, '25px', '28px')};font-weight:700}}
.way b{{display:block;font-family:'Lilita';font-weight:400;font-size:{pick(v, '60px', '66px')};line-height:1}}
.or{{align-self:center;font-family:'Pacifico';color:var(--pink);font-size:40px;line-height:1;margin:-6px 0}}
.thanks{{display:flex;align-items:center;gap:22px}}
.thanks .disc{{flex:none;position:relative;width:{pick(v, '170px', '200px')};height:{pick(v, '170px', '200px')};border-radius:50%;
  background:var(--pink);border:3px solid var(--ink)}}
.thanks .disc img{{position:absolute;left:50%;bottom:6px;transform:translateX(-50%);height:{pick(v, '200px', '236px')};
  filter:drop-shadow(5px 6px 0 rgba(26,26,26,.25))}}
.thanks p{{font-size:{pick(v, '27px', '30px')};font-weight:600;line-height:1.25}}
.thanks p b{{font-family:'Lilita';font-weight:400;font-size:1.3em;display:block}}
"""
    body = f"""{header()}
<div class="grow">
<div class="end"><div class="kick">Belum ketemu jawabannya?</div><h1>MASIH ADA YANG MAU <span class="mk">DITANYAIN?</span></h1>
  <p>Jangan ragu, langsung tanya aja! Kami siap bantu pilih susu yang pas buat kamu &amp; keluarga.</p></div>
<div class="ways">
  <div class="way wa"><span class="ic">{ICON_WA}</span><div><small>Chat WhatsApp</small><b>{WA}</b></div></div>
  <div class="or">atau</div>
  <div class="way ig"><span class="ic">{ICON_IG}</span><div><small>DM Instagram</small><b>{HANDLE}</b></div></div>
</div>
<div class="thanks"><div class="disc"><img src="{BAG}"></div>
  <p><b>Makasih udah mampir!</b>Simpan post ini biar gampang dicari lagi, dan share ke teman yang suka nyusu 🤍</p></div>
</div>
{footer(None)}"""
    return page(w, h, v, faq_css(v) + css, body)


SLIDES = [("faq-opening", s_open)] + [(f"faq-{slug}", s_faq(t, q, a)) for slug, t, q, a in FAQ] + [("faq-penutup", s_close)]


def main():
    do_render = "--no-render" not in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    SRC.mkdir(parents=True, exist_ok=True)
    for fmt, (w, h) in FORMATS.items():
        (OUT / fmt).mkdir(parents=True, exist_ok=True)
        for name, fn in SLIDES:
            if only and not any(o in f"{fmt}-{name}" for o in only):
                continue
            html = SRC / f"{fmt}-{name}.html"
            html.write_text(fn(w, h, fmt.endswith("9x16")), encoding="utf-8")
            if do_render:
                png = OUT / fmt / f"{name}.png"
                render(html, png, w, h)
                print(png.relative_to(ROOT))
    if do_render:
        names = [n for n, _ in SLIDES]
        rows = [names[k:k + 6] for k in range(0, len(names), 6)]
        sheet([[OUT / fmt / f"{n}.png" for n in r] for fmt in FORMATS for r in rows], OUT / "preview-faq.jpg", th=640)


if __name__ == "__main__":
    main()
