#!/usr/bin/env python3
"""Susun 3 opsi logo "It's Nyusu Time" sebagai SVG lalu render ke PNG/PDF.

Pakai:  python3 scripts/build_logos.py            (semua)
        python3 scripts/build_logos.py --no-render (SVG saja)

Butuh: logos/assets/cow.svg (hasil scripts/extract_cow.py + scripts/trace_cow.js),
       font di fonts/, dan google-chrome untuk render.
"""
import base64
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "logos"
FONT_DIR = ROOT / "fonts"

# ---- palet kulit sapi -------------------------------------------------------
HITAM = "#1A1A1A"
PUTIH = "#FFFFFF"
KREM = "#F6F0E4"
ABU = "#BDBDBD"
ABU_TUA = "#4A4A4C"
PINK = "#F08A93"

FONTS = {
    "Lilita One": ("LilitaOne-Regular.ttf", "400"),
    "Pacifico": ("Pacifico-Regular.ttf", "400"),
    "Bowlby One": ("BowlbyOne-Regular.ttf", "400"),
    "Yellowtail": ("Yellowtail-Regular.ttf", "400"),
    "Oswald": ("Oswald-wght.ttf", "200 700"),
    "Baloo 2": ("Baloo2-wght.ttf", "400 800"),
}


def font_css(*names):
    css = []
    for n in names:
        f, w = FONTS[n]
        b64 = base64.b64encode((FONT_DIR / f).read_bytes()).decode()
        css.append(
            f"@font-face{{font-family:'{n}';font-weight:{w};"
            f"src:url(data:font/ttf;base64,{b64}) format('truetype');}}"
        )
    return "<style>" + "".join(css) + "</style>"


def text_w(name, size, text, weight=None, spacing=0.0):
    """lebar teks (px) untuk menata posisi"""
    f = ImageFont.truetype(str(FONT_DIR / FONTS[name][0]), 1000)
    if weight:
        f.set_variation_by_axes([weight])
    return f.getlength(text) * size / 1000 + spacing * max(len(text) - 1, 0)


# ---- maskot sapi ------------------------------------------------------------
_cow_svg = (OUT / "assets" / "cow.svg").read_text()
COW_W, COW_H = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', _cow_svg).groups())
COW_PATHS = "".join(re.findall(r"<path[^>]*/>", _cow_svg))
COW_SYMBOL = f'<symbol id="cow" viewBox="0 0 {COW_W:g} {COW_H:g}">{COW_PATHS}</symbol>'


def outline_filter(fid, color, radius):
    return (
        f'<filter id="{fid}" x="-15%" y="-15%" width="130%" height="130%">'
        f'<feMorphology in="SourceAlpha" operator="dilate" radius="{radius}" result="d"/>'
        f'<feGaussianBlur in="d" stdDeviation="{radius * 0.35:.2f}" result="b"/>'
        '<feComponentTransfer in="b" result="s"><feFuncA type="discrete" tableValues="0 1"/></feComponentTransfer>'
        f'<feFlood flood-color="{color}"/><feComposite in2="s" operator="in" result="o"/>'
        '<feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )


def cow(x, y, w, flt=None, extra=""):
    h = w * COW_H / COW_W
    f = f' filter="url(#{flt})"' if flt else ""
    return f'<use href="#cow" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:.1f}"{f} {extra}/>'


# ---- bercak belang organik --------------------------------------------------
def blob(cx, cy, r, seed, n=7, jit=0.28, sx=1.0, sy=1.0, rot=0.0):
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.22, 0.22)
        rr = r * (1 + rnd.uniform(-jit, jit))
        px, py = rr * math.cos(a) * sx, rr * math.sin(a) * sy
        c, s = math.cos(rot), math.sin(rot)
        pts.append((cx + px * c - py * s, cy + px * s + py * c))
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + "Z"


def svg(w, h, body, defs="", bg=None):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
        f"<defs>{COW_SYMBOL}{defs}</defs>{rect}{body}</svg>"
    )


