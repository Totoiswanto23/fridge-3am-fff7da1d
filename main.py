#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Draws a single 1024x1024 PNG of the inside of a fridge at 3 a.m., where the
food is living its secret night life:

  * the leftovers hold a secret meeting around a tiny table (a little jar
    with a tie is speaking, the others lean in);
  * the milk carton stands guard with a flashlight, beam sweeping the meeting;
  * a slice of cake with one bite taken out pretends to be asleep under a
    blanket, eyes shut, on the bottom shelf;
  * the rest of the food sleeps on the top shelf while the fridge bulb glows
    and a little clock reads 3:00 AM.

Pure Pillow, no network, no randomness: two runs write byte-identical files.
Writes entry.png to $MAKEFUN_OUTPUT_DIR (default: the current directory).
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MAX_BYTES = 1_048_576


def load_font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def glow(img, cx, cy, radius, color, alpha=110):
    """Soft radial glow, drawn as concentric translucent discs."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 24
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(alpha * (1 - i / steps) ** 2)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (a,))
    img.alpha_composite(layer)


def rrect(d, box, rad, **kw):
    d.rounded_rectangle(box, radius=rad, **kw)


def eyes(d, cx, cy, dx, r=7, look=(0, 0), closed=False):
    """Two eyes centred on (cx, cy), dx apart. Closed = pretending to sleep."""
    if closed:
        for sx in (-dx, dx):
            d.arc([cx + sx - r, cy - r, cx + sx + r, cy + r], 20, 160,
                  fill=(30, 20, 20), width=3)
        return
    for sx in (-dx, dx):
        d.ellipse([cx + sx - r, cy - r, cx + sx + r, cy + r],
                  fill=(255, 255, 255), outline=(20, 20, 30), width=2)
        d.ellipse([cx + sx - r // 2 + look[0], cy - r // 2 + look[1],
                   cx + sx + r // 2 + look[0], cy + r // 2 + look[1]],
                  fill=(20, 20, 30))


def container(d, x, y, w, h, body, lid):
    rrect(d, [x, y, x + w, y + h], 14, fill=body, outline=(15, 15, 25), width=4)
    rrect(d, [x - 4, y - 14, x + w + 4, y + 8], 10, fill=lid,
          outline=(15, 15, 25), width=4)


def jar(d, x, y, w, h, body, lid):
    rrect(d, [x, y, x + w, y + h], 18, fill=body, outline=(15, 15, 25), width=4)
    rrect(d, [x - 3, y - 12, x + w + 3, y + 6], 8, fill=lid,
          outline=(15, 15, 25), width=4)


def draw_meeting(d, cx, shelf_y, scale=1.25):
    """The leftovers' secret meeting around a tiny table."""
    s = scale
    tx, ty = cx, shelf_y - 40 * s
    d.ellipse([tx - 95 * s, ty - 12 * s, tx + 95 * s, ty + 12 * s],
              fill=(120, 80, 45), outline=(15, 15, 25), width=3)
    d.rectangle([tx - 8 * s, ty + 8 * s, tx + 8 * s, shelf_y],
                fill=(100, 66, 36))
    d.ellipse([tx - 8, ty - 22, tx + 8, ty - 10], fill=(230, 200, 140))
    # the speaker: a little jar with a tie, standing on the table
    jx, jy = tx, ty - 78 * s
    jar(d, jx - 26 * s, jy, 52 * s, 62 * s, (200, 160, 90), (160, 40, 40))
    d.polygon([(jx, jy + 18 * s), (jx - 9 * s, jy + 30 * s),
               (jx, jy + 46 * s), (jx + 9 * s, jy + 30 * s)],
              fill=(170, 30, 30))
    eyes(d, jx, jy + 26 * s, 11 * s, r=6 * s, look=(0, 2))
    # listener left: tupperware, leaning in
    lx, ly = cx - 150 * s, shelf_y - 78 * s
    container(d, lx, ly, 96 * s, 66 * s, (190, 120, 80), (150, 60, 60))
    eyes(d, lx + 48 * s, ly + 34 * s, 16 * s, r=7 * s, look=(3, 1))
    d.line([lx + 96 * s, ly + 30 * s, lx + 118 * s, ly + 8 * s],
           fill=(15, 15, 25), width=4)
    # listener right: pickle jar
    rx, ry = cx + 108 * s, shelf_y - 92 * s
    jar(d, rx, ry, 74 * s, 84 * s, (90, 150, 80), (60, 110, 55))
    d.ellipse([rx + 12 * s, ry + 40 * s, rx + 34 * s, ry + 62 * s],
              fill=(140, 200, 90))
    d.ellipse([rx + 42 * s, ry + 46 * s, rx + 62 * s, ry + 66 * s],
              fill=(140, 200, 90))
    eyes(d, rx + 37 * s, ry + 24 * s, 13 * s, r=6 * s, look=(-3, 1))
    d.line([rx, ry + 30 * s, rx - 22 * s, ry + 8 * s],
           fill=(15, 15, 25), width=4)
    # listener front: a small bowl
    bx, by = cx - 60 * s, shelf_y - 52 * s
    d.pieslice([bx, by, bx + 70 * s, by + 56 * s], 0, 180,
               fill=(200, 200, 210), outline=(15, 15, 25), width=3)
    eyes(d, bx + 35 * s, by + 22 * s, 12 * s, r=5 * s, look=(2, 0))


