"""English letters for the dialogue font: X11 misc-fixed 6x12 (public domain, tools/fonts/6x12.bdf).
Two letters share one 12x12 glyph cell of the game's font (pair codes), so a 240-px line holds 40 letters.

glyph(ch) -> 12 rows of 6-bit masks (bit 5 = leftmost pixel); pair(a, b) -> 12 rows of 12-bit masks.
"""
import os

BDF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', '6x12.bdf')
_cache = None


def _load():
    global _cache
    if _cache is not None:
        return _cache
    g = {}
    enc = None
    rows = None
    bbx = None
    for line in open(BDF, encoding='latin-1'):
        p = line.split()
        if not p:
            continue
        if p[0] == 'ENCODING':
            enc = int(p[1])
        elif p[0] == 'BBX':
            bbx = list(map(int, p[1:]))
        elif p[0] == 'BITMAP':
            rows = []
        elif p[0] == 'ENDCHAR':
            g[enc] = (bbx, rows)
            rows = None
        elif rows is not None:
            rows.append(p[0])
    _cache = g
    return g


def glyph(ch):
    """12 rows, each a 6-bit mask (bit 5 = x 0)."""
    g = _load()
    bbx, rows = g.get(ord(ch), g[ord('?')])
    w, h, xo, yo = bbx
    cell = [0] * 12
    top = 9 - (h + yo)          # ascent 10, moved up 1 row to sit like the Japanese glyphs
    for r, hx in enumerate(rows):
        y = top + r
        if not 0 <= y < 12:
            continue
        v = int(hx, 16)
        nbits = 4 * len(hx)
        for x in range(w):
            if v >> (nbits - 1 - x) & 1:
                px = x + xo
                if 0 <= px < 6:
                    cell[y] |= 1 << (5 - px)
    return cell


def pair(a, b):
    ga, gb = glyph(a), glyph(b)
    return [ga[y] << 6 | gb[y] for y in range(12)]
