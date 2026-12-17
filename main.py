"""Halo Slipping, Paw Still Typing - one-frame picture, drawn with Pillow.

A grey tabby sits squarely ON a keyboard, one paw still planted on a
glowing key, the other raised in a 'stop, wasn't me' gesture, halo
slipping sideways, while the monitor behind glows with the gibberish
it just typed and a sent envelope flies off the screen.
Deterministic, no network. Writes only $MAKEFUN_OUTPUT_DIR/entry.png.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 3
W = H = 1024


def S(v):
    return int(round(v * SS))


def box(x0, y0, x1, y1):
    return [S(x0), S(y0), S(x1), S(y1)]


def pts(seq):
    return [(S(x), S(y)) for x, y in seq]


INK = (38, 34, 52)
WALL_T = (34, 52, 84)
WALL_B = (22, 34, 62)
DESK = (96, 62, 48)
DESK_D = (72, 44, 34)
SCREEN = (196, 240, 255)
SCREEN_D = (140, 205, 240)
MONITOR = (30, 32, 48)
KEY = (238, 240, 248)
KEY_D = (196, 202, 220)
FUR = (148, 156, 176)
FUR_D = (104, 112, 136)
FUR_L = (196, 202, 218)
CREAM = (250, 240, 222)
PINK = (244, 140, 160)
GOLD = (255, 206, 64)
RED = (238, 84, 84)
TEAL = (64, 200, 190)


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ] if bold else ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]
    for n in names:
        try:
            return ImageFont.truetype(n, S(size))
        except Exception:
            pass
    try:
        return ImageFont.load_default(size=S(size))
    except Exception:
        return ImageFont.load_default()


def gradient(img, top, bottom):
    d = ImageDraw.Draw(img)
    for y in range(S(H)):
        t = y / S(H)
        d.line([(0, y), (S(W), y)],
               fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))


def ellipse(d, b, fill, outline=None, width=0):
    d.ellipse(box(*b), fill=fill, outline=outline, width=S(width) if width else 1)


def rrect(d, b, r, fill, outline=None, width=0):
    d.rounded_rectangle(box(*b), radius=S(r), fill=fill, outline=outline,
                        width=S(width) if width else 1)


def line(d, seq, fill, width=4):
    d.line(pts(seq), fill=fill, width=S(width), joint="curve")


def poly(d, seq, fill, outline=None, width=0):
    d.polygon(pts(seq), fill=fill, outline=outline, width=S(width) if width else 1)


def glow(base, draw_fn, blur=18):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(S(blur))))


def paw(d, cx, cy, rx, ry, fill, toe=CREAM):
    ellipse(d, (cx - rx, cy - ry, cx + rx, cy + ry), fill, INK, 5)
    for dx in (-0.55, 0, 0.55):
        ellipse(d, (cx + dx * rx - rx * 0.22, cy - ry * 0.95,
                    cx + dx * rx + rx * 0.22, cy - ry * 0.35), toe, INK, 3)


def draw():
    img = Image.new("RGBA", (S(W), S(H)), WALL_B + (255,))
    gradient(img, WALL_T, WALL_B)
    d = ImageDraw.Draw(img)

    # wall stars / picture frame / lamp glow spots
    for x, y, r in [(70, 90, 5), (150, 60, 4), (930, 80, 5), (860, 150, 4), (60, 300, 4)]:
        ellipse(d, (x - r, y - r, x + r, y + r), (255, 230, 150))
    rrect(d, (856, 196, 982, 330), 10, (52, 70, 108), INK, 5)
    ellipse(d, (896, 222, 942, 268), GOLD, INK, 4)          # moon picture
    ellipse(d, (914, 214, 952, 258), (52, 70, 108))
    poly(d, [(872, 314), (918, 272), (946, 300), (962, 282), (972, 314)], (70, 96, 140))

    # desk
    poly(d, [(0, 812), (1024, 812), (1024, 1024), (0, 1024)], DESK)
    line(d, [(0, 812), (1024, 812)], DESK_D, 6)
    for x in range(60, 1024, 180):
        line(d, [(x, 900), (x + 120, 900)], DESK_D, 3)

    # ---- monitor (behind, left) ----
    glow(img, lambda g: g.rounded_rectangle(box(36, 96, 600, 560), radius=S(26),
                                            fill=(120, 210, 255, 110)), 26)
    d = ImageDraw.Draw(img)
    rrect(d, (36, 96, 600, 560), 26, MONITOR, INK, 6)
    rrect(d, (62, 122, 574, 508), 14, SCREEN)
    # screen header bar + dots
    rrect(d, (62, 122, 574, 172), 14, SCREEN_D)
    d.rectangle(box(62, 150, 574, 172), fill=SCREEN_D)
    for i, c in enumerate([RED, GOLD, TEAL]):
        ellipse(d, (84 + i * 34, 134, 106 + i * 34, 156), c, INK, 3)
    # gibberish typed across the screen
    f1, f2 = font(40), font(30)
    gib = ["asdfghjkl;;;;", "qwertyuiop[]\\", "zxcvbnm,./;;;;",
           "asdkfjalskdjf", "pppppppppppppp"]
    for i, t in enumerate(gib):
        d.text((S(88), S(192 + i * 52)), t, font=f1 if i < 3 else f2, fill=(34, 84, 130))
    d.text((S(88), S(452)), "asdf", font=f1, fill=(34, 84, 130))
    # cursor block
    d.rectangle(box(196, 452, 222, 492), fill=(34, 84, 130))
    # big paw print stamped on screen corner
    ellipse(d, (452, 404, 540, 478), (120, 190, 235))
    for dx, dy in [(-38, -34), (0, -48), (38, -34)]:
        ellipse(d, (496 + dx - 20, 440 + dy - 24, 496 + dx + 20, 440 + dy + 24),
                (120, 190, 235))
    # monitor stand
    poly(d, [(282, 560), (354, 560), (380, 640), (256, 640)], MONITOR)
    rrect(d, (206, 632, 430, 660), 12, MONITOR, INK, 4)

    # sent envelope flying off the top-right of the screen
    ex, ey = 820, 446
    for i in range(3):
        line(d, [(ex - 92 - i * 8, ey + 6 + i * 26), (ex - 30, ey + 6 + i * 26)],
             (160, 210, 245), 7)
    rrect(d, (ex, ey, ex + 118, ey + 82), 10, (255, 252, 240), INK, 5)
    poly(d, [(ex + 4, ey + 6), (ex + 59, ey + 52), (ex + 114, ey + 6)], (255, 224, 150), INK, 4)
    ellipse(d, (ex + 88, ey - 20, ex + 132, ey + 24), RED, INK, 4)
    line(d, [(ex + 98, ey + 2), (ex + 118, ey + 2)], (255, 255, 255), 6)
    poly(d, [(ex + 112, ey - 8), (ex + 126, ey + 2), (ex + 112, ey + 12)], (255, 255, 255))

    # coffee mug, tipped, right side of desk
    poly(d, [(872, 742), (956, 742), (946, 838), (882, 838)], TEAL, INK, 5)
    d.arc(box(934, 756, 996, 824), start=-70, end=80, fill=INK, width=S(11))
    ellipse(d, (872, 728, 956, 758), (120, 74, 44), INK, 4)
    for x in (896, 924):
        line(d, [(x, 700), (x - 10, 672), (x + 6, 646)], (200, 225, 245), 6)

    # ---- keyboard in perspective, bottom, cat sits ON it ----
    poly(d, [(70, 1024), (150, 742), (900, 742), (990, 1024)], (44, 48, 72), INK, 6)
    rows = [(762, 812, 176, 874), (826, 880, 150, 900), (894, 952, 122, 928), (966, 1024, 92, 958)]
    for ri, (y0, y1, x0, x1) in enumerate(rows):
        n = 11
        kw = (x1 - x0) / n
        for i in range(n):
            kx0 = x0 + i * kw + 5
            kx1 = x0 + (i + 1) * kw - 5
            pressed = (ri == 1 and i == 7)
            col = GOLD if pressed else (KEY if (i + ri) % 5 else KEY_D)
            rrect(d, (kx0, y0 + 4, kx1, y1 - 6), 9, col, INK, 3)
            if pressed:
                glow(img, lambda g: g.rounded_rectangle(
                    box(kx0 - 8, y0 - 4, kx1 + 8, y1 + 2), radius=S(14),
                    fill=(255, 206, 64, 150)), 12)
                d = ImageDraw.Draw(img)
    # flying keycaps
    for (x, y, a) in [(120, 700, -18), (196, 646, 14), (884, 668, 20)]:
        cap = Image.new("RGBA", (S(76), S(76)), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        cd.rounded_rectangle(box(8, 14, 68, 64), radius=S(10), fill=KEY, outline=INK, width=S(4))
        cd.ellipse(box(28, 28, 48, 48), fill=KEY_D)
        img.alpha_composite(cap.rotate(a, resample=Image.BICUBIC, expand=False),
                            (S(x - 38), S(y - 38)))
    d = ImageDraw.Draw(img)
    for x, y in [(120, 760), (196, 706), (884, 728)]:
        line(d, [(x - 16, y), (x + 16, y)], (170, 200, 235), 5)

    # ---- tail curling out left, tip up ----
    tail = [(430, 800), (360, 832), (282, 832), (224, 796), (196, 734), (202, 676)]
    line(d, tail, INK, 58)
    line(d, tail, FUR, 44)
    for t in (0.25, 0.5, 0.75):
        i = t * (len(tail) - 1)
        j = int(i)
        x = tail[j][0] + (tail[j + 1][0] - tail[j][0]) * (i - j)
        y = tail[j][1] + (tail[j + 1][1] - tail[j][1]) * (i - j)
        line(d, [(x - 13, y - 15), (x + 13, y + 15)], FUR_D, 10)
    ellipse(d, (176, 640, 230, 694), CREAM, INK, 5)

    # ---- cat body sitting on the keys ----
    ellipse(d, (408, 520, 806, 912), FUR, INK, 7)                 # haunches/body
    ellipse(d, (492, 600, 724, 900), CREAM)                        # belly
    ellipse(d, (408, 520, 806, 700), FUR)                          # chest blend
    # back stripes
    for x, y, ln in [(452, 586, 54), (440, 648, 60), (756, 586, 54), (768, 648, 60)]:
        line(d, [(x, y), (x + (ln if x < 600 else -ln), y + 16)], FUR_D, 14)
    # hind feet planted on keyboard, either side
    paw(d, 446, 884, 66, 40, FUR_L)
    paw(d, 778, 884, 66, 40, FUR_L)

    # left foreleg raised: 'stop / wasn't me'
    line(d, [(492, 640), (404, 556), (368, 462)], INK, 74)
    line(d, [(492, 640), (404, 556), (368, 462)], FUR, 58)
    paw(d, 360, 428, 58, 62, FUR_L)
    ellipse(d, (332, 420, 388, 478), PINK, INK, 4)                 # pad facing viewer

    # right foreleg down, paw PLANTED on the glowing key
    line(d, [(716, 646), (756, 752), (772, 836)], INK, 74)
    line(d, [(716, 646), (756, 752), (772, 836)], FUR, 58)
    paw(d, 778, 862, 62, 44, FUR_L)
    for dx in (-34, 0, 34):                                        # toes gripping key
        line(d, [(778 + dx, 884), (778 + dx, 906)], INK, 6)
    d.arc(box(700, 788, 856, 944), start=300, end=150, fill=GOLD, width=S(12))               # glow ring on pressed key
    for ang in (-50, -15, 20):
        import math as _m
        x0 = 778 + 92 * _m.cos(_m.radians(ang)); y0 = 866 + 92 * _m.sin(_m.radians(ang))
        x1 = 778 + 118 * _m.cos(_m.radians(ang)); y1 = 866 + 118 * _m.sin(_m.radians(ang))
        line(d, [(x0, y0), (x1, y1)], GOLD, 9)

    # ---- head, turned to viewer, caught ----
    # ears (slightly flattened, guilty)
    poly(d, [(452, 356), (420, 196), (566, 262)], FUR, INK, 7)
    poly(d, [(762, 356), (794, 196), (648, 262)], FUR, INK, 7)
    poly(d, [(462, 326), (446, 238), (528, 278)], PINK)
    poly(d, [(752, 326), (768, 238), (686, 278)], PINK)
    ellipse(d, (420, 238, 794, 620), FUR, INK, 7)
    # forehead tabby stripes
    for x in (556, 607, 658):
        line(d, [(x, 262), (x, 316)], FUR_D, 15)
    # cheeks / muzzle
    ellipse(d, (488, 430, 726, 606), CREAM)
    ellipse(d, (420, 380, 560, 540), FUR_L)
    ellipse(d, (654, 380, 794, 540), FUR_L)
    ellipse(d, (488, 430, 726, 606), CREAM)
    # huge innocent eyes, pupils slid sideways toward the screen (left)
    for cx in (528, 686):
        ellipse(d, (cx - 56, 356, cx + 56, 472), (255, 255, 255), INK, 6)
        ellipse(d, (cx - 52, 372, cx + 8, 456), (52, 120, 84), INK, 4)
        ellipse(d, (cx - 40, 386, cx - 6, 442), INK)
        ellipse(d, (cx - 44, 380, cx - 24, 402), (255, 255, 255))
        ellipse(d, (cx - 18, 424, cx - 4, 440), (255, 255, 255))
        # raised worried brows
        d.arc(box(cx - 62, 318, cx + 62, 392), start=200, end=330, fill=INK, width=S(9))
    # nose + tiny 'o' mouth of denial
    poly(d, [(584, 492), (630, 492), (607, 520)], PINK, INK, 4)
    line(d, [(607, 520), (607, 536)], INK, 5)
    ellipse(d, (586, 536, 628, 580), (120, 52, 64), INK, 5)
    ellipse(d, (596, 556, 618, 576), PINK)
    # whiskers, splayed
    for sgn in (-1, 1):
        for dy, ln in [(-16, 118), (8, 132), (32, 112)]:
            x0 = 607 + sgn * 66
            line(d, [(x0, 512 + dy), (x0 + sgn * ln, 500 + dy * 2)], (250, 248, 240), 6)
    # blush of guilt
    for cx in (486, 728):
        ellipse(d, (cx - 40, 478, cx + 40, 522), (248, 168, 168))

    # slipping halo, tilted, above head
    halo = Image.new("RGBA", (S(360), S(150)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse(box(30, 34, 330, 116), outline=GOLD, width=S(26))
    hd.ellipse(box(30, 34, 330, 116), outline=(255, 240, 180), width=S(10))
    img.alpha_composite(halo.rotate(16, resample=Image.BICUBIC), (S(428), S(96)))
    d = ImageDraw.Draw(img)
    for x, y in [(452, 150), (776, 118), (716, 84)]:               # sparkles
        line(d, [(x - 16, y), (x + 16, y)], GOLD, 7)
        line(d, [(x, y - 16), (x, y + 16)], GOLD, 7)
    # sweat drop of panic
    poly(d, [(826, 300), (800, 356), (852, 356)], (140, 210, 250), INK, 4)
    ellipse(d, (798, 340, 854, 392), (140, 210, 250), INK, 4)

    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw().save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
