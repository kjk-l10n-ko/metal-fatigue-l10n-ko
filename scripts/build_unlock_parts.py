#!/usr/bin/env python3
"""Unlock-parts mod builder (tech-tree part unlock) for Metal Fatigue (state + requirements semantics).

For every level techtree/PrebuildTechTree file:
  * a class a corporation already has (value != 0) is left EXACTLY as-is
    (value and dependency record);
  * a class it does not have is copied from the corporation that natively has it
    in that same file: same value, same dependency record, same class order;
  * the alien part classes are forced to the final tech tree's state.

The secondary block is the per-class requirement list used by the research /
"REQUIRES:" logic:
    record = { u32 classHash; u32 relOffsetToNextRecord; u32 requiredClass[]; 0 }
Sections are rebuilt in DATA; IMPT offsets and chunk sizes are updated. Native
records keep their order; gained records are appended (or replace a stale record
for the same class).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import zlib
from pathlib import Path

CORPS = ("CorpXTechTree", "CorpYTechTree", "CorpZTechTree")
CORP_SHORT = {"CorpXTechTree": "X (Rimtech)", "CorpYTechTree": "Y (Mil-Agro)", "CorpZTechTree": "Z (Neuropa)"}
LEVEL_NAMES = ("techtree.tbd", "prebuildtechtree.tbd")
RANK = {0: 0, 2: 1, 1: 2}  # 0 < 2 < 1

ALIEN = ("CAlienGenericLegs", "CAlienGenericTorso", "CMultiClawArm", "CProtoBlastArm")
FINAL_FILES = ("X_10/techtree.tbd", "Y_10/techtree.tbd", "Z_10/techtree.tbd",
               "M8_30/techtree.tbd", "Credits/TechTree.tbd")


def zono_hash(text: str) -> int:
    return (zlib.crc32(text.encode("ascii")) ^ 0xFFFFFFFF) & 0xFFFFFFFF


# Loader-verified trailer at the end of DATA (see adapters/metal_fatigue.py):
#   [protected data][128-byte xor block][u32 crc][17 signature dwords][32 zeros]
# crc = no-final-xor CRC-32 of the protected data. A stale crc makes the file not
# register at all (no tech tree -> everything buildable, crashes on skirmish/exit).
def _crc_entry(i: int) -> int:
    c = i
    for _ in range(8):
        c = (c >> 1) ^ 0xEDB88320 if c & 1 else c >> 1
    return c


TRAILER_SIG = struct.pack("<17I", *(_crc_entry(i) for i in range(1, 18)))


def _trailer_crc_off(data) -> int | None:
    n = len(data)
    if n < 0x80 + 4 + 68 + 32 or bytes(data[n - 32:]) != bytes(32) or bytes(data[n - 100:n - 32]) != TRAILER_SIG:
        return None
    return n - 104


def fix_trailer_crc(data: bytes) -> bytes:
    ck = _trailer_crc_off(data)
    if ck is None:
        return data
    out = bytearray(data)
    struct.pack_into("<I", out, ck, zlib.crc32(bytes(out[:ck - 0x80])) ^ 0xFFFFFFFF)
    return bytes(out)


def trailer_crc_ok(data: bytes) -> bool | None:
    ck = _trailer_crc_off(data)
    if ck is None:
        return None
    return struct.unpack_from("<I", data, ck)[0] == zlib.crc32(bytes(data[:ck - 0x80])) ^ 0xFFFFFFFF


ALIEN_ARM_TARGETS = ("CMultiClawArm", "CProtoBlastArm")
FT_ARM1 = zono_hash("CSniperLaserArm")
FT_ARM2 = zono_hash("CLongMissileArm")
FT_TORSO = zono_hash("CHowitzerTorso")


CORP_KEYS = {name: zono_hash(name) for name in CORPS}
KEY_TO_CORP = {v: k for k, v in CORP_KEYS.items()}


class TbdError(RuntimeError):
    pass


def parse_chunks(raw: bytes, label: str):
    if len(raw) < 16 or raw[:4] != b"RIFF" or raw[8:12] != b"TBDF":
        raise TbdError(f"{label}: not TBDF")
    out = []
    off = 12
    while off + 8 <= len(raw):
        cid = raw[off:off + 4]
        size = struct.unpack_from("<I", raw, off + 4)[0]
        if off + 8 + size > len(raw):
            raise TbdError(f"{label}: truncated {cid!r}")
        out.append((cid, off + 8, size))
        off += 8 + size + (size & 1)
    if off != len(raw):
        raise TbdError(f"{label}: trailing bytes")
    return out


def get_payload(raw: bytes, chunks, cid: bytes):
    hits = [(o, s) for c, o, s in chunks if c == cid]
    if len(hits) != 1:
        raise TbdError(f"chunk {cid!r} count {len(hits)}")
    return hits[0]


def read_section(data: bytes, off: int, end: int):
    pos = off
    rows = []
    while True:
        if pos + 8 > end:
            raise TbdError(f"section @{off:#x}: no sentinel")
        h, v = struct.unpack_from("<II", data, pos)
        if h == 0 and v == 0xFFFFFFFF:
            break
        if v not in RANK:
            raise TbdError(f"value {v} @{pos:#x}")
        rows.append((h, v))
        pos += 8
        if len(rows) > 4096:
            raise TbdError("runaway section")
    sentinel = pos
    pos += 8
    records = []  # ordered [(key, [vals])]
    rec_start = pos
    while True:
        if pos + 4 > end:
            raise TbdError(f"records @{rec_start:#x}: no terminator")
        key = struct.unpack_from("<I", data, pos)[0]
        if key == 0:
            return rows, sentinel, records, pos + 4
        if pos + 8 > end:
            raise TbdError(f"records @{rec_start:#x}: truncated record")
        key, rel = struct.unpack_from("<II", data, pos)
        q = pos + 8
        vals = []
        while q + 4 <= end:
            v = struct.unpack_from("<I", data, q)[0]
            if v == 0:
                break
            vals.append(v)
            q += 4
        if q + 4 > end:
            raise TbdError(f"record {key:08x} list not terminated")
        records.append((key, vals))
        if rel < 8 or rel % 4:
            raise TbdError(f"record {key:08x} bad rel {rel}")
        nxt = pos + rel
        if nxt <= pos:
            raise TbdError("record chain not advancing")
        pos = nxt


def build_section(rows, records):
    out = bytearray()
    for h, v in rows:
        out += struct.pack("<II", h, v)
    out += struct.pack("<II", 0, 0xFFFFFFFF)
    for key, vals in records:
        rel = 8 + 4 * (len(vals) + 1)
        out += struct.pack("<II", key, rel)
        for v in vals:
            out += struct.pack("<I", v)
        out += struct.pack("<I", 0)
    out += struct.pack("<II", 0, 0)
    return bytes(out)


def class_names(src: Path):
    exe = src / "MFatigue.exe"
    if not exe.is_file():
        return {}
    names = {}
    for tok in set(re.findall(rb"[A-Za-z_][A-Za-z0-9_]{3,60}", exe.read_bytes())):
        try:
            s = tok.decode("ascii")
        except UnicodeDecodeError:
            continue
        names.setdefault(zono_hash(s), s)
    return names


class FileModel:
    def __init__(self, path: Path):
        self.path = path
        self.raw = path.read_bytes()
        self.chunks = parse_chunks(self.raw, str(path))
        self.data_off, data_size = get_payload(self.raw, self.chunks, b"DATA")
        self.data = bytearray(self.raw[self.data_off:self.data_off + data_size])
        imp_off, imp_size = get_payload(self.raw, self.chunks, b"IMPT")
        self.imp_off = imp_off
        self.imp = bytearray(self.raw[imp_off:imp_off + imp_size])
        n = struct.unpack_from("<I", self.imp, 0)[0]
        ents = []
        for i in range(n):
            h, off = struct.unpack_from("<II", self.imp, 4 + i * 8)
            ents.append((h, off))
        self.imp_entries = ents
        self.sections = {}
        ordered = sorted(range(n), key=lambda i: ents[i][1])
        for rank, i in enumerate(ordered):
            h, off = ents[i]
            end = ents[ordered[rank + 1]][1] if rank + 1 < len(ordered) else len(self.data)
            self.sections[i] = read_section(self.data, off, end)
        self.header_end = min((e[1] for e in ents), default=0)
        self.header = bytes(self.data[:self.header_end])


def plan_file(model: FileModel, names: dict[int, str]):
    secs = {}
    for idx, (rows, sent, recs, end) in model.sections.items():
        corp = KEY_TO_CORP[model.imp_entries[idx][0]]
        secs[corp] = {"idx": idx, "rows": rows, "recs": recs, "end": end,
                      "map": dict(rows), "recmap": dict(recs)}

    # native: value != 0 for that corp in the ORIGINAL file
    donor = {}
    new_rows = {}
    new_recs = {}
    for corp in CORPS:
        rows = []
        recs = list(secs[corp]["recs"])
        have = {k for k, _ in recs}
        for h, v in secs[corp]["rows"]:
            if v != 0:
                rows.append((h, v))
                continue
            donors = [c for c in CORPS if secs[c]["map"].get(h, 0) != 0]
            if not donors:
                rows.append((h, 0))
                continue
            src = max(donors, key=lambda c: (RANK[secs[c]["map"][h]],
                                            1 if c == corp else 0))
            rows.append((h, secs[src]["map"][h]))
            src_rec = secs[src]["recmap"].get(h)
            if src_rec:
                if h in have:
                    recs = [(k, list(src_rec) if k == h else vv) for k, vv in recs]
                else:
                    recs.append((h, list(src_rec)))
        new_rows[corp] = rows
        new_recs[corp] = recs

    # Final-tier alien rule (after native/gained): alien parts appear exactly where
    # the final-tier anchors appear, with the anchor's value and requirement record.
    for corp in CORPS:
        rmap = dict(new_rows[corp])
        rrec = dict(new_recs[corp])
        arm = None
        if rmap.get(FT_ARM1, 0) != 0:
            arm = FT_ARM1
        elif rmap.get(FT_ARM2, 0) != 0:
            arm = FT_ARM2
        if arm is None:
            continue
        arm_val, arm_rec = rmap[arm], rrec.get(arm)
        torso_val, torso_rec = ( (rmap[FT_TORSO], rrec.get(FT_TORSO))
                                 if rmap.get(FT_TORSO, 0) != 0 else (arm_val, arm_rec) )
        wants = {h: (arm_val, arm_rec, True) for h in (zono_hash(n) for n in ALIEN_ARM_TARGETS)}
        wants[zono_hash("CAlienGenericTorso")] = (torso_val, torso_rec, False)
        wants[zono_hash("CAlienGenericLegs")] = (torso_val, torso_rec, False)
        rows = []
        for h, v in new_rows[corp]:
            if h in wants:
                nv, nrec, _ = wants[h]
                rows.append((h, nv))
                rrec.pop(h, None)
                if nrec:
                    rrec[h] = list(nrec)
            else:
                rows.append((h, v))
        recs = [ (k, v) for k, v in new_recs[corp] if k not in wants ]
        recs += [ (h, list(rrec[h])) for h in wants if h in rrec ]
        new_rows[corp] = rows
        new_recs[corp] = recs

    # rebuild DATA: header + sections (in original offset order) + tail after last section
    order_idx = sorted(model.sections.keys())
    body = bytearray(model.header)
    new_offsets = {}
    for idx in order_idx:
        corp = KEY_TO_CORP[model.imp_entries[idx][0]]
        new_offsets[idx] = len(body)
        body += build_section(new_rows[corp], new_recs[corp])
    # preserve any bytes after the last section in the original DATA (zero padding usually)
    last_idx = max(model.sections.keys(), key=lambda i: model.sections[i][3])
    tail_start = model.sections[last_idx][3]
    body += model.data[tail_start:]
    while len(body) % 4:
        body.append(0)
    return body, new_offsets, new_rows, new_recs


def rebuild(rab: bytes, model: FileModel, new_data: bytes, new_offsets: dict) -> bytes:
    imp = bytearray(model.imp)
    for idx, off in new_offsets.items():
        struct.pack_into("<I", imp, 4 + idx * 8 + 4, off)
    out = bytearray(b"RIFF\0\0\0\0TBDF")
    for cid, off, size in model.chunks:
        if cid == b"DATA":
            payload = fix_trailer_crc(new_data)
            struct.pack_into("<I", out, 4, 0)  # later
            out += b"DATA" + struct.pack("<I", len(payload)) + payload
            if len(payload) & 1:
                out += b"\0"
        else:
            payload = bytes(imp) if cid == b"IMPT" else rab[off:off + size]
            out += cid + struct.pack("<I", len(payload)) + payload
            if len(payload) & 1:
                out += b"\0"
    struct.pack_into("<I", out, 4, len(out) - 8)
    return bytes(out)


def do_build(src: Path, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    names = class_names(src)
    files = list(iter_level_files(src))
    if not files:
        print("error: no level techtree files", file=sys.stderr)
        return 2
    manifest = {"files": []}
    changed = 0
    avail = {}  # rel -> corp -> {alienHash: value}
    for path in files:
        rel = path.relative_to(src).as_posix()
        try:
            m = FileModel(path)
        except TbdError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        if not m.sections:
            continue  # empty container (X_09/PrebuildTechTree.tbd)
        data, offsets, rows, recs = plan_file(m, names)
        new = rebuild(m.raw, m, data, offsets)
        if new == m.raw:
            continue
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_bytes(new)
        avail[rel] = {c: {h: v for h, v in rows[c] if names.get(h) in ALIEN}
                      for c in CORPS}
        changed += 1
        manifest["files"].append({
            "rel": rel,
            "size": len(new),
            "rows": [[[h, v] for h, v in rows[c]] for c in CORPS],
            "recs": [[[k, vv] for k, vv in recs[c]] for c in CORPS],
            "src_rows": [[[h, v] for h, v in m.sections[m.imp_entries.index(
                next(e for e in m.imp_entries if e[0] == CORP_KEYS[c]))][0]] for c in CORPS],
            "src_recs": [[[k, vv] for k, vv in m.sections[m.imp_entries.index(
                next(e for e in m.imp_entries if e[0] == CORP_KEYS[c]))][2]] for c in CORPS],
        })
    (out / ".unlock_parts-manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(f"files scanned: {len(files)}")
    print(f"files changed: {changed}")
    # first level where each alien becomes available, per campaign/map family
    def family_key(rel):
        level = rel.split("/")[1]
        return level
    import re as _re
    def level_of(rel):
        return rel.split("/")[1]
    def sort_key(rel):
        lv = level_of(rel)
        m = _re.match(r"(X|Y|Z)_(\d+)$", lv)
        if m: return (0, m.group(1), int(m.group(2)))
        m = _re.match(r"M(\d+)_(\d+)$", lv)
        if m: return (1, int(m.group(1)), int(m.group(2)))
        return (2, lv, 0)
    print("alien availability (first file per family, any corp section):")
    for aname in ALIEN:
        ah = zono_hash(aname)
        row = []
        for fam in ("X", "Y", "Z"):
            hit = next((level_of(r) for r in sorted(avail, key=sort_key)
                        if level_of(r).startswith(fam + "_") and any(avail[r][c].get(ah, 0) != 0 for c in CORPS)), None)
            row.append(hit)
        mhit = next((level_of(r) for r in sorted(avail, key=sort_key)
                     if level_of(r).startswith("M") and any(avail[r][c].get(ah, 0) != 0 for c in CORPS)), None)
        print(f"  {aname}: X={row[0]} Y={row[1]} Z={row[2]} M={mhit}")
    return 0


def iter_level_files(src: Path):
    tbd = src / "TBD"
    for d in sorted(p for p in tbd.iterdir() if p.is_dir()):
        for kind in LEVEL_NAMES:
            cand = [p for p in d.iterdir() if p.is_file() and p.name.lower() == kind]
            if cand:
                yield cand[0]


def do_check(out: Path) -> int:
    man = json.loads((out / ".unlock_parts-manifest.json").read_text())
    bad = []
    names_lookup = {zono_hash(n): n for n in ALIEN}
    for e in man["files"]:
        p = out / e["rel"]
        if not p.is_file():
            bad.append(f"{e['rel']}: missing"); continue
        raw = p.read_bytes()
        if len(raw) != e["size"]:
            bad.append(f"{e['rel']}: size mismatch")
        if struct.unpack_from("<I", raw, 4)[0] != len(raw) - 8:
            bad.append(f"{e['rel']}: RIFF size")
        try:
            m = FileModel(p)
        except Exception as ex:
            bad.append(f"{e['rel']}: {ex}"); continue
        if trailer_crc_ok(m.data) is False:
            bad.append(f"{e['rel']}: trailer CRC stale")
        if len(m.sections) != 3:
            bad.append(f"{e['rel']}: {len(m.sections)} sections"); continue
        src_rows = [[tuple(x) for x in e["src_rows"][i]] for i in range(3)]
        src_recs = [[(k, list(v)) for k, v in e["src_recs"][i]] for i in range(3)]
        for ci, corp in enumerate(CORPS):
            idx = next((i for i, (h, _) in enumerate(m.imp_entries) if h == CORP_KEYS[corp]), None)
            if idx is None:
                bad.append(f"{e['rel']}: missing {corp}"); continue
            rows, sent, recs, end = m.sections[idx]
            if rows != [tuple(x) for x in e["rows"][ci]]:
                bad.append(f"{e['rel']}: {corp} rows differ")
            if recs != [(k, list(v)) for k, v in e["recs"][ci]]:
                bad.append(f"{e['rel']}: {corp} records differ")
            if len(rows) != 93:
                bad.append(f"{e['rel']}: {corp} {len(rows)} classes")
            out_map = dict(rows); out_rec = dict(recs)
            smap = dict(src_rows[ci]); srec = dict(src_recs[ci])
            for h, sv in src_rows[ci]:
                if sv != 0:
                    if out_map.get(h) != sv:
                        bad.append(f"{e['rel']}: {corp} native {h:08X} changed")
                    if out_rec.get(h) != srec.get(h):
                        bad.append(f"{e['rel']}: {corp} native {h:08X} requirements changed")
                else:
                    if names_lookup.get(h) in ALIEN or h == zono_hash("CAlienGenericArm"):
                        continue
                    donors = [c for c in CORPS if dict(src_rows[CORPS.index(c)]).get(h, 0) != 0]
                    if not donors:
                        if out_map.get(h) != 0:
                            bad.append(f"{e['rel']}: {corp} {h:08X} should stay 0")
                    else:
                        donor = max(donors, key=lambda c: RANK[dict(src_rows[CORPS.index(c)])[h]])
                        dv = dict(src_rows[CORPS.index(donor)])[h]
                        if out_map.get(h) != dv:
                            bad.append(f"{e['rel']}: {corp} {h:08X} != donor value")
                        if out_rec.get(h) != dict(src_recs[CORPS.index(donor)]).get(h):
                            bad.append(f"{e['rel']}: {corp} {h:08X} != donor requirements")
            # alien rule
            s_alien_arm = dict(src_rows[ci]).get(zono_hash("CAlienGenericArm"), 0)
            s_alien_arm_rec = dict(src_recs[ci]).get(zono_hash("CAlienGenericArm"))
            if out_map.get(zono_hash("CAlienGenericArm"), 0) != s_alien_arm or \
               out_rec.get(zono_hash("CAlienGenericArm")) != s_alien_arm_rec:
                bad.append(f"{e['rel']}: {corp} CAlienGenericArm changed")
            arm = FT_ARM1 if out_map.get(FT_ARM1, 0) != 0 else (FT_ARM2 if out_map.get(FT_ARM2, 0) != 0 else None)
            if arm is None:
                for h in (zono_hash(n) for n in ALIEN):
                    if out_map.get(h, 0) != dict(src_rows[ci]).get(h, 0) or \
                       out_rec.get(h) != dict(src_recs[ci]).get(h):
                        bad.append(f"{e['rel']}: {corp} {h:08X} alien should keep source")
            else:
                for h in (zono_hash(n) for n in ALIEN_ARM_TARGETS):
                    if out_map.get(h) != out_map.get(arm) or out_rec.get(h) != out_rec.get(arm):
                        bad.append(f"{e['rel']}: {corp} {h:08X} alien arm != anchor")
                tor = FT_TORSO if out_map.get(FT_TORSO, 0) != 0 else arm
                for h in (zono_hash("CAlienGenericTorso"), zono_hash("CAlienGenericLegs")):
                    if out_map.get(h) != out_map.get(tor) or out_rec.get(h) != out_rec.get(tor):
                        bad.append(f"{e['rel']}: {corp} {h:08X} alien torso/legs != anchor")
    if bad:
        for b in bad[:20]:
            print("FAIL:", b, file=sys.stderr)
        print(f"check FAILED: {len(bad)}", file=sys.stderr)
        return 1
    print(f"check OK: {len(man['files'])} files; native untouched, gained mirror donor, aliens follow final-tier anchors")
    return 0


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--check", type=Path, metavar="OUT")
    a = ap.parse_args(argv)
    if a.check:
        return do_check(a.check)
    if not a.src or not a.out:
        ap.error("--src and --out required")
    return do_build(a.src, a.out)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
