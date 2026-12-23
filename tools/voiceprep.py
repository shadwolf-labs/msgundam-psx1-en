"""Inputs for translating the stage voice clips (the ones no message box shows).

    python -X utf8 -I tools/voiceprep.py        -> work/voice_in/TTT.tsv, one per voice table

Each row: clip, length (s), then the transcripts of every model we ran (work/asr/clips_<model>/<clip>.srt),
segments as start-end|text joined by " // ". large-v2 invents stock phrases on shouts and silence
("ご視聴ありがとうございました", "次回へつづく", "チャンネル登録"): compare with the anime-trained model.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

ROOT = paths.ROOT
MODELS = [('v2', 'work/asr/clips_v2'), ('anime', 'work/asr/clips_anime'), ('kotoba', 'work/asr/clips_kotoba')]
OUT = os.path.join(ROOT, 'work', 'voice_in')


def srt(path):
    if not os.path.exists(path):
        return None
    t = open(path, encoding='utf-8-sig').read().replace('\r', '')
    segs = []
    for block in t.strip().split('\n\n'):
        ls = block.split('\n')
        m = [l for l in ls if '-->' in l]
        if not m:
            continue
        a, b = m[0].split('-->')

        def sec(s):
            h, mi, rest = s.strip().split(':')
            return int(h) * 3600 + int(mi) * 60 + float(rest.replace(',', '.'))
        txt = ' '.join(ls[ls.index(m[0]) + 1:]).strip()
        segs.append((sec(a), sec(b), txt))
    return segs


def clips():
    rows = []
    for ln in open(os.path.join(ROOT, 'work', 'voice_clips.tsv'), encoding='utf-8'):
        f = ln.rstrip('\n').split('\t')
        if f[0] == 'table':
            continue
        if len(f) > 6 and f[6]:
            continue                     # shown in a message box already
        rows.append(('%s_%03d' % (f[0], int(f[1])), float(f[5])))
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    by = {}
    for clip, length in clips():
        cols = []
        for name, d in MODELS:
            s = srt(os.path.join(ROOT, d, clip + '.srt'))
            if s is None:
                continue
            cols.append('%s: %s' % (name, ' // '.join('%.1f-%.1f|%s' % x for x in s) or '(nothing)'))
        by.setdefault(clip[:3], []).append('%s\t%.1f\t%s' % (clip, length, '\t'.join(cols)))
    for t, rows in by.items():
        with open(os.path.join(OUT, t + '.tsv'), 'w', encoding='utf-8') as f:
            f.write('# clip\tlength_s\ttranscripts (model: start-end|text // ...)\n')
            f.write('\n'.join(rows) + '\n')
        print(t, len(rows))


if __name__ == '__main__':
    main()
