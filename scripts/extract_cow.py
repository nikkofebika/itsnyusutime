"""Ekstrak maskot sapi dari images/logo.jpg.

Hasil:
  logos/assets/cow-flat.png  warna flat + tepi keras, 3x (bahan vektorisasi)
  logos/assets/cow.png       sama, tepi halus (fallback raster)

Cara kerja: gambar diperbesar 3x, tiap piksel dicocokkan ke warna flat terdekat
(warna sapi + warna latar). Latar (pojok hitam, ring abu, lingkaran abu muda) dan
tulisan lama dibuang, lalu dagu yang tertutup tulisan "It's" digambar ulang.
"""
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SRC = "images/logo.jpg"
K = 3                                  # faktor perbesaran
BOX = (96, 0, 924, 780)                # area kerja (koordinat logo asli)
CX, CY, R_IN, R_OUT = 539.5, 540, 361, 540

PAL = [
    (50, 45, 42),     # 0 hitam moncong
    (42, 37, 34),     # 1 hitam wajah/dagu
    (36, 35, 31),     # 2 bayangan
    (26, 26, 21),     # 3 bayangan gelap (mata, telinga, garis mulut)
    (247, 247, 247),  # 4 putih
    (199, 199, 199),  # 5 tanduk
    (237, 130, 138),  # 6 lidah
    (190, 92, 106),   # 7 lipatan lidah
]
BG = [(76, 76, 78), (231, 231, 231), (1, 1, 1)]   # ring, lingkaran dalam, pojok

src = Image.open(SRC).convert("RGB").crop(BOX)
W, H = src.width * K, src.height * K
big = src.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.0))


def P(x, y):
    """koordinat logo asli -> koordinat kerja"""
    return ((x - BOX[0]) * K, (y - BOX[1]) * K)


def boxmask(*boxes):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for x0, y0, x1, y1 in boxes:
        d.rectangle([P(x0, y0), P(x1, y1)], fill=255)
    return m


def disk(r):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([P(CX - r, CY - r), P(CX + r, CY + r)], fill=255)
    return m


inv = ImageChops.invert
# di mana tiap warna boleh muncul (mencegah piksel peralihan salah kelas)
zone_cow = {
    5: boxmask((100, 0, 272, 262), (722, 0, 870, 172)),   # tanduk
    6: boxmask((515, 538, 752, 634)),                     # lidah
    7: boxmask((515, 538, 752, 634)),
}
zone_bg = [
    ImageChops.multiply(inv(disk(R_IN - 2)), disk(R_OUT + 2)),   # ring
    disk(R_IN + 2),                                              # lingkaran dalam
    inv(disk(R_OUT - 2)),                                        # pojok
]


def dist(color, zone=None):
    d = ImageChops.difference(big, Image.new("RGB", (W, H), color)).convert("L", (0.334, 0.333, 0.333, 0))
    if zone is not None:
        d.paste(255, (0, 0), inv(zone))
    return d


def argmin(entries):
    """entries: [(label, dist_image)] -> gambar label dengan jarak terkecil"""
    best = Image.new("L", (W, H), 255)
    lab = Image.new("L", (W, H), 255)
    for label, d in entries:
        win = ImageChops.subtract(best, d).point(lambda v: 255 if v > 0 else 0)
        lab.paste(label, (0, 0), win)
        best = ImageChops.darker(best, d)
    return lab


cow_d = [(i, dist(c, zone_cow.get(i))) for i, c in enumerate(PAL)]
bg_d = [(100 + i, dist(c, zone_bg[i])) for i, c in enumerate(BG)]
lab_all = argmin(cow_d + bg_d)
lab = argmin(cow_d)

# latar = kelas latar yang cukup tebal dan tersambung ke luar
cow_any = lab_all.point(lambda v: 255 if v < 100 else 0)
cow_any = cow_any.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))   # buang garis tipis (halo JPEG, batas lingkaran)
bg = inv(cow_any)
bg = bg.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))             # buang serpihan latar di dalam sapi
for s in [(100, 20), (110, 540), (540, 30), (250, 600), (850, 620), (300, 330), (860, 380), (900, 100), (700, 740)]:
    p = P(*s)
    if bg.getpixel(p) == 255:
        ImageDraw.floodfill(bg, p, 128)
