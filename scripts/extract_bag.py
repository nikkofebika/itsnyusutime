#!/usr/bin/env python3
"""Potong kantong susu dari images/14.jpeg menjadi images/kantong-susu.png (latar transparan).

Pakai:  python3 scripts/extract_bag.py            (simpan PNG)
        python3 scripts/extract_bag.py --cek DIR  (simpan juga gambar pembesaran tepi ke DIR untuk diperiksa)

Kontur di bawah ditelusuri dari pembesaran 3x foto aslinya (titik tiap +-20-40 px, sudah digeser
+-2 px ke dalam supaya latar tidak ikut). Mask digambar pada 4x resolusi lalu dikecilkan supaya
tepinya halus. Hanya butuh Pillow.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "images" / "14.jpeg"
OUT = ROOT / "images" / "kantong-susu.png"
SS = 4  # supersampling

# searah jarum jam, mulai dari jumbai kiri (koordinat piksel 14.jpeg)
KONTUR = [
    # jumbai plastik di atas ikatan
    (655, 203), (662, 189), (674, 177), (686, 166), (700, 161), (715, 162), (724, 171), (732, 183),
    (727, 196), (716, 206), (706, 214), (702, 222),
    # ikatan karet, sisi kanan
    (703, 230), (703, 238),
    # bahu dan sisi kanan
    (722, 242), (745, 246), (770, 255), (793, 266), (812, 280), (828, 297), (840, 315), (849, 337),
    (855, 370), (857, 400), (858, 480), (859, 560), (861, 600), (864, 650), (868, 690), (872, 725),
    (877, 760), (885, 800), (897, 838), (911, 856),
    # dasar
    (880, 857), (840, 856), (790, 854), (740, 851), (680, 849), (640, 851), (590, 854), (540, 859),
    (500, 862), (472, 863),
    # sisi kiri dan bahu kiri
    (486, 840), (495, 820), (502, 800), (510, 760), (517, 720), (521, 680), (523, 640), (525, 580),
    (527, 520), (530, 460), (534, 400), (538, 345), (541, 320), (550, 297), (562, 281), (580, 271),
    (602, 260), (630, 247), (660, 241), (678, 239),
    # ikatan karet sisi kiri, kembali ke jumbai
    (678, 230), (680, 221), (668, 216), (657, 210),
]


def mask(size):
    w, h = size
    big = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(big).polygon([(x * SS, y * SS) for x, y in KONTUR], fill=255)
    big = big.filter(ImageFilter.GaussianBlur(SS * 1.1))  # haluskan sudut antar titik + feather tipis
    return big.resize((w, h), Image.LANCZOS)


def main():
    im = Image.open(SRC).convert("RGB")
    # huruf dari desain asli menimpa bahu kiri kantong: timpa dengan putih susu di sebelahnya
    px = im.load()
    for y in range(272, 326):
        for x in range(528, 570):
            if min(px[x, y]) < 205:
                px[x, y] = px[x + 40, y + 6]
    im_s = im.filter(ImageFilter.GaussianBlur(2))
    im.paste(im_s.crop((528, 272, 570, 326)), (528, 272))
    a = mask(im.size)
    out = im.convert("RGBA")
    out.putalpha(a)
    box = a.point(lambda v: 255 if v > 4 else 0).getbbox()
    box = (box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4)
    out = out.crop(box)
    out.save(OUT)
    print(OUT.relative_to(ROOT), out.size)

    if "--cek" in sys.argv:
        d = Path(sys.argv[sys.argv.index("--cek") + 1])
        d.mkdir(parents=True, exist_ok=True)
        for nama, warna in [("biru", (63, 169, 227)), ("gelap", (30, 30, 40))]:
            bg = Image.new("RGBA", out.size, warna + (255,))
            bg.alpha_composite(out)
            bg = bg.convert("RGB")
            bg.save(d / f"cek-{nama}.png")
            w, h = bg.size
            for bagian, b in [("atas", (0, 0, w, h // 4)), ("kiri", (0, h // 4, w // 2, h * 3 // 4)),
                              ("kanan", (w // 2, h // 4, w, h * 3 // 4)), ("bawah", (0, h * 3 // 4, w, h))]:
                c = bg.crop(b)
                c.resize((c.width * 3, c.height * 3), Image.LANCZOS).save(d / f"cek-{nama}-{bagian}.png")


if __name__ == "__main__":
    main()
