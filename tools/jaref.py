"""Keep game text out of git: move the Japanese reference text out of the committed script files and back.

  python -X utf8 -I tools/jaref.py split   -> Japanese column of script/voices/*.tsv and the "ja" fields of
                                             script/pictures/newspapers.json saved to work/jaref/, emptied in script/
  python -X utf8 -I tools/jaref.py merge   -> put them back (for translation work)

The build never reads the Japanese (voicesubs.py uses clip, start, end, english; pics.py uses "en").
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

SCRIPT = os.path.join(paths.ROOT, 'script')
STORE = os.path.join(paths.ROOT, 'work', 'jaref')
NEWS = os.path.join(SCRIPT, 'pictures', 'newspapers.json')


def voice_files():
    return sorted(glob.glob(os.path.join(SCRIPT, 'voices', '*.tsv')))


def split():
    os.makedirs(STORE, exist_ok=True)
    ref = {}
    for f in voice_files():
        rows, out = [], []
        for ln in open(f, encoding='utf-8').read().split('\n'):
            p = ln.split('\t')
            if len(p) == 5 and p[0] != 'clip' and not ln.startswith('#'):
                rows.append(p[3])
                p[3] = ''
            out.append('\t'.join(p))
        if any(rows):
            ref[os.path.basename(f)] = rows
            open(f, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    news = json.load(open(NEWS, encoding='utf-8'))
    nref = {k: [b.get('ja', '') for b in v] for k, v in news.items()}
    if any(any(v) for v in nref.values()):
        ref['newspapers.json'] = nref
        for k, v in news.items():
            for b, ja in zip(v, nref[k]):
                b['ja'] = ''
        dump_news(news)
    old = load()
    old.update(ref)
    json.dump(old, open(os.path.join(STORE, 'jaref.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('split: %d files' % len(ref))


def merge():
    ref = load()
    for f in voice_files():
        rows = ref.get(os.path.basename(f))
        if not rows:
            continue
        it = iter(rows)
        out = []
        for ln in open(f, encoding='utf-8').read().split('\n'):
            p = ln.split('\t')
            if len(p) == 5 and p[0] != 'clip' and not ln.startswith('#'):
                p[3] = next(it)
            out.append('\t'.join(p))
        open(f, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    if 'newspapers.json' in ref:
        news = json.load(open(NEWS, encoding='utf-8'))
        for k, v in news.items():
            for b, ja in zip(v, ref['newspapers.json'][k]):
                b['ja'] = ja
        dump_news(news)
    print('merge: done')


def load():
    p = os.path.join(STORE, 'jaref.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def dump_news(news):
    with open(NEWS, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{\n')
        for i, (k, v) in enumerate(news.items()):
            f.write(' %s: [\n' % json.dumps(k))
            f.write(',\n'.join('  ' + json.dumps(b, ensure_ascii=False) for b in v))
            f.write('\n ]%s\n' % (',' if i < len(news) - 1 else ''))
        f.write('}\n')


if __name__ == '__main__':
    {'split': split, 'merge': merge}[sys.argv[1]]()
