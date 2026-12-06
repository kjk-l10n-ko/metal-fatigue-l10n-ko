#!/usr/bin/env python3
"""Regression gate: emulate the retail word-wrap routine (0x4178B0) on the
original exe and on the patched exe with the same font/string, and compare.

Covers the three text fonts (TheFont 16 px, MenuFont 12 px, ToolbarFont 10 px
cell) and checks:
  * ASCII wrapping is byte-identical original vs patched, for several widths;
  * Korean wrapping never inserts 0x0A inside a 2-byte CP949 pair and only
    breaks at spaces.

Usage: python3 scripts/test_wrap.py [--stage build/stage] [--src source/game]
"""
import argparse
import struct
import sys
from pathlib import Path

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import *

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tbdutil

RET = 0x7FFFFFF0
STACK = 0x70000000
DATA_VA = 0x40000000
FONT_VA = 0x30000000
TEXT_VA = 0x30010000
STR_VA = 0x30030000
WRAP = 0x4178B0


def pe_sections(path):
    import pefile
    pe = pefile.PE(str(path), fast_load=True)
    raw = Path(path).read_bytes()
    out = []
    for s in pe.sections:
        data = raw[s.PointerToRawData:s.PointerToRawData + s.SizeOfRawData]
        out.append((pe.OPTIONAL_HEADER.ImageBase + s.VirtualAddress,
                    s.Misc_VirtualSize, data))
    return pe.OPTIONAL_HEADER.ImageBase, out


def load(uc, path):
    base, secs = pe_sections(path)
    for va, vs, data in secs:
        if not vs:
            continue
        size = (max(len(data), vs) + 0xFFF) & ~0xFFF
        try:
            uc.mem_map(va, size)
        except Exception:
            pass
        if data:
            uc.mem_write(va, data)
    return base


def tbd_data(path):
    ch, _ = tbdutil.parse(Path(path).read_bytes())
    return ch['DATA']['body']


def setup_font(uc, dat, base):
    """Place DATA at DATA_VA and a font object (header + 256 table) at FONT_VA."""
    uc.mem_write(DATA_VA, dat)
    hdr = dat[base:base + 28]
    tab = struct.unpack_from('<256I', dat, base + 28)
    obj = bytearray(hdr) + b'\0' * 1024
    for b in range(256):
        if tab[b]:
            struct.pack_into('<I', obj, 28 + b * 4, DATA_VA + tab[b])
    uc.mem_write(FONT_VA, bytes(obj))
    uc.mem_write(TEXT_VA, b'\0' * 0x400)
    uc.mem_write(TEXT_VA + 0x20, struct.pack('<I', FONT_VA))


def run_wrap(exe, dat, base, string, width):
    uc = Uc(UC_ARCH_X86, UC_MODE_32)
    load(uc, exe)
    uc.mem_map(DATA_VA, (max(len(dat), 0x1000) + 0x100000 + 0xFFF) & ~0xFFF)
    uc.mem_map(FONT_VA, 0x2000)
    uc.mem_map(TEXT_VA, 0x2000)
    uc.mem_map(STR_VA, 0x2000)
    uc.mem_map(STACK, 0x20000)
    setup_font(uc, dat, base)
    uc.mem_write(STR_VA, string + b'\0')
    esp = STACK + 0x10000
    esp -= 4; uc.mem_write(esp, struct.pack('<I', 0))       # arg3
    esp -= 4; uc.mem_write(esp, struct.pack('<I', width))   # arg2
    esp -= 4; uc.mem_write(esp, struct.pack('<I', STR_VA))  # arg1
    esp -= 4; uc.mem_write(esp, struct.pack('<I', RET))     # return
    uc.reg_write(UC_X86_REG_ESP, esp)
    uc.reg_write(UC_X86_REG_ECX, TEXT_VA)
    uc.reg_write(UC_X86_REG_EIP, WRAP)
    uc.emu_start(WRAP, RET, count=2_000_000)
    out = uc.mem_read(STR_VA, 0x1000)
    return bytes(out[:out.find(b'\0')])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', default='build/stage')
    ap.add_argument('--src', default='source/game')
    args = ap.parse_args()
    stage, src = Path(args.stage), Path(args.src)
    orig = src / 'MFatigue.exe'
    patched = stage / 'MFatigue.exe'

    fonts = [
        ('TheFont', stage / 'TBD/font.tbd', 0),
        ('MenuFont', stage / 'TBD/font.tbd', 52024),
        ('ToolbarFont', stage / 'TBD/toolbarX.tbd', 900000),
    ]
    ascii_strings = [
        b'Rimtech prides itself on efficient, balanced operating tactics.',
        b'It is recommended that you begin here.',
        b'Do you really wish to quit Metal Fatigue and return to Windows?',
    ]
    widths = (60, 80, 100, 120, 160, 200, 240, 300)
    ok = True
    for name, tbd, base in fonts:
        dat = tbd_data(tbd)
        for s in ascii_strings:
            for w in widths:
                a = run_wrap(orig, dat, base, s, w)
                b = run_wrap(patched, dat, base, s, w)
                if a != b:
                    ok = False
                    print('ASCII DIFF', name, w, s[:32], a, b)
        print('ASCII wrap identical', name)
        # Korean pair integrity on the patched exe
        ko_text = '림테크는 효율적이고 균형 잡힌 작전을 구사합니다. 여기서 시작하는 것을 권장합니다.'
        ko = ko_text.encode('cp949')
        for w in (80, 120, 160, 240):
            out = run_wrap(patched, dat, base, ko, w)
            try:
                dec = out.decode('cp949')
            except UnicodeDecodeError as e:
                ok = False; print('KO split', name, w, e, out); continue
            if dec.replace('\n', ' ') != ko_text:
                ok = False; print('KO chars changed', name, w, repr(dec))
            if w < 240 and '\n' not in dec:
                ok = False; print('KO no wrap', name, w, dec)
        print('KO pair integrity', name)
    print('TEST_WRAP', 'OK' if ok else 'FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