# =============================================================================
# OPSI 1 — MOO BADGE: emblem bulat, ring belang sapi, huruf gemuk + script
# =============================================================================
def ring_spots(C=540):
    """11 corak belang mengelilingi ring; indeks 0 = kanan, searah jarum jam"""
    spots = []
    rnd = random.Random(7)
    n = 11
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.12, 0.12)
        rr = 452 + rnd.uniform(-22, 22)
        spots.append(blob(C + rr * math.cos(a), C + rr * math.sin(a), rnd.uniform(52, 92), 100 + i,
                          sx=rnd.uniform(0.9, 1.5), sy=rnd.uniform(0.75, 1.0), rot=a + math.pi / 2))
    return spots


def opsi1(bg=None, inner=PUTIH):
    C = 540
    spots = ring_spots(C)
    defs = (
        font_css("Lilita One", "Pacifico")
        + f'<clipPath id="ring"><circle cx="{C}" cy="{C}" r="506"/></clipPath>'
        + outline_filter("cowline", HITAM, 5)
    )

    def word(txt, x, y, size, font, stroke, dx, dy, anchor="middle", ls=0):
        common = (f'x="{x}" y="{y}" font-family="{font}" font-size="{size}" text-anchor="{anchor}" '
                  f'letter-spacing="{ls}" stroke-linejoin="round"')
        return (
            f'<text {common} transform="translate({dx},{dy})" fill="{HITAM}" stroke="{HITAM}" stroke-width="{stroke}">{txt}</text>'
            f'<text {common} fill="{PUTIH}" stroke="{HITAM}" stroke-width="{stroke}" paint-order="stroke">{txt}</text>'
        )

    body = (
        f'<circle cx="{C}" cy="{C}" r="528" fill="{HITAM}"/>'
        f'<circle cx="{C}" cy="{C}" r="506" fill="{PUTIH}"/>'
        f'<g clip-path="url(#ring)" fill="{HITAM}">' + "".join(f'<path d="{d}"/>' for d in spots) + "</g>"
        f'<circle cx="{C}" cy="{C}" r="392" fill="{HITAM}"/>'
        f'<circle cx="{C}" cy="{C}" r="374" fill="{inner}"/>'
        + cow(152, 38, 760, "cowline")
        + '<g transform="rotate(-5 540 860)">'
        + word("It’s", 300, 724, 120, "Pacifico", 18, 6, 8)
        + word("NYUSU", 540, 936, 250, "Lilita One", 28, 8, 12, ls=6)
        + word("Time", 778, 1046, 124, "Pacifico", 18, 6, 8)
        + "</g>"
    )
    return svg(1080, 1080, body, defs, bg)


# =============================================================================
# LOGO FINAL — Moo Badge, tengah putih, latar transparan.
# Semua teks sudah jadi outline dan garis tepi sapi berupa stroke biasa, jadi
# SVG/PDF-nya terbuka sama di browser, Inkscape, Illustrator, Figma, Canva.
# =============================================================================
COW_OPAQUE = re.findall(r'<path[^>]*opacity="1"[^>]*/>', _cow_svg)
COW_SILHOUETTE = " ".join(re.search(r' d="([^"]+)"', p).group(1) for p in COW_OPAQUE)
TEXT_TO_PATH = Path(__file__).with_name("text_to_path.js")


def text_paths(specs):
    """[(font_name, text, size, x, y, anchor, ls)] -> [path d] lewat opentype.js"""
    payload = [{"font": str(FONT_DIR / FONTS[f][0]), "text": t, "size": sz, "x": x, "y": y, "anchor": an, "ls": ls}
               for f, t, sz, x, y, an, ls in specs]
    r = subprocess.run(["node", str(TEXT_TO_PATH)], input=json.dumps(payload), capture_output=True, text=True, check=True)
    return [close_subpaths(o["d"]) for o in json.loads(r.stdout)]


