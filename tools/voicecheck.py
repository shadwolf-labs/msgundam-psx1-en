"""Check stage voice subtitles: python -X utf8 tools/voicecheck.py script/voices/TTT.tsv [...]

Rows: clip<TAB>start<TAB>end<TAB>japanese<TAB>english (start/end in seconds from the clip's start, empty = whole
clip; english "-" or empty = no subtitle for that row). Checks: known clip, times inside the clip and in order,
plain ASCII, fits 3 lines of the subtitle font (300 px), at least ~1 second a card and not faster than
~20 letters a second.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voicesubs


def main(files):
    info = {}
    for ln in open(os.path.join(voicesubs.ROOT, 'work', 'voice_clips.tsv'), encoding='utf-8').readlines()[1:]:
        f = ln.rstrip('\n').split('\t')
        info['%s_%03d' % (f[0], int(f[1]))] = float(f[5])
    bad = 0
    for path in files:
        n = 0
        last = {}
        for i, ln in enumerate(open(path, encoding='utf-8'), 1):
            if ln.startswith('#') or not ln.strip() or ln.startswith('clip\t'):
                continue
            f = ln.rstrip('\n').split('\t')
            where = '%s:%d' % (os.path.basename(path), i)
            if len(f) != 5:
                print(where, 'needs 5 columns'); bad += 1; continue
            clip, st, en, ja, eng = f
            if clip not in info:
                print(where, 'unknown clip', clip); bad += 1; continue
            if eng.strip() in ('', '-'):
                continue
            n += 1
            L = info[clip]
            s = float(st) if st else 0.0
            e = float(en) if en else L
            if not (0 <= s < e <= L + 0.05):
                print(where, 'times %s-%s outside 0-%.2f' % (st, en, L)); bad += 1
            if s < last.get(clip, 0) - 0.01:
                print(where, 'overlaps the card before'); bad += 1
            last[clip] = e
            try:
                eng.encode('ascii')
            except UnicodeEncodeError:
                print(where, 'not plain ASCII:', eng); bad += 1; continue
            try:
                lines = voicesubs.wrap(eng)
            except AssertionError:
                print(where, 'more than 3 lines:', eng); bad += 1; continue
            if e - s < 0.8 and L > 0.8:
                print(where, 'card shorter than 0.8 s'); bad += 1
            if len(eng) / max(e - s, 0.5) > 25:
                print(where, 'too fast to read (%d letters in %.1f s): split or shorten' % (len(eng), e - s)); bad += 1
        print(path, n, 'cards')
    print(bad, 'problems')
    return bad


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1:]) else 0)
