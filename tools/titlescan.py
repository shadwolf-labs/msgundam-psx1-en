"""Find, per STG movie, the frames where the burned-in stage title (white kanji, x 102-218, y 98-139) shows,
and where the picture around it is black.   python -X utf8 tools/titlescan.py
Frame numbers count from 1 (as script/titles.tsv and the game's frame variable)."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

FF = 'ffmpeg'


def frames(path):
    r = subprocess.run([FF, '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, 240, 320)


def main():
    rows = [l.split('\t') for l in open(os.path.join(paths.ROOT, 'script', 'titles.tsv'), encoding='utf-8')
            if l.strip() and not l.startswith('#')]
    for r in rows:
        if not r[0].startswith('STG'):
            continue
        f = frames(os.path.join(paths.DISCDIR, 'STR', r[0] + '.STR'))
        box = f[:, 98:140, 102:219]
        out = f.copy()
        out[:, 90:150, 90:230] = 0
        lit = [i + 1 for i in range(len(f)) if (box[i] > 150).sum() > 40 and out[i].mean() < 8]
        dark = [i + 1 for i in range(len(f) - 150, len(f)) if out[i].mean() < 3]
        print(r[0], 'frames', len(f), 'card in tsv', r[1], r[2], '| kanji on black', lit[:1], lit[-1:],
              '| first dark', dark[:1])


if __name__ == '__main__':
    main()
