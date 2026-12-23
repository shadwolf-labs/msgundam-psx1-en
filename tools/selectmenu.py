"""Stage-select menu (SELECT.EXE): the stage names (white kanji pairs) in English.

The names come from a 4-bit sheet SELECT.EXE uploads to VRAM (960,0), 64 halfwords x 40 rows, from 0x80060938
(palette 0x80060918, VRAM 0,481: 1 = white, 15 = dark grey shadow). Each name is drawn as two 18x16 quads
(a table at 0x800606CC, 12 bytes per quad: u, v, x, y, w, h; stage k uses quads 4k+6 and 4k+7, x 16 and 64).
Here every name gets a 96x16 slot; its two quads show the left and right 48 pixels, so the right quad starts at
x 16+48 = 64, where the second kanji was. The kanji are erased; the sheet grows to 88 rows (4 names in the old
kanji rows, 6 in new rows 40-87) and is kept in our resident block (moviesubs SELTEX), so SELECT.EXE only gets
its table and the upload's source address and height changed (same size).

    python -X utf8 tools/selectmenu.py      -> captures/select_sheet.png (preview of the sheet, 4x)
"""
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

BASE = 0x8001F800                     # SELECT.EXE: file offset = address - BASE
SHEET, ROWS, NEWROWS = 0x80060938, 40, 88
TABLE = 0x800606CC
UPLOAD_H = 0x8002A4B4                 # ori v0, zero, 0x28 (rect height)
UPLOAD_SRC = 0x8002A4C4               # lui a1, 0x8006 ; addiu a1, a1, 0x938
NAMES = ['ACTIVATION', 'ARCHENEMY', 'MENACE', 'PURSUIT', 'STRUGGLE', 'ASSAULT', 'PURSUIT', 'TERROR',
         'CONSPIRACY', 'AWAKENING', 'ESCAPE']          # stages 1-11 as the menu lists them (script/titles.tsv)
SLOT_W, HALF = 96, 48
SLOTS = [(0, 0), (96, 0), (0, 16), (96, 16), (0, 40), (96, 40), (0, 56), (96, 56), (0, 72), (96, 72)]
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'DejaVuSerif-Bold.ttf')
WHITE, SHADOW = 1, 15
EDGE = [(0.70, 1), (0.45, 13), (0.20, 11)]     # coverage -> palette index (white, 208 grey, 168 grey)


def exe():
    return open(os.path.join(paths.DISCDIR, 'EXE', 'SELECT.EXE'), 'rb').read()


def _font():
    for size in range(16, 8, -1):
        f = ImageFont.truetype(FONT, size * 4)
        if max(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(n, font=f) for n in NAMES) / 4 <= SLOT_W - 3:
            return f, size
    raise ValueError('names too wide')


def name_cells():
    """{name: 96x16 list of palette indices}"""
    f, size = _font()
    out = {}
    for n in dict.fromkeys(NAMES):
        m = Image.new('L', (SLOT_W * 4, 16 * 4))
        d = ImageDraw.Draw(m)
        top, bot = d.textbbox((0, 0), 'A', font=f)[1::2]
        d.text((0, (16 * 4 - (bot - top)) - top - 8), n, font=f, fill=255)
        m = m.resize((SLOT_W, 16), Image.BOX)
        cov = [[m.getpixel((x, y)) / 255 for x in range(SLOT_W)] for y in range(16)]
        cell = [[0] * SLOT_W for _ in range(16)]
        for y in range(16):
            for x in range(SLOT_W):
                for t, idx in EDGE:
                    if cov[y][x] >= t:
                        cell[y][x] = idx
                        break
        for y in range(15, 0, -1):             # shadow one pixel down-right, like the kanji
            for x in range(SLOT_W - 1, 0, -1):
                if cell[y][x] == 0 and cov[y - 1][x - 1] >= 0.45:
                    cell[y][x] = SHADOW
        out[n] = cell
    return out


def sheet():
    """The 88-row sheet (bytes, 128 per row) to keep resident."""
    e = exe()
    o = SHEET - BASE
    rows = [bytearray(e[o + 128 * y:o + 128 * y + 128]) for y in range(ROWS)]
    rows += [bytearray(128) for _ in range(NEWROWS - ROWS)]

    def put(u, v, i):
        b = rows[v][u // 2]
        rows[v][u // 2] = (b & 0xF0) | i if u % 2 == 0 else (b & 0x0F) | (i << 4)
    for v in range(32):                        # erase the kanji (rows 16-31 from u 200: cursor, STAGE label)
        for u in range(256 if v < 16 else 200):
            put(u, v, 0)
    cells = name_cells()
    for (u0, v0), n in zip(SLOTS, cells):
        for y in range(16):
            for x in range(SLOT_W):
                put(u0 + x, v0 + y, cells[n][y][x])
    return b''.join(bytes(r) for r in rows)


def slot_of(name):
    return SLOTS[list(dict.fromkeys(NAMES)).index(name)]


def patch(seltex):
    d = bytearray(exe())
    w = lambda a: struct.unpack_from('<I', d, a - BASE)[0]
    assert w(UPLOAD_H) == 0x34020028 and w(UPLOAD_SRC) == 0x3C058006 and w(UPLOAD_SRC + 4) == 0x24A50938
    struct.pack_into('<I', d, UPLOAD_H - BASE, 0x34020000 | NEWROWS)
    hi, lo = (seltex + 0x8000) >> 16, seltex & 0xFFFF
    struct.pack_into('<I', d, UPLOAD_SRC - BASE, 0x3C050000 | hi)
    struct.pack_into('<I', d, UPLOAD_SRC + 4 - BASE, 0x24A50000 | lo)
    for k, n in enumerate(NAMES):
        u, v = slot_of(n)
        for j, (du, x) in enumerate(((0, 16), (HALF, 16 + HALF))):
            a = TABLE + 12 * (4 * k + 6 + j) - BASE
            ou, ov, ox, oy, ow, oh = struct.unpack_from('<6h', d, a)
            assert (ox, oh) == ((16, 16) if j == 0 else (64, 16)) and ow in (17, 18), (k, j)
            struct.pack_into('<6h', d, a, u + du, v, x, oy, HALF, 16)
    return bytes(d)


def preview(out):
    s = sheet()
    pal = [(0, 0, 0)] + [(248, 248, 248)] + [(8 + 16 * i,) * 3 for i in range(13)] + [(80, 80, 80)]
    pal[13], pal[11] = (208, 208, 208), (168, 168, 168)
    im = Image.new('RGB', (256, NEWROWS), (40, 60, 90))
    px = im.load()
    for y in range(NEWROWS):
        for x in range(256):
            i = (s[128 * y + x // 2] >> (4 * (x % 2))) & 15
            if i:
                px[x, y] = pal[i]
    im.resize((1024, NEWROWS * 4), Image.NEAREST).save(out)


if __name__ == '__main__':
    print('font size', _font()[1])
    preview(os.path.join(paths.ROOT, 'captures', 'select_sheet.png'))