def close_subpaths(d):
    """opentype.js tidak menutup kontur (tanpa Z). Fill tetap penuh, tapi stroke outline jadi bolong
    di segmen penutup (mis. sisi atas huruf I di Pacifico), jadi setiap subpath ditutup di sini."""
    parts = [p.strip() for p in re.split(r"(?=M)", d) if p.strip()]
    return "".join(p if p.endswith(("Z", "z")) else p + "Z" for p in parts)


def logo_final():
    C = 540
    # corak ke-10 dibuang: posisinya persis di belakang telinga, sehingga telinga hitam
    # menyatu dengan corak hitam. Tanpa corak itu telinga berada di atas ring putih.
    spots = [d for i, d in enumerate(ring_spots(C)) if i != 10]
    cx, cy, cw = 152, 38, 760
    k = cw / COW_W
    words = [  # font, teks, ukuran, x, y, anchor, letter-spacing, tebal garis, geser bayangan
        ("Pacifico", "It’s", 120, 300, 724, "middle", 0, 18, (6, 8)),
        ("Lilita One", "NYUSU", 250, 540, 936, "middle", 6, 28, (8, 12)),
        ("Pacifico", "Time", 124, 778, 1046, "middle", 0, 18, (6, 8)),
    ]
    ds = text_paths([w[:7] for w in words])
    lettering = ""
    for (_, _, _, _, _, _, _, sw, (dx, dy)), d in zip(words, ds):
        edge = f'fill="{HITAM}" stroke="{HITAM}" stroke-width="{sw}" stroke-linejoin="round"'
        lettering += (
            f'<path d="{d}" transform="translate({dx},{dy})" {edge}/>'   # bayangan
            f'<path d="{d}" {edge}/>'                                     # garis tepi
            f'<path d="{d}" fill="{PUTIH}"/>'                             # isi putih
        )
    body = (
        f'<circle cx="{C}" cy="{C}" r="528" fill="{HITAM}"/>'
        f'<circle cx="{C}" cy="{C}" r="506" fill="{PUTIH}"/>'
        f'<g clip-path="url(#ring)" fill="{HITAM}">' + "".join(f'<path d="{d}"/>' for d in spots) + "</g>"
        f'<circle cx="{C}" cy="{C}" r="392" fill="{HITAM}"/>'
        f'<circle cx="{C}" cy="{C}" r="374" fill="{PUTIH}"/>'
        f'<g transform="translate({cx},{cy}) scale({k:.5f})">'
        f'<path d="{COW_SILHOUETTE}" fill="{HITAM}" stroke="{HITAM}" stroke-width="{2 * 5 / k:.1f}" stroke-linejoin="round"/>'
        + "".join(COW_OPAQUE) + "</g>"
        f'<g transform="rotate(-5 540 860)">{lettering}</g>'
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080">'
        '<title>It’s Nyusu Time</title>'
        f'<defs><clipPath id="ring"><circle cx="{C}" cy="{C}" r="506"/></clipPath></defs>{body}</svg>'
    )


