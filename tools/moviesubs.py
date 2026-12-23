r"""Movie subtitles for Mobile Suit Gundam: narration/voices (script/movies.tsv) and the stage title cards burned into
the stage movies (script/titles.tsv). NOTES.md "Movie subtitles".

Every stage program (EXE/S01-S13.EXE) carries its own copy of Sony's movie player (tools/exefind.py finds it):
  NEXTVLC (once per frame) calls DecDCTvlc -> hooked: jal MOVFRAME (picks the card for movie MOVIEVAR, frame FRAMEVAR;
          when it changes, builds the packet chain: black box + letters as GPU rectangles, no video memory used).
  CALLBACK (MDEC done, interrupt) calls LoadImage(rect, slice) -> hooked: jal MOVSLICE (uploads the slice; after the
          last slice of a frame, draws our chain into that frame's buffer with DrawOTag).
FRAMEVAR = frame number from the stream's sector headers (so timing follows the movie at any CD speed);
movie frame = round(seconds * 15) + 1.

Where our block lives: 0x80010000-0x8001FFFF is never used by any program on this disc (checked: no code addresses
it; zero in RAM dumps of movies and stages). ONE shared block (code, fonts, every subtitle) is copied there at power-on
by PSX.EXE (the first program the console runs): PSX.EXE gets the block and a small copier in front of its image
(load address lowered), its entry point runs the copier and then the original start-up. The stage programs keep their
size; only their two calls are redirected into the block. The block tells the programs apart by the return address
(EXETAB: one record per program with its call sites, variables and library routines). Work space (packets, unpacked
text) follows the block, up to 0x80020000.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import exefind
import subrender as voicesubs
from mipsasm import assemble

SUBS = os.path.join(paths.ROOT, 'script', 'movies.tsv')
TITLES = os.path.join(paths.ROOT, 'script', 'titles.tsv')
FPS = 15
ORG = 0x80010000             # the shared block (copied here by PSX.EXE at power-on)
TOP = 0x80020000             # where every stage program's image starts
PSX_ENTRY = 0x801FF13C       # PSX.EXE's original entry point (start-up code)
PSX_ADDR = 0x801FF000
BOTTOM = 222                 # subtitle box bottom (320x240 movie; inside the TV-safe area)
TITLE_BOX = (40, 86, 240, 68)   # covers the kanji (x 102-218, y 98-139) with a margin for compression ripples
TITLE_TOP = 105              # top row of the title letters (font rows 0-25, capitals from row 2)
TITLE_LH = 30
STYLE_SUB, STYLE_TITLE = 0, 1

EMIT_OLD = '''    addiu t6, zero, 252
    bne s2, t6, EM_1
    lui t7, 0xfc00          # packet full (252 words): close it, start the next
    lui t8, 0x00ff
    ori t8, t8, 0xffff
    and t9, s0, t8
    or t7, t7, t9
    sw t7, 0(s1)
    move s1, s0
    addiu s0, s0, 4
    move s2, zero
EM_1:'''
EMIT_NEW = '''    nop
EM_1:                       # (24-bit movies: a flat list painted into the slices, no GPU packets)'''
END_OLD = '''    sll t0, s2, 24          # last packet: its length, end of list
    lui t1, 0x00ff
    ori t1, t1, 0xffff
    or t0, t0, t1
    sw t0, 0(s1)'''
END_NEW = '''    addiu t0, zero, -1      # end of the rectangle list
    sw t0, 0(s0)'''
RENDER_BUF = [('    addiu s0, s7, PKT-BASE  #', '    lw s0, PKTV-BASE(s7)\n    nop                     #'),
              ('    addiu t6, s7, PKTEND-BASE\n', '    lw t6, PKTEV-BASE(s7)\n    nop\n')]
RENDER = voicesubs.RENDER_ASM.replace(EMIT_OLD, EMIT_NEW).replace(END_OLD, END_NEW).replace('    addiu s6, s7, FONT-BASE\n',
                                      '    lw s6, FONTV-BASE(s7)\n    nop\n    addu s6, s6, s7\n')
assert EMIT_OLD in voicesubs.RENDER_ASM and END_OLD in voicesubs.RENDER_ASM
for _a, _b in RENDER_BUF:
    assert RENDER.count(_a) == 1, _a
    RENDER = RENDER.replace(_a, _b)

ASM = r"""
BASE:
MOVFRAME:                   # in place of DecDCTvlc(a0, a1), once per frame: keep a0, a1
    addiu sp, sp, -64
    sw ra, 16(sp)
    sw s0, 20(sp)
    sw s1, 24(sp)
    sw s2, 28(sp)
    sw s3, 32(sp)
    sw s4, 36(sp)
    sw s5, 40(sp)
    sw s6, 44(sp)
    sw s7, 48(sp)
    sw a0, 52(sp)
    sw a1, 56(sp)
    la s7, BASE
    addiu t0, s7, EXETAB-BASE   # which program called: its record