def draw_milk(d, img, x, shelf_y, scale=1.1):
    """The milk carton standing guard with a flashlight."""
    s = scale
    w, h = 92 * s, 150 * s
    y = shelf_y - h
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bx, by = x - 6 * s, y + 62 * s
    bd.polygon([(bx, by - 14 * s), (bx, by + 14 * s),
                (bx - 330 * s, by + 95 * s), (bx - 330 * s, by - 95 * s)],
               fill=(255, 230, 130, 60))
    img.alpha_composite(beam)
    d = ImageDraw.Draw(img)
    d.polygon([(x, y + 26 * s), (x + w, y + 26 * s), (x + w, y + h), (x, y + h)],
              fill=(245, 245, 240), outline=(15, 15, 25))
    d.polygon([(x, y + 26 * s), (x + 16 * s, y), (x + w - 16 * s, y),
               (x + w, y + 26 * s)], fill=(220, 225, 235), outline=(15, 15, 25))
    d.rectangle([x + 16 * s, y, x + w - 16 * s, y + 8 * s],
                fill=(190, 195, 210), outline=(15, 15, 25))
    d.rectangle([x, y + 62 * s, x + w, y + 108 * s], fill=(40, 90, 180))
    d.text((x + w / 2, y + 85 * s), "MILK", font=load_font(int(30 * s)),
           fill=(255, 255, 255), anchor="mm")
    d.ellipse([x + 12 * s, y + 34 * s, x + 30 * s, y + 50 * s], fill=(30, 30, 30))
    d.ellipse([x + 62 * s, y + 38 * s, x + 78 * s, y + 52 * s], fill=(30, 30, 30))
    d.pieslice([x + 8 * s, y - 22 * s, x + w - 8 * s, y + 14 * s], 180, 360,
               fill=(40, 90, 180), outline=(15, 15, 25), width=3)
    eyes(d, x + w / 2, y + 44 * s, 16 * s, r=7 * s, look=(-4, 0))
    d.rounded_rectangle([x - 26 * s, y + 52 * s, x - 2 * s, y + 72 * s], radius=6,
                        fill=(60, 60, 70), outline=(15, 15, 25), width=3)
    d.ellipse([x - 30 * s, y + 54 * s, x - 18 * s, y + 70 * s],
              fill=(255, 240, 160))
    d.line([x + 6 * s, y + 66 * s, x - 14 * s, y + 62 * s],
           fill=(15, 15, 25), width=4)


def draw_cake(d, cx, shelf_y, scale=1.15):
    """A cake slice with one bite taken, pretending to sleep under a blanket."""
    s = scale
    d.ellipse([cx - 95 * s, shelf_y - 22 * s, cx + 95 * s, shelf_y + 6 * s],
              fill=(230, 230, 235), outline=(15, 15, 25), width=3)
    px, py = cx - 55 * s, shelf_y - 22 * s
    d.polygon([(px, py), (px + 120 * s, py), (px, py - 78 * s)],
              fill=(245, 180, 200), outline=(15, 15, 25))
    d.polygon([(px, py), (px + 120 * s, py), (px + 120 * s, py - 26 * s),
               (px, py - 26 * s)], fill=(250, 220, 225), outline=(15, 15, 25))
    # the bite: a notch out of the top edge, with crumbs
    d.ellipse([px + 76 * s, py - 34 * s, px + 108 * s, py - 2 * s],
              fill=(22, 34, 56))
    d.ellipse([px + 96 * s, py - 12 * s, px + 104 * s, py - 4 * s],
              fill=(245, 180, 200))
    d.ellipse([px + 108 * s, py - 22 * s, px + 114 * s, py - 16 * s],
              fill=(245, 180, 200))
    # cherry on the apex
    d.ellipse([px - 7 * s, py - 97 * s, px + 15 * s, py - 75 * s],
              fill=(200, 30, 50), outline=(15, 15, 25), width=2)
    # eyes shut — it was never touched
    eyes(d, px + 31 * s, py - 40 * s, 9 * s, r=6 * s, closed=True)
    # little blanket over the base
    d.polygon([(px - 6 * s, py), (px + 126 * s, py), (px + 118 * s, py - 18 * s),
               (px + 2 * s, py - 18 * s)], fill=(120, 160, 220),
              outline=(15, 15, 25))
    for i in range(5):
        bx = px + 10 * s + i * 24 * s
        d.line([bx, py - 2 * s, bx, py - 16 * s], fill=(90, 120, 180), width=2)