# =============================================================================
# OPSI 2 — DAIRY VINTAGE: label susu klasik, pita hitam, krem + tinta hitam
# =============================================================================
def opsi2(bg=KREM):
    defs = (
        font_css("Bowlby One", "Yellowtail", "Oswald")
        + '<path id="arc2" d="M150,818 Q540,742 930,818"/>'
    )
    star = "M0,-13 L3.8,-4.2 13,-4.2 5.6,1.6 8.2,11 0,5.4 -8.2,11 -5.6,1.6 -13,-4.2 -3.8,-4.2Z"
    body = (
        f'<rect x="38" y="38" width="1004" height="1004" rx="96" fill="{KREM}" stroke="{HITAM}" stroke-width="14"/>'
        f'<rect x="66" y="66" width="948" height="948" rx="72" fill="none" stroke="{HITAM}" stroke-width="3.5"/>'
        + cow(252, 92, 590)
        # ekor pita (di belakang)
        + f'<path d="M58,716 L170,700 L170,884 L58,900 L96,808Z" fill="{ABU_TUA}"/>'
        + f'<path d="M1022,716 L910,700 L910,884 L1022,900 L984,808Z" fill="{ABU_TUA}"/>'
        + f'<path d="M112,856 L170,884 L170,846Z M968,856 L910,884 L910,846Z" fill="#000"/>'
        # pita utama
        + f'<path d="M112,672 Q540,598 968,672 L968,856 Q540,782 112,856Z" fill="{HITAM}"/>'
        + f'<path d="M130,692 Q540,620 950,692" fill="none" stroke="{KREM}" stroke-width="3" opacity=".55"/>'
        + f'<path d="M130,834 Q540,762 950,834" fill="none" stroke="{KREM}" stroke-width="3" opacity=".55"/>'
        + f'<text font-family="Bowlby One" font-size="150" fill="{KREM}" letter-spacing="10">'
          f'<textPath href="#arc2" startOffset="50%" text-anchor="middle">NYUSU</textPath></text>'
        # It's
        + f'<text x="262" y="636" font-family="Yellowtail" font-size="170" fill="{HITAM}" stroke="{KREM}" stroke-width="14" '
          f'paint-order="stroke" stroke-linejoin="round" text-anchor="middle" transform="rotate(-9 262 636)">It’s</text>'
        # TIME
        + f'<text x="552" y="948" font-family="Oswald" font-weight="600" font-size="88" letter-spacing="44" '
          f'fill="{HITAM}" text-anchor="middle">TIME</text>'
        + f'<path d="M150,918 H352 M728,918 H930" stroke="{HITAM}" stroke-width="5" stroke-linecap="round"/>'
        + f'<path d="{star}" transform="translate(372,918)" fill="{HITAM}"/><path d="{star}" transform="translate(708,918)" fill="{HITAM}"/>'
        + f'<text x="545" y="996" font-family="Oswald" font-weight="500" font-size="27" letter-spacing="11" '
          f'fill="{HITAM}" text-anchor="middle">SUSU SAPI SEGAR</text>'
    )
    return svg(1080, 1080, body, defs, bg)


# =============================================================================
# OPSI 3 — MODERN SPOT: wordmark huruf kecil membulat, belang di dalam huruf
# =============================================================================
DROP = "M0,-1.15 C0.5,-0.35 0.82,0.05 0.82,0.42 A0.82,0.82 0 1 1 -0.82,0.42 C-0.82,0.05 -0.5,-0.35 0,-1.15Z"


def wordmark3(x, y, size, ink, halo=None):
    """wordmark bertumpuk; (x, y) = kiri baseline 'nyusu'. Huruf 'nyusu' bermotif belang sapi."""
    F, W = "Baloo 2", 800
    FF = "'Baloo 2'"          # nama font berangka harus dikutip di CSS
    ls = -size * 0.005
    small = size * 0.40
    wn = text_w(F, size, "nyusu", W, spacing=ls)
    # belang: (x relatif lebar kata, tinggi di atas baseline, radius) dalam satuan size
    layout = [(0.07, 0.50, 0.17), (0.20, 0.02, 0.11), (0.335, 0.44, 0.13), (0.50, 0.08, 0.17),
              (0.70, 0.56, 0.11), (0.80, 0.04, 0.13), (0.955, 0.42, 0.16), (0.27, -0.22, 0.10)]
    rnd = random.Random(4)
    spots = [blob(x + wn * fx, y - size * fy, size * fr, 300 + i, jit=0.24, sx=rnd.uniform(1.0, 1.3), rot=rnd.uniform(0, 3))
             for i, (fx, fy, fr) in enumerate(layout)]
    big = (f'x="{x:.1f}" y="{y:.1f}" font-family="{FF}" font-weight="{W}" font-size="{size}" '
           f'letter-spacing="{ls:.2f}"')
    sm = f'font-family="{FF}" font-weight="{W}" font-size="{small:.1f}" fill="{ink}"'
    w_it = text_w(F, small, "it", W)
    dr, gap = small * 0.125, small * 0.035
    xs, ys = x + size * 0.015, y - size * 0.74
    w_time = text_w(F, small, "time", W)
    cid = f"nyusu{int(x)}"
    return (
        f'<clipPath id="{cid}"><text {big}>nyusu</text></clipPath>'
        + (f'<text {big} fill="{halo}" stroke="{halo}" stroke-width="{size * 0.16:.1f}" stroke-linejoin="round">nyusu</text>' if halo else "")
        + f'<text {big} fill="{HITAM}" stroke="{HITAM}" stroke-width="{size * 0.085:.1f}" stroke-linejoin="round">nyusu</text>'
        f'<text {big} fill="{PUTIH}">nyusu</text>'
        f'<g clip-path="url(#{cid})" fill="{HITAM}">' + "".join(f'<path d="{d}"/>' for d in spots) + "</g>"
        f'<text x="{xs:.1f}" y="{ys:.1f}" {sm}>it</text>'
        f'<path d="{DROP}" transform="translate({xs + w_it + gap + dr:.1f},{ys - small * 0.585:.1f}) rotate(16) scale({dr:.2f})" fill="{PINK}"/>'
        f'<text x="{xs + w_it + 2 * gap + 2 * dr:.1f}" y="{ys:.1f}" {sm}>s</text>'
        f'<text x="{x + wn - w_time - size * 0.01:.1f}" y="{y + small * 0.98:.1f}" {sm}>time</text>'
    ), wn