MF_E:
    lw t1, 0(t0)
    nop
    beq t1, ra, MF_EF
    nop
    b MF_E
    addiu t0, t0, 36
MF_EF:
    sw t0, CUR-BASE(s7)
    lw t1, 8(t0)
    lw t4, 12(t0)
    lw t2, 32(t0)
    lw t1, 0(t1)            # movie number in this program's table
    lw t4, 0(t4)            # frame number
    lw t5, LASTF-BASE(s7)
    sw t4, LASTF-BASE(s7)
    sltu t5, t4, t5
    beq t5, zero, MF_Q0     # frame number went down: a new movie, forget queued frames
    nop
    lw t5, QW-BASE(s7)
    nop
    sw t5, QR-BASE(s7)
    sw zero, SHOWP-BASE(s7)
MF_Q0:
    addu t2, t2, s7         # this program's movie list
MF_MOV:
    lw t5, 0(t2)
    addiu t9, zero, -1
    beq t5, t9, MF_NONE
    nop
    beq t5, t1, MF_FOUND
    nop
    b MF_MOV
    addiu t2, t2, 8
MF_FOUND:
    lw t1, 4(t2)            # its cards {start, end, text, style}
    ori t9, zero, 0xffff
    addu t1, t1, s7
MF_CARD:
    lhu t6, 0(t1)
    lhu t7, 2(t1)
    beq t6, t9, MF_NONE
    sltu t8, t4, t6
    bne t8, zero, MF_NONE
    sltu t8, t4, t7
    bne t8, zero, MF_SHOW
    nop
    b MF_CARD
    addiu t1, t1, 8
MF_SHOW:
    lhu s2, 4(t1)           # text offset
    lhu s3, 6(t1)           # style
    nop
    sll t0, s3, 16
    or t0, t0, s2           # card id
    lw t2, VARS-BASE(s7)
    nop
    beq t2, t0, MF_ON
    nop
    sw t0, VARS-BASE(s7)
    lw t0, LASTB-BASE(s7)   # build into the list buffer not in use
    la t1, PKT
    bne t0, t1, MF_BUF
    nop
    la t1, PKTB
MF_BUF:
    sw t1, PKTV-BASE(s7)
    addiu t0, t1, 0x3000-16
    sw t0, PKTEV-BASE(s7)
    bne s3, zero, MF_TITLE
    nop
    addiu t0, s7, FONT-BASE     # subtitle: normal font, box around the text above BOTTOM
    subu t0, t0, s7
    sw t0, FONTV-BASE(s7)
    addiu t0, zero, LH
    sw t0, LHV-BASE(s7)
    sh zero, BOXV+4-BASE(s7)
    b MF_REN
    nop
MF_TITLE:                   # title card: big font, fixed box over the burned-in kanji
    addiu t0, s7, FONTT-BASE
    subu t0, t0, s7
    sw t0, FONTV-BASE(s7)
    addiu t0, zero, TITLE_LH
    sw t0, LHV-BASE(s7)
    addiu t0, zero, TBX
    sh t0, BOXV-BASE(s7)
    addiu t0, zero, TBY
    sh t0, BOXV+2-BASE(s7)
    addiu t0, zero, TBW
    sh t0, BOXV+4-BASE(s7)
    addiu t0, zero, TBH
    sh t0, BOXV+6-BASE(s7)
    addiu t0, zero, TITLE_TOP
    sw t0, TOPV-BASE(s7)
MF_REN:
    bal RENDER
    addu a0, s7, s2
    lw t0, PKTV-BASE(s7)
    nop
    sw t0, LASTB-BASE(s7)
MF_ON:
    lw t0, LASTB-BASE(s7)
    b MF_PUSH
    nop
MF_NONE:
    move t0, zero           # (VARS kept: the list buffer still holds that card)
