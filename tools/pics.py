"""English versions of the game's text pictures (8-bit TIMs in DATA.DAT type 1; same size, same palette).

  python -X utf8 tools/pics.py preview OUTDIR      -> before/after PNGs of every picture we change
  build() -> {(1, id): bytes}                       (used by tools/insert.py)

Fonts (open licences, tools/fonts): DejaVu Serif Bold for the episode cards (the originals use a bold Mincho).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datadat
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
SERIF = os.path.join(FONTS, 'DejaVuSerif-Bold.ttf')
SANS = os.path.join(FONTS, 'DejaVuSans-Bold.ttf')
COND = os.path.join(FONTS, 'CabinCondensed-Bold.ttf')

# 645-655: 第N話 <title> cards, 320x160
EPISODES = [
    ('EPISODE 0', 'No Days Off'),                  # 月月火水木金金 (navy song: a week without weekends)
    ('EPISODE 1', 'SV2, Division 2'),              # 特車二課第２小隊
    ('EPISODE 2', 'Protect the Supply Line!'),     # 補給線を守れ!
    ('EPISODE 3', 'The Strongest Legend'),         # 最強伝説
    ('EPISODE 4', 'Downtown Rhapsody'),            # 下町狂奏曲
    ('EPISODE 5', 'Midnight Rendezvous'),          # 深夜のランデブー
    ('EPISODE 6', 'Labor Carnival'),               # レイバー・カーニバル
    ('EPISODE 7', 'Death Match on the Bridge'),    # 橋上の死闘
    ('EPISODE 8', 'Shoot into the Dark!'),         # 闇に向かって撃て!
    ('EPISODE 9', 'Labyrinth of Babylon'),         # バビロンの迷宮
    ('FINAL EPISODE', 'Farewell, SV2'),            # 最終話 さよなら特車二課
]


def rgb(v):
    return ((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)


class Tim8:
    """A 4-bit or 8-bit TIM file (flags 8 / 9) from DATA.DAT; pixels as palette indices."""

    def __init__(self, data):
        self.data = bytearray(data)
        fl = struct.unpack_from('<I', data, 4)[0]
        assert fl in (8, 9)
        self.bits = 4 if fl == 8 else 8
        cl, cx, cy, cw, ch = struct.unpack_from('<IHHHH', data, 8)
        self.pal = list(struct.unpack_from('<%dH' % cw, data, 20))
        p = 8 + cl
        il, x, y, w, h = struct.unpack_from('<IHHHH', data, p)
        self.pix_off = p + 12
        self.w, self.h = w * (4 if self.bits == 4 else 2), h

    def indices(self):
        d = self.data[self.pix_off:self.pix_off + self.w * self.h * self.bits // 8]
        if self.bits == 8:
            return list(d)
        return [d[k // 2] >> (4 * (k & 1)) & 15 for k in range(self.w * self.h)]

    def image(self):
        im = Image.new('RGB', (self.w, self.h))
        cols = [rgb(v) for v in self.pal]
        im.putdata([cols[c] for c in self.indices()])
        return im

    def put(self, im, keep=None):
        """Map an RGB image onto the palette (nearest colour, black = an index already used for black)."""
        cols = [rgb(v) for v in self.pal]
        used = sorted(set(self.indices()))
        cache = {}
        out = bytearray()
        for c in (im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata()):
            k = cache.get(c)
            if k is None:
                k = min(used, key=lambda j: sum((cols[j][n] - c[n]) ** 2 for n in range(3)))
                cache[c] = k
            out.append(k)
        if self.bits == 4:
            out = bytearray(out[k] | out[k + 1] << 4 for k in range(0, len(out), 2))
        self.data[self.pix_off:self.pix_off + len(out)] = out
        return bytes(self.data)


def outlined(draw, xy, text, font, fill, outline, width=1):
    x, y = xy
    for dx in range(-width, width + 1):
        for dy in range(-width, width + 1):
            if dx or dy:
                draw.text((x + dx, y + dy), text, font=font, fill=outline)
    draw.text((x, y), text, font=font, fill=fill)


def episode_card(orig, label, title):
    """orig: the original card image (RGB). Text pale blue on black, dark outline, as the original."""
    W, H = orig.size
    im = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    fill = (168, 200, 208)
    edge = (24, 40, 48)
    f1 = ImageFont.truetype(SANS, 12)
    outlined(d, (28, 57), label, f1, fill, edge)
    size = 26
    while True:
        f2 = ImageFont.truetype(SERIF, size)
        if d.textlength(title, font=f2) <= W - 50 or size <= 12:
            break
        size -= 1
    top, bottom = f2.getbbox('Ag')[1], f2.getbbox('Ag')[3]
    outlined(d, (26, 108 - (top + bottom) // 2), title, f2, fill, edge)
    return im


def erase(im, box, test):
    """Remove text pixels (test(rgb) True) inside box: each takes the colour of the nearest non-text pixel on
    its row (backgrounds here are rings / flat colours, so a row fill is invisible)."""
    px = im.load()
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        row = [px[x, y] for x in range(x0, x1)]
        bad = [test(c) for c in row]
        for i in range(len(row)):
            if bad[i]:
                for d in range(1, len(row)):
                    for j in (i - d, i + d):
                        if 0 <= j < len(row) and not bad[j]:
                            px[x0 + i, y] = row[j]
                            break
                    else:
                        continue
                    break


def greyish(c, lo=12):
    """text pixels: bright-ish and not coloured (the rings are green / blue)"""
    return max(c) >= lo and max(c) - min(c) < 24


def centred(d, cx, y, text, font, fill, outline=None, width=1):
    w = d.textlength(text, font=font)
    if outline:
        outlined(d, (cx - w / 2, y), text, font, fill, outline, width)
    else:
        d.text((cx - w / 2, y), text, font=font, fill=fill)


def disclaimer(orig):
    """476: three white lines on flat blue (640x480)."""
    im = orig.copy()
    bg = orig.getpixel((5, 5))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 140, 639, 330), fill=bg)
    f = ImageFont.truetype(SERIF, 25)
    lines = ['All characters and organizations',
             'appearing in this work are fictional and',
             'unrelated to any real people or groups.']
    for k, t in enumerate(lines):
        d.text((48, 162 + 60 * k), t, font=f, fill=(255, 255, 255))
    return im


def text_card(orig):
    """478: 無も無かりき無から・・・ white on black (320x160)."""
    im = Image.new('RGB', orig.size, (0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SERIF, 12)
    centred(d, 160, 71, 'Out of a void where nothing was...', f, (240, 240, 240))
    return im


def save_prompt(orig):
    """45: save question over the L.O.S rings (320x158)."""
    im = orig.copy()
    def text(c):                                    # anything but the green / blue rings and black
        return max(c) >= 8 and not (c[1] > c[0] + 24 or c[2] > c[0] + 24)
    erase(im, (32, 49, 288, 71), text)              # question
    erase(im, (98, 79, 136, 103), text)            # はい
    erase(im, (180, 79, 232, 103), text)            # いいえ
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SANS, 10)
    centred(d, 160, 56, 'Save your progress so far?', f, (240, 240, 240), (0, 0, 0))
    centred(d, 115, 85, 'Yes', f, (240, 240, 240), (0, 0, 0))
    centred(d, 205, 85, 'No', f, (240, 240, 240), (0, 0, 0))
    return im


def library_window(orig):
    """487: the 特科車両二課 データ ライブラリ window (box at x 84-180, y 38-64)."""
    im = orig.copy()
    px = im.load()
    # the text is drawn in the window's light green: refill the text box with the box colour
    box = (88, 41, 178, 58)
    from collections import Counter
    bg = Counter(px[x, y] for x in range(box[0], box[2]) for y in range(box[1], box[3])).most_common(1)[0][0]
    ink = max((px[x, y] for x in range(box[0], box[2]) for y in range(box[1], box[3])), key=lambda c: c[1])
    d = ImageDraw.Draw(im)
    d.rectangle(box, fill=bg)
    f = ImageFont.truetype(SANS, 8)
    centred(d, 133, 41, 'SV2', f, ink)
    centred(d, 133, 50, 'DATA LIBRARY', f, ink)
    return im


def fit_text(im, box, text, fontfile, ink, bg, max_size=40):
    """Fill box with bg and write text as large as fits: horizontal lines, or one rotated column-reading line
    group (top to bottom) when the box is tall and narrow and that gives larger letters."""
    x0, y0, x1, y1 = box
    W, H = x1 - x0 + 1, y1 - y0 + 1
    d = ImageDraw.Draw(im)
    d.rectangle(box, fill=tuple(bg))
    lines = text.split('\n')
    best = None
    for rot in (False, True):
        bw, bh = (H, W) if rot else (W, H)
        for cand in ([lines, [' '.join(lines)]] if rot else [lines]):
            for size in range(max_size, 5, -1):
                f = ImageFont.truetype(fontfile, size)
                lh = int(size * 1.05)
                tw = max(d.textlength(t, font=f) for t in cand)
                if tw <= bw - 2 and lh * len(cand) <= bh - 1:
                    if not best or size > best[0] * (1.15 if rot and not best[1] else 1):
                        best = (size, rot, cand)
                    break
    if best is None:
        print('  too small for', repr(text), box)
        rot = H > W
        best = (6, rot, [' '.join(lines)] if rot else lines)
    size, rot, cand = best
    f = ImageFont.truetype(fontfile, size)
    lh = int(size * 1.05)
    bw, bh = (H, W) if rot else (W, H)
    layer = Image.new('RGBA', (bw, bh), tuple(bg) + (255,))
    ld = ImageDraw.Draw(layer)
    top = (bh - lh * len(cand)) // 2 - f.getbbox('A')[1] // 2
    for k, t in enumerate(cand):
        ld.text(((bw - ld.textlength(t, font=f)) / 2, top + k * lh), t, font=f, fill=tuple(ink))
    if rot:
        layer = layer.rotate(-90, expand=True)
    im.paste(layer.convert('RGB'), (x0, y0))


def text_page(orig, elems):
    im = orig.copy()
    for e in elems:
        font = {'big': SANS, 'mid': SERIF, 'small': SANS}[e['size']]
        fit_text(im, e['box'], e['en'], font, e['ink'], e['bg'], 40 if e['size'] == 'big' else 22)
    return im


SINGLE = {476: disclaimer, 478: text_card, 45: save_prompt, 487: library_window}


TITLE_STRIPS = (1, 2, 3)      # type-2 VRAM blocks: 64 halfwords x 224 at x 320, 384, 448 (8-bit, 320 px in all)
TITLE_PAL = (9, 2)            # type-2 9 = three 256-colour palettes (VRAM y 509-511); the title uses the third
CREDIT = 'Translation by shadwolf-labs'


def title_credit(arc):
    """Title background (8-bit 320x224 in three strips) + our credit line between the emblem and the copyright."""
    strips = [bytearray(arc.get(2, i, exact=True)[:64 * 2 * 224]) for i in TITLE_STRIPS]
    pb = arc.get(2, TITLE_PAL[0], exact=True)
    pal = [rgb(struct.unpack_from('<H', pb, 512 * TITLE_PAL[1] + 2 * k)[0]) for k in range(256)]
    W, H = 320, 224
    idx = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            s_, xx = divmod(x, 128)
            idx[y][x] = strips[s_][y * 128 + xx]
    im = Image.new('RGB', (W, H))
    im.putdata([pal[idx[y][x]] for y in range(H) for x in range(W)])
    from collections import Counter
    reds = Counter(idx[y][x] for y in range(196, 212) for x in range(40, 280))
    ink = max((k for k, _ in reds.most_common(40)), key=lambda k: pal[k][0] - pal[k][1])   # copyright red
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SANS, 9)
    w = d.textlength(CREDIT, font=f)
    x0, y0 = round((W - w) / 2), 182
    outlined(d, (x0, y0), CREDIT, f, pal[ink], (0, 0, 0))
    used = sorted(set(i for row in idx for i in row))
    def near(c):
        return min(used, key=lambda k: (pal[k][0] - c[0]) ** 2 + (pal[k][1] - c[1]) ** 2 + (pal[k][2] - c[2]) ** 2)
    px = im.load()
    cache = {}
    for y in range(y0 - 2, y0 + 14):
        for x in range(W):
            c = px[x, y]
            if c != pal[idx[y][x]]:
                if c not in cache:
                    cache[c] = near(c)
                s_, xx = divmod(x, 128)
                strips[s_][y * 128 + xx] = cache[c]
    out = {}
    for n, i in enumerate(TITLE_STRIPS):
        orig = arc.get(2, i, exact=True)
        out[(2, i)] = bytes(strips[n]) + orig[len(strips[n]):]
    return out, im


RESULTS = range(96, 106)      # type-2 VRAM blocks: 16-bit 320x500 at (640, 0), strips 64 wide (0-255, 256-499)
RESULT_ROWS = [((5, 200, 165, 234), 'C', 'ollateral Damage'), ((5, 240, 165, 274), 'R', 'epair Costs'),
               ((5, 280, 165, 314), 'A', 'ccuracy')]
BAR = {(144, 176, 160), (176, 176, 168), (48, 176, 136)}


def results_screen(arc):
    """Stage results screen (16-bit, semi-transparency bit on): English labels."""
    def rec(i):
        return struct.unpack_from('<6H', arc.data, 0xA74 + 12 * (i - 1))
    raw = {i: bytearray(arc.get(2, i, exact=True)) for i in RESULTS}
    W, H = 320, 500
    im = Image.new('RGB', (W, H), (255, 0, 255))
    px = im.load()
    where = {}
    for i in RESULTS:
        x0, y0, w, h = rec(i)[2:]
        for y in range(h):
            for x in range(w):
                c = struct.unpack_from('<H', raw[i], (y * w + x) * 2)[0]
                px[x0 - 640 + x, y0 + y] = rgb(c)
                where[(x0 - 640 + x, y0 + y)] = (i, (y * w + x) * 2)
    before = im.copy()
    bg = (240, 168, 120)
    d = ImageDraw.Draw(im)
    # 総合評価 -> Overall Rating
    d.rectangle((24, 144, 140, 174), fill=bg)
    f = ImageFont.truetype(SERIF, 14)
    outlined(d, (28, 150), 'Overall Rating', f, (24, 224, 0), (24, 32, 8))
    big = ImageFont.truetype(SERIF, 27)
    small = ImageFont.truetype(SANS, 13)
    for (x0, y0, x1, y1), ini, rest in RESULT_ROWS:
        d.rectangle((x0, y0, x1, y1), fill=bg)
        for y in range(y1 + 1, y1 + 5):            # the initials' shadows reach into the bar's top rows
            for x in range(x0, 60):
                if px[x, y] not in BAR:
                    px[x, y] = bg
        ix = x0 + 8 + 8 * RESULT_ROWS.index(((x0, y0, x1, y1), ini, rest))
        d.text((ix + 2, y0 + 5), ini, font=big, fill=(176, 176, 168))
        outlined(d, (ix, y0 + 3), ini, big, (40, 96, 8), (24, 32, 8))
        w = d.textlength(ini, font=big)
        outlined(d, (ix + w + 1, y0 + 14), rest, small, (248, 248, 248), (40, 120, 200))
    # 警視庁 -> Metropolitan Police
    d.rectangle((248, 376, 312, 410), fill=(248, 248, 248))
    f = ImageFont.truetype(SANS, 9)
    centred(d, 281, 380, 'Metropolitan', f, (40, 120, 200))
    centred(d, 281, 392, 'Police Dept.', f, (40, 120, 200))
    after = im.load()
    bpx = before.load()
    for y in range(H):
        for x in range(W):
            c = after[x, y]
            if c != bpx[x, y] and (x, y) in where:
                i, o = where[(x, y)]
                v = (c[0] >> 3) | (c[1] >> 3) << 5 | (c[2] >> 3) << 10 | 0x8000
                struct.pack_into('<H', raw[i], o, v)
    out = {(2, i): bytes(raw[i]) for i in RESULTS if raw[i] != arc.get(2, i, exact=True)}
    return out, before, im


STAMP_SHEET, DAMAGE_SHEET = 294, 295     # 4-bit 256-wide sheets at VRAM (640, 0) / (704, 0)
# stamp pieces (GRP_STG sprite table 0x43784: u, v, 80 x 32); the game shows one or two side by side
STAMPS = [((0, 88), 'MISSION'), ((80, 88), 'START'), ((160, 88), 'COMPLETE'), ((0, 120), 'SUBDUED'),
          ((80, 120), 'SECURED'), ((160, 120), 'PASSED'), ((128, 184), 'FAILED')]
DAMAGE = ((112, 144, 128, 20), 'COLLATERAL DAMAGE')   # 周辺被害総額 (sprite 0x438D0, palette in 296)


def _sheet(arc, i):
    d = arc.get(2, i, exact=True)
    w = 256
    return [[(d[(y * w + x) // 2] >> (4 * (x & 1))) & 15 for x in range(w)] for y in range(len(d) // 128)], d


def _unsheet(a, orig):
    out = bytearray(orig)
    for y, row in enumerate(a):
        for x in range(0, 256, 2):
            out[(y * 256 + x) // 2] = row[x] | row[x + 1] << 4
    return bytes(out)


def _mask(text, w, h, fontfile, max_size=40, scale=4):
    """Text fitted into w x h (1-bit mask rows), condensed horizontally if needed."""
    for size in range(max_size, 6, -1):
        f = ImageFont.truetype(fontfile, size * scale)
        x0, y0, x1, y1 = f.getbbox(text)
        th = (y1 - y0) / scale
        if th <= h:
            break
    tw = (x1 - x0) / scale
    sx = min(1.0, w / tw)
    big = Image.new('L', (x1 - x0 + 2 * scale, y1 - y0 + 2 * scale), 0)
    ImageDraw.Draw(big).text((scale - x0, scale - y0), text, font=f, fill=255)
    W = max(1, round(big.width / scale * sx))
    H = max(1, round(big.height / scale))
    m = big.resize((W, H), Image.BOX)
    return [[m.getpixel((x, y)) > 110 for x in range(W)] for y in range(H)]


def stamps(arc):
    """Mission stamps (294) and the 'collateral damage' caption (295) in English."""
    out = {}
    a, orig = _sheet(arc, STAMP_SHEET)
    stamps_ = list(STAMPS)
    if os.environ.get('PAT_STAMPTEST'):    # TEST ONLY: words i,j drawn in the MISSION / START cells
        i, j = (int(x) for x in os.environ['PAT_STAMPTEST'].split(','))
        stamps_[0] = (STAMPS[0][0], STAMPS[i][1])
        stamps_[1] = (STAMPS[1][0], STAMPS[j][1])
    for (u, v), word in stamps_:
        for y in range(v, v + 32):
            for x in range(u, u + 80):
                a[y][x] = 0
        m = _mask(word, 68, 26, COND)        # 6 px clear each side: two cells sit side by side
        mh, mw = len(m), len(m[0])
        ox, oy = u + (80 - mw) // 2, v + (32 - mh) // 2
        for y in range(mh):                 # shadow (colour 2) one pixel right and down, then the letters (1)
            for x in range(mw):
                if m[y][x] and ox + x + 1 < u + 80 and oy + y + 1 < v + 32:
                    a[oy + y + 1][ox + x + 1] = 2
        for y in range(mh):
            for x in range(mw):
                if m[y][x]:
                    a[oy + y][ox + x] = 1
    out[(2, STAMP_SHEET)] = _unsheet(a, orig)
    b, orig = _sheet(arc, DAMAGE_SHEET)
    (u, v, w, h), text = DAMAGE
    for y in range(v, v + h):               # clear the caption (letters + their dark outline)
        for x in range(u, u + w):
            b[y][x] = 0
    m = _mask(text, w - 4, h - 6, COND)
    mh, mw = len(m), len(m[0])
    ox, oy = u + (w - mw) // 2, v + (h - mh) // 2
    for y in range(-1, mh + 1):             # dark outline (colour 9), then the letters
        for x in range(-1, mw + 1):
            if any(0 <= y + dy < mh and 0 <= x + dx < mw and m[y + dy][x + dx]
                   for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                b[oy + y][ox + x] = 9
    for y in range(mh):
        for x in range(mw):
            if m[y][x]:
                b[oy + y][ox + x] = 12 if y < mh // 2 else 1     # bright red top, darker below (as the kanji)
    out[(2, DAMAGE_SHEET)] = _unsheet(b, orig)
    return out


# briefing cards (type 2, 4-bit 256 wide, VRAM (896, 0)): the place caption is one 294-px banner stored as two
# 147-px strips (y 168-199 x 0-146 and y 200-231 x 13-159), either strip first; the game joins them.
CAPTIONS = {308: 'SV2 BUILDING', 318: 'YOKOHAMA BAY BRIDGE', 328: 'SHANGHAI-TEI RESTAURANT',
            338: 'AKIHABARA ELECTRIC TOWN', 348: 'SHITAYA RESIDENTIAL AREA', 358: 'AKIHABARA ELECTRIC TOWN',
            368: 'SHITAYA RESIDENTIAL AREA', 378: 'YOKOHAMA BAY BRIDGE', 388: 'TRANS-TOKYO BAY TUNNEL',
            398: 'TRANS-TOKYO BAY TUNNEL', 408: 'TRANS-TOKYO BAY TUNNEL', 418: 'TRANS-TOKYO BAY TUNNEL',
            428: 'SV2 BUILDING'}
CAP_A, CAP_B = (168, 0), (200, 13)        # (top, usual left) of the two strips; each 147 x 32


def captions(arc):
    from collections import Counter
    out = {}
    sheets = makers(arc, {})
    for i in sorted(set(CAPTIONS) | set(sheets)):
        a, orig = sheets.get(i) or _sheet(arc, i)
        if i not in CAPTIONS:
            out[(2, i)] = _unsheet(a, orig)
            continue
        text = CAPTIONS[i]
        strips = []
        for top, _ in (CAP_A, CAP_B):
            bg0 = Counter(a[y][x] for y in range(top, top + 32) for x in range(13, 147)).most_common(1)[0][0]
            ink0 = Counter(a[y][x] for y in range(top, top + 32) for x in range(13, 147)).most_common(2)[1][0]
            inkr = sum(a[y][x] == ink0 for y in range(top + 2, top + 30) for x in range(147, 160))
            edge = sum(a[y][x] == bg0 for y in range(top + 2, top + 30) for x in range(0, 13))
            # strip at x 0-146 or x 13-159: old letters right of x 146 settle it, else the left edge colour
            left = 13 if inkr > 4 else (0 if edge > 13 * 28 // 2 else 13)
            px = [a[y][x] for y in range(top, top + 32) for x in range(left, left + 147)]
            (bg, _), (ink, _) = Counter(px).most_common(2)
            cols = [x for x in range(147) if any(a[y][left + x] != bg for y in range(top + 2, top + 30))]
            strips.append((top, left, bg, ink, cols[0] if cols else 147))
        # the first strip is the one with the wider empty margin on the left
        first, second = sorted(strips, key=lambda s: -s[4])
        bg, ink = first[2], first[3]
        m = _mask(text, 280, 18, SERIF)
        mh, mw = len(m), len(m[0])
        ox, oy = (294 - mw) // 2, (32 - mh) // 2
        for k, (top, left, _, _, _) in enumerate((first, second)):
            for y in range(32):
                for x in range(147):
                    gx = k * 147 + x - ox
                    on = 0 <= y - oy < mh and 0 <= gx < mw and m[y - oy][gx]
                    a[top + y][left + x] = ink if on else bg
        out[(2, i)] = _unsheet(a, orig)
    # the last stage's cards are separate short copies of a card's top rows (entries 438-454): give the copies of
    # Japanese-maker cards the same rows (row for row, only where the copy still equals the original card)
    for i, card in CARD_COPIES.items():
        d = bytearray(arc.get(2, i, exact=True))
        o = arc.get(2, card, exact=True)
        n = out[(2, card)]
        changed = 0
        for r in range(len(d) // 128):
            row = slice(r * 128, r * 128 + 128)
            if d[row] == o[row] and n[row] != o[row]:
                d[row] = n[row]
                changed += 1
        assert changed, 'card copy %d: no rows matched card %d' % (i, card)
        out[(2, i)] = bytes(d)
    return out


CARD_COPIES = {445: 328, 454: 428}             # short copies used by the last stage (ASV-99 BOXER, AV-98 INGRAM)


# maker line at the top of the briefing cards ("篠原 AV-98T"): the other cards spell the maker in English in the
# same slanted wide capitals ("SEUSA TYPE-M5"), so these get the full maker name the same way.
MAKERS = {308: 'SHINOHARA AV-98T', 318: 'HISHII HL-96', 328: 'SHINOHARA ASV-99', 338: 'HISHII HL-98',
          348: 'HISHII HL-96', 368: 'SHINOHARA ASV-99', 428: 'SHINOHARA AV-98'}
MAKER_RIGHT = 246                              # the English header lines on the other cards end by x ~241


def slanted_caps(text, cap=9, width=None, slope=0.5, stretch=1.6, S=8):
    """Grey levels (0-255, cap rows high) of text in wide slanted capitals like the card headers."""
    f = ImageFont.truetype(SANS, 40 * S)
    _, y0, _, _ = f.getbbox('H')
    big = Image.new('L', (int(f.getlength(text) * 1.2) + 80 * S, 80 * S), 0)
    d = ImageDraw.Draw(big)
    x = 4 * S
    for c in text:
        d.text((x, 4 * S - y0), c, font=f, fill=255)
        x += f.getlength(c) * 1.15
    big = big.crop(big.getbbox())
    w = big.width * cap / big.height * stretch
    if width:
        w = min(w, width - slope * cap)
    big = big.resize((max(1, round(w)) * S, cap * S), Image.LANCZOS)
    sh = int(slope * cap * S) + S
    big = big.transform((big.width + sh, big.height), Image.AFFINE, (1, slope, -slope * cap * S, 0, 1, 0),
                        Image.BICUBIC)
    big = big.resize((big.width // S, cap), Image.BOX)
    return [[big.getpixel((x, y)) for x in range(big.width)] for y in range(cap)]


def makers(arc, sheets):
    from collections import Counter
    for i, text in MAKERS.items():
        a, orig = sheets.get(i) or _sheet(arc, i)
        ink = lambda y, x: a[y][x] != 0
        # in rows 18-33 the emblem comes first from the left, then a gap of 2+ empty columns, then the text
        cols = [x for x in range(256) if any(ink(y, x) for y in range(18, 34))]
        x0 = next(b for a_, b in zip(cols, cols[1:]) if b - a_ > 2)
        rows = [y for y in range(14, 40) if any(ink(y, x) for x in range(x0, 256))]
        top = rows[0]
        bot = top
        while bot + 1 in rows:
            bot += 1                                # the line's rows; the big name below starts after a gap
        cnt = Counter(a[y][x] for y in range(top, bot + 1) for x in range(x0, 256) if a[y][x])
        (main, _), (mid, _) = cnt.most_common(2)
        mrows = [y for y in range(top, bot + 1) if sum(a[y][x] == main for x in range(x0, 256)) > 6]
        for y in range(top, bot + 1):
            for x in range(x0, 256):
                a[y][x] = 0
        g = slanted_caps(text, width=MAKER_RIGHT - x0)
        for y, row in enumerate(g):
            for x, v in enumerate(row):
                if x0 + x < 256 and v > 60:
                    a[mrows[0] + y][x0 + x] = main if v > 150 else mid
        sheets[i] = (a, orig)
    return sheets


def build(log=print):
    arc = datadat.Archive()
    out = {}
    out.update(title_credit(arc)[0])
    out.update(results_screen(arc)[0])
    out.update(stamps(arc))
    out.update(captions(arc))
    for n, (label, title) in enumerate(EPISODES):
        t = Tim8(arc.get(1, 645 + n, exact=True))
        out[(1, 645 + n)] = t.put(episode_card(t.image(), label, title))
    import json
    pages = json.load(open(os.path.join(os.path.dirname(FONTS), '..', 'script', 'pictures', 'newspapers.json'),
                           encoding='utf-8'))
    for i, elems in pages.items():
        t = Tim8(arc.get(1, int(i), exact=True))
        out[(1, int(i))] = t.put(text_page(t.image(), elems))
    for i, fn in SINGLE.items():
        t = Tim8(arc.get(1, i, exact=True))
        out[(1, i)] = t.put(fn(t.image()))
    log(f'pictures: {len(out)} redrawn')
    return out


def preview(outdir):
    os.makedirs(outdir, exist_ok=True)
    arc = datadat.Archive()
    title_credit(arc)[1].resize((640, 448), Image.NEAREST).save(os.path.join(outdir, 'title.png'))
    _, a, b = results_screen(arc)
    s = Image.new('RGB', (644, 500)); s.paste(a, (0, 0)); s.paste(b, (324, 0))
    s.resize((1288, 1000), Image.NEAREST).save(os.path.join(outdir, 'results.png'))
    for (t, i), data in build().items():
        if t == 2:
            continue
        a = Tim8(arc.get(t, i, exact=True)).image()
        b = Tim8(data).image()
        s = Image.new('RGB', (a.width, a.height * 2 + 4), (255, 0, 255))
        s.paste(a, (0, 0)); s.paste(b, (0, a.height + 4))
        s.resize((s.width * 2, s.height * 2), Image.NEAREST).save(os.path.join(outdir, '%d.png' % i))


if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        preview(sys.argv[2])