def opsi3(bg=KREM, dark=False):
    ink, patch = (PUTIH, PUTIH) if dark else (HITAM, HITAM)
    defs = font_css("Baloo 2") + outline_filter("sticker", PUTIH, 9)
    size = 292
    wn = text_w("Baloo 2", size, "nyusu", 800, spacing=-size * 0.005)
    wm, _ = wordmark3((1080 - wn) / 2, 892, size, ink, PUTIH if dark else None)
    corners = (
        f'<clipPath id="frame"><rect width="1080" height="1080"/></clipPath><g clip-path="url(#frame)" fill="{patch}">'
        f'<path d="{blob(18, 30, 150, 41, jit=0.2, sx=1.25)}"/>'
        f'<path d="{blob(1080, 40, 118, 42, jit=0.2, sx=1.2)}"/>'
        f'<path d="{blob(1096, 560, 96, 43, jit=0.2, sy=1.3)}"/>'
        f'<path d="{blob(-14, 600, 70, 44, jit=0.2, sy=1.2)}"/></g>'
    )
    body = corners + cow(250, 52, 590, "sticker" if dark else None) + wm
    return svg(1080, 1080, body, defs, bg)


def opsi3_horizontal(bg=KREM, dark=False):
    ink = PUTIH if dark else HITAM
    defs = font_css("Baloo 2") + outline_filter("sticker", PUTIH, 9)
    size = 330
    wm, wn = wordmark3(730, 474, size, ink, PUTIH if dark else None)
    body = cow(70, 74, 600, "sticker" if dark else None) + wm
    return svg(1840, 720, body, defs, bg)


# ---- render -----------------------------------------------------------------
def render(svg_path, png_path, w, h, scale=2):
    subprocess.run(
        ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
         "--default-background-color=00000000", "--virtual-time-budget=8000", f"--force-device-scale-factor={scale}",
         f"--window-size={w},{h}", f"--screenshot={png_path}", f"file://{svg_path}"],
        check=True, capture_output=True, timeout=120,
    )


def render_pdf(svg_path, pdf_path, w, h):
    html = svg_path.with_suffix(".print.html")
    html.write_text(f'<style>@page{{size:{w}px {h}px;margin:0}}html,body{{margin:0}}img{{display:block;width:{w}px;height:{h}px}}</style>'
                    f'<img src="{svg_path.name}">')
    try:
        subprocess.run(
            ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
             "--virtual-time-budget=8000", f"--print-to-pdf={pdf_path}", f"file://{html}"],
            check=True, capture_output=True, timeout=120,
        )
    finally:
        html.unlink()