bg = bg.point(lambda v: 255 if v == 128 else 0)

# buang tulisan lama
d = ImageDraw.Draw(bg)
d.rectangle([P(370, 622), P(598, 780)], fill=255)    # kotak "It's"
d.rectangle([P(96, 722), P(924, 780)], fill=255)     # "Nyusu" ke bawah

# gambar ulang dagu yang tadinya tertutup tulisan
chin = Image.new("L", (W, H), 0)
pts = [(392, 590), (400, 622), (412, 668), (432, 706), (470, 734), (520, 746), (570, 738), (604, 722), (772, 654), (772, 590)]
ImageDraw.Draw(chin).polygon([P(x, y) for x, y in pts], fill=255)
chin = chin.filter(ImageFilter.GaussianBlur(10 * K)).point(lambda v: 255 if v > 127 else 0)
new_px = ImageChops.multiply(chin, bg)                      # dagu yang jatuh di area kosong
grown = ImageChops.multiply(new_px.filter(ImageFilter.MaxFilter(9)), chin)
jaw = Image.new("L", (W, H), 0)                             # kiri garis mulut = lanjutan moncong
ImageDraw.Draw(jaw).polygon([P(x, y) for x, y in [(370, 590), (518, 590), (518, 618), (504, 642), (489, 670), (471, 700), (452, 730), (440, 760), (370, 760)]], fill=255)
lab.paste(1, (0, 0), grown)
lab.paste(0, (0, 0), ImageChops.multiply(grown, jaw))
bg.paste(0, (0, 0), new_px)
ImageDraw.Draw(lab).rectangle([P(645, 668), P(668, 690)], fill=1)   # bintik sisa tulisan

# rapikan serpihan tipis antar-warna, haluskan garis luar
# hanya bagian yang tersambung ke kepala sapi yang dipakai (sisa tulisan/garis lepas dibuang)
cowm = inv(bg)
ImageDraw.floodfill(cowm, P(600, 420), 128)
bg = cowm.point(lambda v: 0 if v == 128 else 255)

# garis hitam tipis di tepi tanduk (piksel peralihan tanduk-ring) -> warna tanduk
dark = ImageChops.multiply(lab.point(lambda v: 255 if v <= 3 else 0), inv(bg))
thin = ImageChops.subtract(dark, dark.filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(13)))
lab.paste(5, (0, 0), ImageChops.multiply(thin, zone_cow[5]))

lab.paste(200, (0, 0), bg)                       # latar tidak ikut "memilih" di ModeFilter
edge_fill = lab.filter(ImageFilter.MinFilter(7))  # piksel tepi mengambil warna sapi terdekat
lab = lab.filter(ImageFilter.ModeFilter(9))
lab.paste(edge_fill, (0, 0), lab.point(lambda v: 255 if v == 200 else 0))
alpha = inv(bg).filter(ImageFilter.GaussianBlur(2.5)).point(lambda v: 255 if v > 127 else 0)

out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for i, c in enumerate(PAL):
    out.paste(c + (255,), (0, 0), lab.point(lambda v, i=i: 255 if v == i else 0))
out = Image.composite(out, Image.new("RGBA", (W, H), (0, 0, 0, 0)), alpha)   # piksel kosong = (0,0,0,0)
out.putalpha(alpha)
bbox = alpha.getbbox()
pad = 12
bbox = (max(bbox[0] - pad, 0), max(bbox[1] - pad, 0), min(bbox[2] + pad, W), min(bbox[3] + pad, H))
out = out.crop(bbox)
out.save("logos/assets/cow-flat.png")

soft = out.copy()
soft.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(0.9)))
soft.save("logos/assets/cow.png")
print("saved", out.size)
