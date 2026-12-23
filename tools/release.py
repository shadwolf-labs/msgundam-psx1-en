"""Release: build the disc without test hooks, make the xdelta (VCDIFF) patch for Track 1 against the original
Redump .bin, check it by applying it to the original, and write work/release/.

  python -X utf8 tools/release.py VERSION      (Pillow: no -I)

The disc is one MODE2 data track (one .bin). The patch is made with
tools/vcdiff.py windows (xdelta3-compatible: xdelta3 / Delta Patcher refuse a wrong source file). Moved files sit
elsewhere on the patched disc, so each window takes its source from wherever the same data was on the original
(found by the 2048 data bytes of each sector). Copied from Patlabor PSX (from Yamato); Gundam: data track only (audio tracks 2-20 unchanged).
"""
import hashlib
import os
import shutil
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

SECTOR = 2352
WSEC = 16
TITLE = "Mobile Suit Gundam (Japan) (Track 01)"
REDUMP = (268600752, "C5946348", "54b1731badce5a19f042a230c42d5d97", "b9dd13b4e58aee9a6e66d31634973aae4d840dfa")
from build_test import TEST_VARS   # test-only switches


def data_key(b, off):
    return hashlib.md5(b[off + 24:off + 24 + 2048]).digest()


def make(src, tgt, log=print):
    import vcdiff
    index = {}
    for s in range(len(src) // SECTOR):
        index.setdefault(data_key(src, s * SECTOR), s)
    zero = bytes(2048)
    zrun, z0 = 0, None
    for s in range(len(src) // SECTOR):
        zrun = zrun + 1 if src[s * SECTOR + 24:s * SECTOR + 2072] == zero else 0
        if zrun == WSEC:
            z0 = s - WSEC + 1
            break
    out = bytearray(b"\xd6\xc3\xc4\x00\x00")
    nsec = len(tgt) // SECTOR
    moved = 0
    for t0 in range(0, nsec, WSEC):
        n = min(WSEC, nsec - t0)
        tw = tgt[t0 * SECTOR:(t0 + n) * SECTOR]
        s0 = t0
        if src[t0 * SECTOR:(t0 + n) * SECTOR] != tw:
            same = sum(src[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072] == tgt[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072]
                       for k in range(0, n, 8))
            if same < (n + 7) // 8:
                votes = {}
                for k in range(0, n, 4):
                    s = index.get(data_key(tgt, (t0 + k) * SECTOR))
                    if s is not None and any(tgt[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072]):
                        votes[s - k] = votes.get(s - k, 0) + 1
                if not votes and z0 is not None and all(tgt[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072] == zero for k in range(n)):
                    s0 = z0
                    moved += 1
                elif votes:
                    best = max(votes, key=votes.get)
                    if votes[best] > same * 2 and 0 <= best and best + n <= len(src) // SECTOR:
                        s0 = best
                        moved += 1
        out += vcdiff.window(src[s0 * SECTOR:(s0 + n) * SECTOR], tw, s0 * SECTOR)
    log("%d windows, %d taken from another place on the original" % ((nsec + WSEC - 1) // WSEC, moved))
    return bytes(out)


def sums(b):
    return len(b), "%08X" % zlib.crc32(b), hashlib.md5(b).hexdigest(), hashlib.sha1(b).hexdigest()


def main():
    import build_disc
    import build_test
    import vcdiff
    version = sys.argv[1]
    for v in TEST_VARS:
        assert not os.environ.get(v), "test setting %s is set" % v
    src = open(paths.BIN, "rb").read()
    assert sums(src) == REDUMP, "not the Redump dump: " + paths.BIN
    name = "release_" + version
    cue = build_disc.build(name, build_test.translated())
    d = os.path.dirname(cue)
    tbin = os.path.join(d, [f for f in os.listdir(d) if f.endswith(".bin")][0])
    tgt = open(tbin, "rb").read()
    out = os.path.join(paths.ROOT, "work", "release")
    os.makedirs(out, exist_ok=True)
    print("translated disc: size %d, crc32 %s, md5 %s, sha1 %s" % sums(tgt))
    patch = make(src, tgt)
    assert vcdiff.apply(src, patch) == tgt, "patch does not reproduce the disc"
    pname = "%s [English %s].xdelta" % (TITLE, version)
    open(os.path.join(out, pname), "wb").write(patch)
    open(os.path.join(out, "checksums.txt"), "w").write(
        "Original (Redump): %s\n  size %d, CRC32 %s, MD5 %s, SHA-1 %s\nPatched: %s [English %s].bin\n"
        "  size %d, CRC32 %s, MD5 %s, SHA-1 %s\n" % ((TITLE + ".bin",) + sums(src) + (TITLE, version) + sums(tgt)))
    print("patch %s: %.1f MB; applied to the Redump dump it gives the translated disc" % (pname, len(patch) / 1e6))
    os.remove(tbin)                                                     # (same bytes as patch + original)
    os.remove(cue)
    os.rmdir(d)


if __name__ == "__main__":
    main()