MF_PUSH:                    # queue this frame's list for the slice callback
    lw t1, QW-BASE(s7)
    nop
    andi t2, t1, 3
    sll t2, t2, 2
    addu t2, t2, s7
    sw t0, Q-BASE(t2)
    addiu t1, t1, 1
    sw t1, QW-BASE(s7)
MF_OUT:
    lw t9, CUR-BASE(s7)
    nop
    lw t9, 16(t9)           # the program's DecDCTvlc
    lw ra, 16(sp)
    lw s0, 20(sp)
    lw s1, 24(sp)
    lw s2, 28(sp)
    lw s3, 32(sp)
    lw s4, 36(sp)
    lw s5, 40(sp)
    lw s6, 44(sp)
    lw s7, 48(sp)
    lw a0, 52(sp)
    lw a1, 56(sp)
    jr t9
    addiu sp, sp, 64

MOVSLICE:                   # in place of LoadImage(a0 = rect, a1 = slice), in the MDEC callback.
                            # The movies are 24-bit: the slice (rect.w halfwords = w*2/3 pixels, 3 bytes each) is
                            # still in memory, so our rectangles are painted into it byte by byte before the upload.
    addiu sp, sp, -48
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw a1, 24(sp)
    sw s0, 32(sp)
    sw s1, 36(sp)
    sw s2, 40(sp)
    la t0, EXETAB           # which program called: its record
MS_E:
    lw t1, 4(t0)
    nop
    beq t1, ra, MS_EF
    nop
    b MS_E
    addiu t0, t0, 36
MS_EF:
    sw t0, 28(sp)
    la t8, BASE
    lh t0, 0(a0)
    nop
    bne t0, zero, MS_P      # first slice of a frame: take that frame's list from the queue
    nop
    lw t1, QR-BASE(t8)
    lw t2, QW-BASE(t8)
    nop
    beq t1, t2, MS_P        # (queue empty: keep the last list)
    subu t3, t2, t1
    sltiu t3, t3, 4
    bne t3, zero, MS_Q1
    nop
    addiu t1, t2, -1        # overflow: only the newest
MS_Q1:
    andi t3, t1, 3
    sll t3, t3, 2
    addu t3, t3, t8
    lw t3, Q-BASE(t3)
    addiu t1, t1, 1
    sw t1, QR-BASE(t8)
    sw t3, SHOWP-BASE(t8)
MS_P:
    lw t2, SHOWP-BASE(t8)
    nop
    beq t2, zero, MS_UP
    nop
    lh t0, 0(a0)            # slice x (halfwords) -> first pixel x0 = x * 2 / 3
    lh t1, 4(a0)            # width (halfwords)
    lh s2, 6(a0)            # rows
    addiu t9, zero, 3
    divu t0, t9
    mflo t0
    sll t0, t0, 1           # t0 = x0
    sll s1, t1, 1           # s1 = row stride in bytes
    divu t1, t9
    mflo t1
    sll t1, t1, 1
    addu t1, t0, t1         # t1 = x0 + slice width (pixels)
    addiu t2, t2, 4         # our rectangles {colour, y<<16|x, h<<16|w}, ended by -1
MS_R:
    lw t3, 0(t2)
    addiu t9, zero, -1
    beq t3, t9, MS_UP
    lw t4, 4(t2)
    lw t5, 8(t2)
    addiu t2, t2, 12
    sll t6, t4, 16
    sra t6, t6, 16          # x
    sra t7, t4, 16          # y
    andi t8, t5, 0xffff
    addu t8, t6, t8         # x end
    srl t9, t5, 16
    addu t9, t7, t9         # y end
    slt s0, t6, t0          # clip x to the slice
    beq s0, zero, MS_X1
    nop
    move t6, t0
MS_X1:
    slt s0, t1, t8
    beq s0, zero, MS_X2
    nop
    move t8, t1
MS_X2:
    slt s0, t6, t8
    beq s0, zero, MS_R
    nop
    bgez t7, MS_Y1          # clip y to the rows
    nop
    move t7, zero
MS_Y1:
    slt s0, s2, t9
    beq s0, zero, MS_Y2
    nop
    move t9, s2
