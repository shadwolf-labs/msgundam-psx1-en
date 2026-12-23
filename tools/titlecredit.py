"""Title screen credit line "Translation by shadwolf-labs" (CLAUDE.md), painted into the title background.

The title background (brushed metal + logo) is one 8-bit picture inside TITLE.EXE: 256x240 pixels at file offset
0x4EA6C (VRAM 640,0, 128 halfwords wide), its 256-colour palette at 0x4E86C (VRAM 0,480). The game stretches it to
320 pixels wide, so the line is drawn at screen size, narrowed to 4/5, blended over the metal and matched to the
picture's own colours. It sits one line below the copyright (screen y 197 and 209), centred. No code is changed.

  python -X utf8 tools/titlecredit.py            -> captures/title_credit.png (preview as the game shows it)
"""
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

CREDIT = 'Translation by shadwolf-labs'
PIX, PAL = 0x4EA6C, 0x4E86C
W, H = 256, 240
SCREEN_W = 320
Y = 220                      # top of the line on screen (copyright lines at 197 and 209, 7 pixels tall)
INK = (24, 40, 48)           # the copyright's dark slate
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'DejaVuSans-Bold.ttf')
SIZE = 9


def rgb(v):
    return ((v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3)


def patch(exe):
    d = bytearray(exe)
    pal = [rgb(c) for c in struct.unpack_from('<256H', d, PAL)]
    used = sorted(set(d[PIX:PIX + W * H]) - {0})          # colour 0 is see-through on the PlayStation
    # coverage mask at screen width, narrowed to picture width
    f = ImageFont.truetype(FONT, SIZE)
    m = Image.new('L', (SCREEN_W * 4, 16 * 4))
    dr = ImageDraw.Draw(m)
    f4 = ImageFont.truetype(FONT, SIZE * 4)
    tw = dr.textlength(CREDIT, font=f4)
    dr.text(((SCREEN_W * 4 - tw) / 2, 0), CREDIT, font=f4, fill=255)
    m = m.resize((W, 16), Image.BOX)
    cache = {}
    for y in range(16):
        for x in range(W):
            a = m.getpixel((x, y)) / 255.0
            if a < 0.06:
                continue
            o = PIX + (Y + y) * W + x
            base = pal[d[o]]
            c = tuple(round(base[i] * (1 - a) + INK[i] * a) for i in range(3))
            if c not in cache:
                cache[c] = min(used, key=lambda k: sum((pal[k][i] - c[i]) ** 2 for i in range(3)))
            d[o] = cache[c]
    return bytes(d)


def preview(exe, out):
    pal = [rgb(c) for c in struct.unpack_from('<256H', exe, PAL)]
    im = Image.frombytes('P', (W, H), exe[PIX:PIX + W * H])
    im.putpalette([v for c in pal for v in c])
    im = im.convert('RGB').resize((SCREEN_W, H), Image.NEAREST)
    im.save(out)
    im.crop((40, 185, 280, 235)).resize((240 * 4, 50 * 4), Image.NEAREST).save(out.replace('.png', '_zoom.png'))


if __name__ == '__main__':
    exe = open(os.path.join(paths.DISCDIR, 'EXE', 'TITLE.EXE'), 'rb').read()
    preview(patch(exe), os.path.join(paths.ROOT, 'captures', 'title_credit.png'))