def draw_eggs(d, cx, shelf_y):
    """Egg carton, background sleeper on the bottom shelf."""
    s = 0.8
    x, y = cx - 90 * s, shelf_y - 46 * s
    d.rounded_rectangle([x, y, x + 180 * s, y + 46 * s], radius=10,
                        fill=(180, 170, 140), outline=(15, 15, 25), width=3)
    for i in range(4):
        ex = x + 22 * s + i * 42 * s
        d.ellipse([ex, y - 16 * s, ex + 30 * s, y + 12 * s],
                  fill=(245, 235, 210), outline=(15, 15, 25), width=2)
        d.ellipse([ex + 10 * s, y - 8 * s, ex + 16 * s, y - 2 * s],
                  fill=(40, 40, 50))
        d.ellipse([ex + 20 * s, y - 8 * s, ex + 26 * s, y - 2 * s],
                  fill=(40, 40, 50))


def draw_image():
    img = Image.new("RGBA", (W, H), (8, 12, 24, 255))
    d = ImageDraw.Draw(img)
    # fridge interior
    d.rectangle([0, 0, W, H], fill=(13, 20, 36))
    d.rounded_rectangle([60, 40, 964, 984], radius=36, fill=(22, 34, 56))
    d.rounded_rectangle([60, 40, 964, 984], radius=36,
                        outline=(48, 66, 100), width=6)
    d.rectangle([60, 40, 130, 984], fill=(16, 26, 46))
    d.rectangle([894, 40, 964, 984], fill=(16, 26, 46))
    # fridge bulb + glow
    glow(img, 512, 110, 340, (255, 214, 120), 110)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([472, 62, 552, 96], radius=10, fill=(40, 44, 52),
                        outline=(15, 15, 25), width=3)
    d.ellipse([478, 92, 546, 150], fill=(255, 226, 140),
              outline=(200, 160, 60), width=3)
    d.ellipse([500, 108, 524, 132], fill=(255, 244, 190))
    # little clock: 3:00 AM
    d.rounded_rectangle([92, 66, 232, 126], radius=12, fill=(10, 26, 20),
                        outline=(60, 90, 70), width=3)
    d.text((162, 96), "3:00", font=load_font(40), fill=(110, 255, 170),
           anchor="mm")
    d.text((162, 140), "AM", font=load_font(20), fill=(90, 160, 120),
           anchor="mm")
    # shelves
    for y in (330, 600, 840):
        d.rectangle([70, y, 954, y + 16], fill=(52, 68, 96),
                    outline=(30, 40, 62), width=2)
        d.rectangle([70, y + 16, 954, y + 22], fill=(30, 40, 62))
    # top shelf: the rest of the food, asleep
    jar(d, 150, 218, 90, 112, (90, 110, 90), (70, 80, 70))
    eyes(d, 195, 270, 16, r=6, closed=True)
    container(d, 300, 240, 110, 90, (150, 90, 70), (120, 70, 55))
    eyes(d, 355, 285, 18, r=6, closed=True)
    jar(d, 640, 210, 80, 120, (120, 100, 140), (90, 75, 110))
    eyes(d, 680, 262, 14, r=6, closed=True)
    container(d, 760, 245, 100, 85, (70, 120, 110), (55, 95, 85))
    eyes(d, 810, 288, 16, r=6, closed=True)
    # the three beats
    draw_meeting(d, 430, 470)
    draw_milk(d, img, 830, 460)
    draw_cake(d, 480, 840)
    draw_eggs(d, 760, 840)
    return img.convert("RGB")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img = draw_image()
    if img.size != (1024, 1024):
        print(f"bad size: {img.size}", file=sys.stderr)
        return 1
    img.save(out_path, optimize=True)
    size = os.path.getsize(out_path)
    if size > MAX_BYTES:
        print(f"entry.png too big: {size} bytes", file=sys.stderr)
        return 1
    digest = hashlib.sha256(open(out_path, "rb").read()).hexdigest()
    print(f"wrote {out_path} 1024x1024 {size} bytes sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