FINAL_DIR = ROOT / "logo-final"
OUT_DIR = {"its-nyusu-time-logo": FINAL_DIR}      # selain ini masuk ke logos/
PDF = {"its-nyusu-time-logo", "opsi-1-moo-badge", "opsi-2-dairy-vintage", "opsi-3-modern-spot", "opsi-3-modern-spot-horizontal"}

JOBS = [
    # nama file, fungsi, kwargs, (w, h)
    ("its-nyusu-time-logo", logo_final, {}, (1080, 1080)),
    ("opsi-1-moo-badge", opsi1, {"bg": None}, (1080, 1080)),
    ("opsi-1-moo-badge-latar-krem", opsi1, {"bg": KREM, "inner": KREM}, (1080, 1080)),
    ("opsi-2-dairy-vintage", opsi2, {"bg": KREM}, (1080, 1080)),
    ("opsi-2-dairy-vintage-transparent", opsi2, {"bg": None}, (1080, 1080)),
    ("opsi-3-modern-spot", opsi3, {"bg": KREM, "dark": False}, (1080, 1080)),
    ("opsi-3-modern-spot-gelap", opsi3, {"bg": HITAM, "dark": True}, (1080, 1080)),
    ("opsi-3-modern-spot-transparent", opsi3, {"bg": None, "dark": False}, (1080, 1080)),
    ("opsi-3-modern-spot-horizontal", opsi3_horizontal, {"bg": KREM, "dark": False}, (1840, 720)),
    ("opsi-3-modern-spot-horizontal-gelap", opsi3_horizontal, {"bg": HITAM, "dark": True}, (1840, 720)),
]

def preview():
    """lembar perbandingan: logo lama + 3 opsi, plus tampilan ukuran avatar"""
    from PIL import Image, ImageDraw

    tiles = [
        ("Logo lama", ROOT / "images" / "logo.jpg"),
        ("Opsi 1 — Moo Badge", OUT / "opsi-1-moo-badge-latar-krem.png"),
        ("Opsi 2 — Dairy Vintage", OUT / "opsi-2-dairy-vintage.png"),
        ("Opsi 3 — Modern Spot", OUT / "opsi-3-modern-spot.png"),
    ]
    T, G, M = 620, 40, 60
    W_ = M * 2 + T * 4 + G * 3
    sheet = Image.new("RGB", (W_, 1060), "#E4E1DA")
    d = ImageDraw.Draw(sheet)
    f1 = ImageFont.truetype(str(FONT_DIR / "Oswald-wght.ttf"), 40)
    f1.set_variation_by_axes([600])
    f2 = ImageFont.truetype(str(FONT_DIR / "Oswald-wght.ttf"), 24)
    for i, (label, path) in enumerate(tiles):
        x = M + i * (T + G)
        im = Image.open(path).convert("RGB")
        d.text((x, 44), label, font=f1, fill=HITAM)
        sheet.paste(im.resize((T, T), Image.LANCZOS), (x, 112))
        d.text((x, 770), "Ukuran avatar: 128 px & 64 px", font=f2, fill=ABU_TUA)
        sheet.paste(im.resize((128, 128), Image.LANCZOS), (x, 820))
        sheet.paste(im.resize((64, 64), Image.LANCZOS), (x + 160, 884))
    sheet.save(OUT / "preview.png")


if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name, fn, kw, (w, h) in JOBS:
        if only and not any(o in name for o in only):
            continue
        out = OUT_DIR.get(name, OUT)
        out.mkdir(exist_ok=True)
        p = out / f"{name}.svg"
        p.write_text(fn(**kw))
        if "--no-render" not in sys.argv:
            render(p, out / f"{name}.png", w, h)
            if name in PDF:
                render_pdf(p, out / f"{name}.pdf", w, h)
        print("ok", name)
    if not only and "--no-render" not in sys.argv:
        preview()
        print("ok preview")
