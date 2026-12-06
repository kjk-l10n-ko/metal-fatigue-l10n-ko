#!/usr/bin/env python3
"""Build the "hybrid tech" data mod for Metal Fatigue.

For every level directory (TBD/<level>/techtree.tbd and PrebuildTechTree.tbd)
the three corporation sections (CorpX/CorpY/CorpZ) are unioned class by class:

    value 0 = not available
    value 2 = buildable, not researchable
    value 1 = buildable and researchable          (most permissive)
    order: 0 < 2 < 1

Each section keeps its original class order; only the 32-bit value fields are
rewritten in place, so every RIFF/chunk size and every other byte is untouched.
The secondary (prerequisite display) block is intentionally not modified: it is
only consumed by the "REQUIRES:" tooltip builder (0x4BC657 -> 0x4B37F0) and does
not gate availability.

Usage:
    python3 scripts/build_hybrid.py --src <game dir> --out <dir>
    python3 scripts/build_hybrid.py --check <out dir>

Stdlib only.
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
CORP_SHORT = {
    "CorpXTechTree": "X (Rimtech)",
    "CorpYTechTree": "Y (Mil-Agro)",
    "CorpZTechTree": "Z (Neuropa)",
}
LEVEL_FILE_NAMES = ("techtree.tbd", "prebuildtechtree.tbd")

# Permissiveness rank: a larger rank is strictly more permissive.
RANK = {0: 0, 2: 1, 1: 2}


def zono_hash(text: str) -> int:
    """CRC-32 with init 0xFFFFFFFF and no final XOR (engine string hash)."""
    return (zlib.crc32(text.encode("ascii")) ^ 0xFFFFFFFF) & 0xFFFFFFFF


CORP_KEYS = {name: zono_hash(name) for name in CORPS}
KEY_TO_CORP = {value: name for name, value in CORP_KEYS.items()}


class TbdError(RuntimeError):
    pass


class Tbd:
    """Minimal in-place editor for RIFF/TBDF files."""

    def __init__(self, path: Path):
        self.path = path
        self.raw = path.read_bytes()
        self._parse(self.raw)

    @classmethod
    def from_bytes(cls, raw: bytes, label: str = "<bytes>") -> "Tbd":
        obj = cls.__new__(cls)
        obj.path = Path(label)
        obj.raw = raw
        obj._parse(raw)
        return obj

    def _parse(self, raw: bytes) -> None:
        if len(raw) < 16 or raw[0:4] != b"RIFF" or raw[8:12] != b"TBDF":
            raise TbdError(f"{self.path}: not a TBDF RIFF file")
        self.chunks: list[tuple[bytes, int, int]] = []  # (id, payload_off, size)
        off = 12
        while off + 8 <= len(raw):
            cid = raw[off:off + 4]
            size = struct.unpack_from("<I", raw, off + 4)[0]
            if off + 8 + size > len(raw):
                raise TbdError(f"{self.path}: truncated chunk {cid!r}")
            self.chunks.append((cid, off + 8, size))
            off += 8 + size + (size & 1)
        if off != len(raw):
            raise TbdError(f"{self.path}: trailing bytes after last chunk ({len(raw) - off})")

    def payload(self, cid: bytes) -> tuple[int, int]:
        found = [(o, s) for c, o, s in self.chunks if c == cid]
        if len(found) != 1:
            raise TbdError(f"{self.path}: expected exactly one {cid!r} chunk, got {len(found)}")
        return found[0]

    def section_offsets(self) -> dict[str, int]:
        imp_off, imp_size = self.payload(b"IMPT")
        if imp_size < 4:
            raise TbdError(f"{self.path}: IMPT too small")
        count = struct.unpack_from("<I", self.raw, imp_off)[0]
        if 4 + count * 8 > imp_size:
            raise TbdError(f"{self.path}: IMPT count {count} exceeds chunk size")
        data_off, data_size = self.payload(b"DATA")
        out: dict[str, int] = {}
        for i in range(count):
            h, rel = struct.unpack_from("<II", self.raw, imp_off + 4 + i * 8)
            name = KEY_TO_CORP.get(h)
            if name is None:
                continue
            if rel >= data_size:
                raise TbdError(f"{self.path}: section offset {rel:#x} outside DATA")
            if name in out:
                raise TbdError(f"{self.path}: duplicate section {name}")
            out[name] = data_off + rel
        missing = [n for n in CORPS if n not in out]
        if missing:
            raise TbdError(f"{self.path}: missing corp sections {missing}")
        return out

    def read_section(self, payload_off: int) -> list[tuple[int, int, int]]:
        """Read the dense (offset, classHash, value) table."""
        rows: list[tuple[int, int, int]] = []
        pos = payload_off
        while True:
            if pos + 8 > len(self.raw):
                raise TbdError(f"{self.path}: section at {payload_off:#x} runs off end")
            h, v = struct.unpack_from("<II", self.raw, pos)
            if h == 0 and v == 0xFFFFFFFF:
                break
            if v not in RANK:
                raise TbdError(f"{self.path}: unexpected tech value {v} at {pos:#x}")
            rows.append((pos, h, v))
            pos += 8
            if len(rows) > 4096:
                raise TbdError(f"{self.path}: section at {payload_off:#x} not terminated")
        return rows


def union_value(values: list[int]) -> int:
    return max(values, key=lambda v: RANK[v])


def build_plan(path: Path) -> tuple[bytearray, dict]:
    tbd = Tbd(path)
    offsets = tbd.section_offsets()
    sections = {name: tbd.read_section(offsets[name]) for name in CORPS}

    lengths = {len(rows) for rows in sections.values()}
    if len(lengths) != 1:
        raise TbdError(f"{path}: corp sections have different lengths {sorted(lengths)}")
    orders = {name: [h for _, h, _ in rows] for name, rows in sections.items()}
    base = orders[CORPS[0]]
    if len(set(base)) != len(base):
        raise TbdError(f"{path}: duplicate class hash in a section")
    if any(order != base and set(order) != set(base) for order in orders.values()):
        raise TbdError(f"{path}: corp sections do not contain the same class set")

    orig = {name: {h: v for _, h, v in sections[name]} for name in CORPS}
    union = {h: union_value([orig[name][h] for name in CORPS]) for h in base}

    out = bytearray(tbd.raw)
    changes: dict[str, dict[str, int]] = {name: {} for name in CORPS}
    for name in CORPS:
        for pos, h, old in sections[name]:
            new = union[h]
            if old != new:
                struct.pack_into("<I", out, pos + 4, new)
                key = f"{old}->{new}"
                changes[name][key] = changes[name].get(key, 0) + 1

    meta = {
        "orders": orders,
        "orig": orig,
        "union": union,
        "chunks": [[cid.decode("latin-1"), size] for cid, _, size in tbd.chunks],
        "size": len(tbd.raw),
        "changes": changes,
    }
    return out, meta


def skeleton_digest(raw: bytes, orders: dict[str, list[int]]) -> str:
    """sha256 of the file with every tech value field zeroed (position-preserving)."""
    tbd = Tbd.from_bytes(raw)
    offsets = tbd.section_offsets()
    buf = bytearray(raw)
    for name in CORPS:
        rows = tbd.read_section(offsets[name])
        if [h for _, h, _ in rows] != orders[name]:
            raise TbdError(f"class order changed in {name}")
        for pos, _, _ in rows:
            struct.pack_into("<I", buf, pos + 4, 0)
    return hashlib.sha256(buf).hexdigest()


def class_names(src: Path) -> dict[int, str]:
    exe = src / "MFatigue.exe"
    if not exe.is_file():
        return {}
    names: dict[int, str] = {}
    for tok in set(re.findall(rb"[A-Za-z_][A-Za-z0-9_]{3,60}", exe.read_bytes())):
        try:
            s = tok.decode("ascii")
        except UnicodeDecodeError:
            continue
        names.setdefault(zono_hash(s), s)
    return names


def level_file_kind(path: Path) -> str | None:
    """Return the canonical lower-case kind for a level file, else None (case-insensitive)."""
    low = path.name.lower()
    return low if low in LEVEL_FILE_NAMES else None


def iter_level_files(src: Path):
    tbd = src / "TBD"
    for level_dir in sorted(p for p in tbd.iterdir() if p.is_dir()):
        # pick each kind once, preserving the on-disk file name/case
        for kind in LEVEL_FILE_NAMES:
            matches = [p for p in level_dir.iterdir() if p.is_file() and p.name.lower() == kind]
            if matches:
                yield matches[0]


def do_build(src: Path, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    # Start from a clean level-file set so --check's file-set assertion is meaningful.
    stale_tbd = out / "TBD"
    if stale_tbd.is_dir():
        for stale in stale_tbd.glob("*/*.tbd"):
            if level_file_kind(stale) is not None:
                stale.unlink()
    (out / ".hybrid-manifest.json").unlink(missing_ok=True)
    files = list(iter_level_files(src))
    if not files:
        print(f"error: no level techtree files under {src / 'TBD'}", file=sys.stderr)
        return 2

    manifest: dict = {"src": str(src.resolve()), "files": []}
    transitions = {name: {} for name in CORPS}
    newly: dict[str, set[int]] = {name: set() for name in CORPS}
    had_originally: dict[str, set[int]] = {name: set() for name in CORPS}
    changed = 0

    for path in files:
        probe = Tbd(path)
        imp_off, _ = probe.payload(b"IMPT")
        if struct.unpack_from("<I", probe.raw, imp_off)[0] == 0:
            # Empty container (e.g. TBD/X_09/PrebuildTechTree.tbd): nothing to patch.
            continue
        try:
            data, meta = build_plan(path)
        except TbdError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

        for name in CORPS:
            for key, count in meta["changes"][name].items():
                transitions[name][key] = transitions[name].get(key, 0) + count
            for h, value in meta["orig"][name].items():
                if value:
                    had_originally[name].add(h)
                elif meta["union"][h]:
                    newly[name].add(h)

        if bytes(data) == path.read_bytes():
            continue
        rel = path.relative_to(src).as_posix()
        target = out / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        changed += 1
        original_skeleton = skeleton_digest(path.read_bytes(), meta["orders"])
        patched_skeleton = skeleton_digest(bytes(data), meta["orders"])
        assert original_skeleton == patched_skeleton, f"{rel}: build touched non-value bytes"
        manifest["files"].append({
            "rel": rel,
            "size": meta["size"],
            "chunks": meta["chunks"],
            "orders": meta["orders"],
            "union": [[h, meta["union"][h]] for h in meta["orders"][CORPS[0]]],
            "skeleton": original_skeleton,
        })

    (out / ".hybrid-manifest.json").write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )

    names = class_names(src)
    label = lambda h: names.get(h, f"0x{h:08X}")

    print(f"files scanned: {len(files)}")
    print(f"files changed: {changed}")
    for name in CORPS:
        tr = ", ".join(f"{k}:{v}" for k, v in sorted(transitions[name].items())) or "(none)"
        print(f"{CORP_SHORT[name]}: transitions {tr}; newly available classes {len(newly[name])}")
    print("newly available per corp (any level):")
    for name in CORPS:
        print(f"  {CORP_SHORT[name]}: " + ", ".join(label(h) for h in sorted(newly[name])))
    print("cross-faction gains (never available to that corp in any original, obtained via union):")
    for name in CORPS:
        gained = sorted(newly[name] - had_originally[name])
        print(f"  {CORP_SHORT[name]}: " + (", ".join(label(h) for h in gained) or "(none)"))
    print(f"classes available to at least one corp somewhere: {len(set().union(*had_originally.values()))}")
    return 0


def do_check(out: Path) -> int:
    manifest_path = out / ".hybrid-manifest.json"
    if not manifest_path.is_file():
        print(f"error: {manifest_path} not found", file=sys.stderr)
        return 2
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    problems: list[str] = []

    expected = {entry["rel"] for entry in manifest["files"]}
    actual = {
        p.relative_to(out).as_posix()
        for p in (out / "TBD").glob("*/*.tbd")
        if level_file_kind(p) is not None
    }
    if expected != actual:
        problems.append(
            f"output file set mismatch: extra={sorted(actual - expected)} "
            f"missing={sorted(expected - actual)}"
        )

    for entry in manifest["files"]:
        rel = entry["rel"]
        path = out / rel
        if not path.is_file():
            problems.append(f"{rel}: missing")
            continue
        raw = path.read_bytes()
        if len(raw) != entry["size"]:
            problems.append(f"{rel}: size {len(raw)} != {entry['size']}")
            continue
        try:
            tbd = Tbd.from_bytes(raw, rel)
        except TbdError as exc:
            problems.append(f"{rel}: {exc}")
            continue

        chunks = [[cid.decode("latin-1"), size] for cid, _, size in tbd.chunks]
        if chunks != entry["chunks"]:
            problems.append(f"{rel}: chunk layout/sizes changed")

        offsets = tbd.section_offsets()
        union = {h: v for h, v in entry["union"]}
        for name in CORPS:
            rows = tbd.read_section(offsets[name])
            order = [h for _, h, _ in rows]
            if order != entry["orders"][name]:
                problems.append(f"{rel}: {name} class order changed")
            if len(rows) != 93:
                problems.append(f"{rel}: {name} has {len(rows)} classes (expected 93)")
            for _, h, v in rows:
                if v != union.get(h):
                    problems.append(f"{rel}: {name} class {h:08X} value {v} != union {union.get(h)}")

        try:
            digest = skeleton_digest(raw, entry["orders"])
        except TbdError as exc:
            problems.append(f"{rel}: {exc}")
            continue
        if digest != entry["skeleton"]:
            problems.append(f"{rel}: non-value bytes differ from the original")

    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        print(f"check FAILED: {len(problems)} problem(s)", file=sys.stderr)
        return 1

    print(
        f"check OK: {len(manifest['files'])} files; all three corp tables equal the "
        f"per-file union; class order, chunk sizes and every non-value byte preserved"
    )
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Metal Fatigue hybrid-tech data mod builder")
    parser.add_argument("--src", type=Path, help="original game directory (read-only)")
    parser.add_argument("--out", type=Path, help="output directory for the mod tree")
    parser.add_argument("--check", type=Path, metavar="OUT", help="verify an existing build")
    args = parser.parse_args(argv)

    if args.check is not None:
        return do_check(args.check)
    if args.src is None or args.out is None:
        parser.error("--src and --out are required unless --check is used")
    if not (args.src / "TBD").is_dir():
        print(f"error: {args.src}/TBD not found", file=sys.stderr)
        return 2
    return do_build(args.src, args.out)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
