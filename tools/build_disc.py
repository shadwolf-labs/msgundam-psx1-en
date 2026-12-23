"""Build a test disc: a NEW copy of the original data track (Track 01) with some files changed. The original is only read.

  python -I tools/build_disc.py NAME          (no changes: the copy must equal the original)

As a library: build(name, files={"/EXE/S01.EXE": bytes}, log=print) -> path of the .cue

- A file that keeps its sector count is rewritten in place (only the sectors that differ).
- A file that grows goes into the SPARE area: the 150 empty data sectors at the end of Track 01 (114051-114200,
  inside the volume size the disc declares, 199497); its directory record (LBA and size, both byte orders) is updated.
  The game opens files by name (CdSearchFile), so nothing else points at the old place.
- The test .cue uses the ORIGINAL audio tracks 02-20 in the project folder (absolute paths: DuckStation does not
  accept "../"; nothing copied).
Every changed sector gets a correct header, subheader and EDC/ECC (tools/cdsector.py).
"""
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from cdsector import fix_form1

SECTOR = 2352


def msf(lba):
    a = lba + 150
    bcd = lambda v: (v // 10) << 4 | v % 10
    return bytes((bcd(a // 4500), bcd(a // 75 % 60), bcd(a % 75), 2))


def make_sector(lba, data, last):
    s = bytearray(SECTOR)
    s[0:12] = b"\x00" + b"\xff" * 10 + b"\x00"
    s[12:16] = msf(lba)
    sub = bytes((1, 0, 0x89 if last else 0x08, 0))
    s[16:24] = sub + sub
    s[24:24 + len(data)] = data
    return fix_form1(s)


class Image:
    def __init__(self, path, write=True):
        if write and os.path.abspath(path) == os.path.abspath(paths.BIN):
            raise SystemExit("refusing to open the original disc for writing")
        self.f = open(path, "r+b" if write else "rb")

    def raw(self, lba):
        self.f.seek(lba * SECTOR)
        return bytearray(self.f.read(SECTOR))

    def put(self, lba, sector):
        self.f.seek(lba * SECTOR)
        self.f.write(sector)

    def user(self, lba):
        return bytes(self.raw(lba)[24:24 + 2048])

    def records(self):
        """{path: (lba, size)} for every file (ISO 9660); self.where[path] = (directory sector, record offset)."""
        out = {}
        self.where = {}
        pvd = self.user(16)
        root = pvd[156:156 + 34]

        def walk(rec, path):
            lba, size = struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]
            for k in range((size + 2047) // 2048):
                sec = self.user(lba + k)
                pos = 0
                while pos < 2048 and sec[pos]:
                    n = sec[pos]
                    r = sec[pos:pos + n]
                    name = r[33:33 + r[32]]
                    if name not in (b"\x00", b"\x01"):
                        full = path + "/" + name.decode("ascii").split(";")[0]
                        if r[25] & 2:
                            walk(r, full)
                        else:
                            out[full] = (struct.unpack_from("<I", r, 2)[0], struct.unpack_from("<I", r, 10)[0])
                            self.where[full] = (lba + k, pos)
                    pos += n
        walk(root, "")
        return out

    def write_changed(self, lba, new, old):
        """Write file data `new` at lba, rebuilding only the sectors whose 2048 data bytes differ from `old`
        (keeps each sector's original subheader flags)."""
        n = (len(new) + 2047) // 2048
        count = 0
        for k in range(n):
            a, b = new[k * 2048:(k + 1) * 2048], old[k * 2048:(k + 1) * 2048]
            if a == b:
                continue
            s = self.raw(lba + k)
            s[24:24 + 2048] = a.ljust(2048, b"\0")
            self.put(lba + k, fix_form1(s))
            count += 1
        return count


SPARE = (114051, 114201)


def cue_text(binname, rel):
    """Track 01 = binname; tracks 02-20 = the original files, `rel` = path from the cue's folder to the originals."""
    src = open(paths.DISC, encoding="ascii").read()
    out, first = [], True
    for ln in src.splitlines():
        if ln.startswith("FILE "):
            if first:
                ln = f'FILE "{binname}" BINARY'
                first = False
            else:
                ln = 'FILE "' + rel + ln.split('"')[1] + '" BINARY'
        out.append(ln)
    return "\n".join(out) + "\n"


def build(name, files=None, log=print, out_name=None):
    out_dir = os.path.join(paths.ROOT, "test_" + name)
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, out_name or f"MSGundam_{name}")
    out_bin = base + " (Track 01).bin"
    shutil.copyfile(paths.BIN, out_bin)
    os.chmod(out_bin, 0o644)
    open(base + ".cue", "w").write(cue_text(os.path.basename(out_bin), paths.ROOT + os.sep))   # (DuckStation: no "../")
    img = Image(out_bin)
    recs = img.records()
    cursor = SPARE[0]
    for path, data in (files or {}).items():
        lba, size = recs[path]
        oldf = open(os.path.join(paths.DISCDIR, path.lstrip("/")), "rb").read()
        if (len(data) + 2047) // 2048 > (size + 2047) // 2048:
            n = (len(data) + 2047) // 2048
            if cursor + n > SPARE[1]:
                raise SystemExit(f"no room for {path}")
            for k in range(n):
                img.put(cursor + k, make_sector(cursor + k, data[k * 2048:(k + 1) * 2048], k == n - 1))
            dl, pos = img.where[path]
            sec = img.raw(dl)
            r = 24 + pos
            struct.pack_into("<I", sec, r + 2, cursor)
            struct.pack_into(">I", sec, r + 6, cursor)
            struct.pack_into("<I", sec, r + 10, len(data))
            struct.pack_into(">I", sec, r + 14, len(data))
            img.put(dl, fix_form1(sec))
            log(f"{path}: {len(data)} bytes moved to sector {cursor}")
            cursor += n
            continue
        if len(data) != size:
            # same sector count, other size: record the new size
            dl, pos = img.where[path]
            sec = img.raw(dl)
            struct.pack_into("<I", sec, 24 + pos + 10, len(data))
            struct.pack_into(">I", sec, 24 + pos + 14, len(data))
            img.put(dl, fix_form1(sec))
        n = img.write_changed(lba, bytes(data).ljust(len(oldf), b"\0") if len(data) < len(oldf) else data, oldf)
        log(f"{path}: {n} sectors rewritten")
    log(f"spare sectors used: {cursor - SPARE[0]} of {SPARE[1] - SPARE[0]}")
    img.f.close()
    return base + ".cue"


if __name__ == "__main__":
    print(build(sys.argv[1]))