MS_Y2:
    slt s0, t7, t9
    beq s0, zero, MS_R
    nop
    subu t6, t6, t0         # byte offset in a row: (x - x0) * 3; count (xend - x) * 3
    subu t8, t8, t0
    sll t4, t6, 1
    addu t6, t6, t4
    sll t4, t8, 1
    addu t8, t8, t4
    andi t3, t3, 0xff       # grey level (our colours have R = G = B)
    mult t7, s1
    mflo t4
    addu t4, t4, a1         # row start
MS_ROW:
    addu t5, t4, t6
    addu s0, t4, t8
MS_B:
    sb t3, 0(t5)
    addiu t5, t5, 1
    bne t5, s0, MS_B
    nop
    addiu t7, t7, 1
    bne t7, t9, MS_ROW
    addu t4, t4, s1
    b MS_R
    nop
MS_UP:
    lw t0, 28(sp)
    lw a0, 20(sp)
    lw t9, 20(t0)
    lw a1, 24(sp)
    jalr t9                 # LoadImage(rect, slice)
    nop
    lw ra, 16(sp)
    lw s0, 32(sp)
    lw s1, 36(sp)
    lw s2, 40(sp)
    jr ra
    addiu sp, sp, 48
""" + RENDER + r"""
    .align 2
VARS:
    .word -1                # card in the chain
BOTV:
    .word BOTPB             # bottom of the last line (RENDER)
ON:
    .word 0                 # 1: the chain holds the current card
FONTV:
    .word FONT-BASE         # font in use (offset from BASE)
CUR:
    .word 0                 # EXETAB record of the running program
LASTF:
    .word 0                 # last frame number seen
LASTB:
    .word 0                 # list buffer holding card VARS
PKTV:
    .word 0                 # RENDER: list buffer to build into, and its end
PKTEV:
    .word 0
QW:
    .word 0                 # queue of list pointers (0 = nothing), one per decoded frame
QR:
    .word 0
SHOWP:
    .word 0                 # list painted into the frame being shown
Q:
    .word 0, 0, 0, 0
PRE:
    .word PREHEAD           # 3 words (area, area, offset) -> the chain
    .word 0
    .word 0
    .word 0
"""


def tsv(path, ncols):
    out = []
    if not os.path.exists(path):
        return out
    for ln in open(path, encoding='utf-8'):
        if ln.startswith('#') or not ln.strip():
            continue
        f = ln.rstrip('\n').split('\t')
        out.append(f + [''] * (ncols - len(f)))
    return out


LAG = int(os.environ.get('YM_LAG', '0'))   # (test only) shift every card; the queue already matches frames


def cards():
    """{movie name: [(start frame, end frame, text, style)]}, in the frame variable's numbers (shown frame + LAG)"""
    out = {}
    for f in tsv(SUBS, 6):
        m, st, en, ja, eng = f[:5]
        if eng.strip():
            t = '\n'.join(voicesubs.wrap(eng.strip(), maxlines=2))
            out.setdefault(m, []).append((round(float(st) * FPS) + 1 + LAG, round(float(en) * FPS) + 1 + LAG, t, STYLE_SUB))
    for f in tsv(TITLES, 5):
        m, st, en, ja, eng = f[:5]
        if eng.strip():
            out.setdefault(m, []).append((int(st) + LAG, int(en) + LAG, eng.strip(), STYLE_TITLE))
    for v in out.values():
        v.sort()
    return out


COPIER = r"""
COPY:                       # PSX.EXE entry: copy the block to ORG, then the original start-up
    la t0, SRC
    la t1, ORG
    la t2, SRCEND
CP_L:
    lw t3, 0(t0)
    addiu t0, t0, 4
    sw t3, 0(t1)
    bne t0, t2, CP_L
    addiu t1, t1, 4
    j PSX_ENTRY
    nop
    .align 4
SRC:
"""


