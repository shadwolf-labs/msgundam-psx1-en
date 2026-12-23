"""Build a test disc with everything translated so far: python -X utf8 tools/build_test.py NAME  -> test_NAME/
TEST ONLY (never in a release): YM_START=S05 boots straight into that stage program (PSX.EXE's start-up loads
cdrom:\\EXE\\S05.EXE instead of BOOT.EXE), to reach a stage's movie quickly. YM_SWAP, YM_LAG: tools/moviesubs.py.
translated() = every translated file, no test switch (tools/release.py uses it).
"""
TEST_VARS = ('YM_START', 'YM_SWAP', 'YM_LAG')
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_disc
import moviesubs
import paths
import titlecredit

def translated():
    files = moviesubs.files()
    files['/EXE/TITLE.EXE'] = titlecredit.patch(open(os.path.join(paths.DISCDIR, 'EXE', 'TITLE.EXE'), 'rb').read())
    return files


if __name__ == '__main__':
    files = translated()
    st = os.environ.get('YM_START')
    if st:
        old = b'cdrom:\\EXE\\BOOT.EXE;1'
        new = ('cdrom:\\EXE\\%s.EXE;1' % st).encode().ljust(len(old) + 1, b'\0')
        d = files['/PSX.EXE']
        assert d.count(old) == 1
        i = d.index(old)
        assert d[i + len(old):i + len(new)] == bytes(len(new) - len(old)), 'no room for the name'
        files['/PSX.EXE'] = d[:i] + new + d[i + len(new):]
        print('TEST: boots into', st)
    print(build_disc.build(sys.argv[1], files))