def programs():
    """[(name, exefind info, data)] for every stage program.
    TEST ONLY: YM_SWAP=S13:0=2 copies movie record 2 of S13 over record 0 (so it plays the ENDING first)."""
    out = []
    sw = os.environ.get('YM_SWAP')
    for e in exefind.EXES:
        d = open(os.path.join(paths.DISCDIR, 'EXE', e + '.EXE'), 'rb').read()
        if sw and sw.split(':')[0] == e:
            info = exefind.find(d)
            d = bytearray(d)
            base = struct.unpack_from('<I', d, 24)[0] - 0x800
            t = info['ENDTAB'] - 0x44 - base
            for pair in sw.split(':')[1].split(','):      # e.g. S13:0=2,1=2  or  S12:0=S13.2 (another program's)
                dst, src = pair.split('=')
                dst = int(dst)
                if '.' in src:
                    oe, oi = src.split('.')
                    od = open(os.path.join(paths.DISCDIR, 'EXE', oe + '.EXE'), 'rb').read()
                    ot = exefind.find(od)['ENDTAB'] - 0x44 - (struct.unpack_from('<I', od, 24)[0] - 0x800)
                    rec = od[ot + 0x60 * int(oi):ot + 0x60 * int(oi) + 0x60]
                else:
                    rec = d[t + 0x60 * int(src):t + 0x60 * int(src) + 0x60]
                d[t + 0x60 * dst:t + 0x60 * dst + 0x60] = rec
                print('TEST: %s movie %d = movie %s' % (e, dst, src))
            d = bytes(d)
        out.append((e, exefind.find(d), d))
    return out


def block(progs=None, subs=None, extra=None):
    """-> (block bytes at ORG, symbols) or None if there is nothing to show.
    extra: {label: bytes} more data to keep resident (e.g. SELTEX, the stage-select name sheet)."""
    extra = extra or {}
    import subfont
    progs = progs or programs()
    subs = cards() if subs is None else subs
    lists = []                                # per program: [(index in its table, movie name)]
    for e, info, _d in progs:
        lst = []
        for i, (name, last) in enumerate(info['MOVIES']):
            m = name.split('\\')[-1].split('.')[0]
            if m in subs:
                lst.append((i, m))
        lists.append(lst)
    if not any(lists):
        return None
    used = sorted({m for lst in lists for _, m in lst})
    texts, index = [], {}
    for m in used:
        for s_, e_, t, st in subs[m]:
            if t not in index:
                index[t] = len(texts)
                texts.append(t.encode('ascii'))
    ptab, packed = voicesubs.pairs_pack(texts)
    font, fontt = subfont.blob(False), subfont.blob('title')
    ncards = sum(len(subs[m]) + 1 for m in used)

    def layout(code_len):
        lab = {}
        a = ORG + code_len
        a += -a % 4
        lab['EXETAB'] = a; a += 36 * len(progs)
        lab['PAIRS'] = a; a += 256
        lab['FONT'] = a; a += len(font); a += -a % 4
        lab['FONTT'] = a; a += len(fontt); a += -a % 4
        lab['MOVLISTS'] = a; a += sum(8 * len(l) + 8 for l in lists)
        lab['CARDS'] = a; a += 8 * ncards; a += -a % 4
        lab['TEXTS'] = a; a += sum(len(p) for p in packed); a += -a % 16
        for k, b in extra.items():
            lab[k] = a; a += len(b); a += -a % 16
        lab['END'] = a
        lab['TXT'] = a; a += 512               # work space (after the block, not copied)
        lab['DSTK'] = a; a += 128
        lab['LWID'] = a; a += 32
        lab['PKT'] = a; a += 0x3000            # two list buffers, 12 KB each (~1,000 rectangles)
        lab['PKTB'] = a; a += 0x3000
        lab['PKTEND'] = a - 16
        assert a <= TOP, hex(a)
        return lab

    tb = TITLE_BOX
    ext = dict(SCREEN_W=320, BOTPB=BOTTOM - voicesubs.PADB, MPADX=-voicesubs.PADX, PADX2=2 * voicesubs.PADX,
               MPADT=-voicesubs.PADT, PADTB=voicesubs.PADT + voicesubs.PADB, LH=voicesubs.LH,
               TITLE_LH=TITLE_LH, TITLE_TOP=TITLE_TOP, TBX=tb[0], TBY=tb[1], TBW=tb[2], TBH=tb[3])
    lab = layout(0)
    code, _ = assemble(ASM, ORG, dict(ext, PREHEAD=0, **lab))
    lab = layout(len(code))
    code, sym = assemble(ASM, ORG, dict(ext, PREHEAD=(3 << 24) | (lab['PKT'] & 0xFFFFFF), **lab))
    # cards (shared by programs that play the same movie) and texts
    toff, a = [], lab['TEXTS']
    for p in packed:
        toff.append(a - ORG)
        a += len(p)
    cd, coff = bytearray(), {}
    for m in used:
        coff[m] = lab['CARDS'] - ORG + len(cd)
        for s_, e_, t, st in subs[m]:
            cd += struct.pack('<HHHH', s_, e_, toff[index[t]], st)
        cd += struct.pack('<HHHH', 0xFFFF, 0, 0, 0)
    ml, moff = bytearray(), []
    for lst in lists:
        moff.append(lab['MOVLISTS'] - ORG + len(ml))
        for i, m in lst:
            ml += struct.pack('<iI', i, coff[m])
        ml += struct.pack('<iI', -1, 0)
    et = bytearray()
    for (e, info, _d), mo in zip(progs, moff):
        et += struct.pack('<9I', info['VLC_CALL'] + 8, info['LOADIMAGE_CALL'] + 8, info['MOVIEVAR'],
                          info['FRAMEVAR'], info['DECDCTVLC'], info['LOADIMAGE'], info['DRAWOTAG'],
                          info['DRAWSYNC'], mo)
    out = bytearray(code)
    for k, b in (('EXETAB', et), ('PAIRS', ptab), ('FONT', font), ('FONTT', fontt), ('MOVLISTS', ml),
                 ('CARDS', cd)):
        out += bytes(lab[k] - ORG - len(out)) + b
    out += bytes(lab['TEXTS'] - ORG - len(out))
    for p in packed:
        out += p
    for k, b in extra.items():
        out += bytes(lab[k] - ORG - len(out)) + b
    out += bytes(lab['END'] - ORG - len(out))
    sym = dict(sym, **{k: lab[k] for k in extra})
    return bytes(out), sym


def patch_exe(name, info, sym, data=None):
    """EXE/<name>.EXE with its two calls redirected into the block (same size)."""
    data = bytearray(data or open(os.path.join(paths.DISCDIR, 'EXE', name + '.EXE'), 'rb').read())
    base = struct.unpack_from('<I', data, 24)[0] - 0x800
    for at, lab, orig in ((info['VLC_CALL'], 'MOVFRAME', info['DECDCTVLC']),
                          (info['LOADIMAGE_CALL'], 'MOVSLICE', info['LOADIMAGE'])):
        o = at - base
        assert struct.unpack_from('<I', data, o)[0] == 0x0C000000 | (orig >> 2) & 0x3FFFFFF, hex(at)
        struct.pack_into('<I', data, o, 0x0C000000 | (sym[lab] >> 2) & 0x3FFFFFF)
    return bytes(data)


def psx_exe(blk):
    """PSX.EXE with the copier + block in front of its image."""
    data = bytearray(open(os.path.join(paths.DISCDIR, 'PSX.EXE'), 'rb').read())
    hdr = data[:0x800]
    assert struct.unpack_from('<III', hdr, 16) == (PSX_ENTRY, 0, PSX_ADDR) or \
        struct.unpack_from('<I', hdr, 16)[0] == PSX_ENTRY
    ext = dict(ORG=ORG, PSX_ENTRY=PSX_ENTRY, SRCEND=0)
    code, sym = assemble(COPIER, 0x80000000, ext)
    n = len(code) + len(blk)
    n += -n % 2048
    org = PSX_ADDR - n
    assert org >= 0x801F8100                 # PSX.EXE's start-up writes 0x801F8000-0x801F8040
    code, sym = assemble(COPIER, org, dict(ext, SRCEND=org + len(code) + len(blk)))
    assert sym['SRC'] == org + len(code)
    pre = (code + blk).ljust(n, b'\0')
    struct.pack_into('<I', hdr, 16, sym['COPY'])
    struct.pack_into('<I', hdr, 24, org)
    struct.pack_into('<I', hdr, 28, struct.unpack_from('<I', hdr, 28)[0] + n)
    return bytes(hdr) + pre + bytes(data[0x800:])


def files():
    """{disc path: bytes}: PSX.EXE (with the block) and every stage program with movie cards."""
    import selectmenu
    progs = programs()
    r = block(progs, extra={'SELTEX': selectmenu.sheet()})
    if r is None:
        return {}
    blk, sym = r
    out = {'/PSX.EXE': psx_exe(blk)}
    for e, info, d in progs:
        out['/EXE/%s.EXE' % e] = patch_exe(e, info, sym, d)
    out['/EXE/SELECT.EXE'] = selectmenu.patch(sym['SELTEX'])
    return out


if __name__ == '__main__':
    for k, v in files().items():
        print(k, len(v), 'bytes')
