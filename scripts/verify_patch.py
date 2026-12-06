#!/usr/bin/env python3
"""Static pre-launch gate for the Korean font/exe patch (no game launch).

Checks:
  * font.tbd banks, table[0]==0, every table entry's page validity
    (the Glide constructor walk), OFFS sorted/unique, page headers;
  * toolbarX/Y/Z uniform ToolbarFont object (offset 900000), its IMPT entry,
    table[0]==0, bank offsets and page headers;
  * layout JSON vs actual IMPT offsets;
  * .kfont section, the three exe call sites, the helper font table;
  * .kstub section and the two DLL call sites.

Usage: python3 scripts/verify_patch.py [--stage build/stage] [--src source/game]
"""
import argparse
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tbdutil
import patch_exe
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
import pefile

md = Cs(CS_ARCH_X86, CS_MODE_32)
ok = True


def bad(*a):
    global ok
    ok = False
    print('BAD', *a)


def page_ok(dat, tex):
    if not (0 <= tex <= len(dat) - 28):
        return False
    m, a, b, w, h, bpp = struct.unpack_from('<6I', dat, tex)
    return m in (0x10000, 0x10002) and (w, h, bpp) == (32, 32, 16)


def check_font_table(dat, base, label):
    """Every nonzero table entry must point to a descriptor whose page is valid.
    This mirrors the renderer constructor's pass over all 256 entries."""
    tab = struct.unpack_from('<256I', dat, base + 28)
    for b, entry in enumerate(tab):
        if not entry:
            continue
        if not (0 <= entry <= len(dat) - 24):
            bad('table entry out of DATA', label, b, hex(entry))
            continue
        page = struct.unpack_from('<I', dat, entry)[0]
        if not page_ok(dat, page):
            bad('table entry page invalid', label, b, hex(entry), hex(page))


def load_layout(stage):
    return {e['name']: e for e in json.loads((stage / 'font_layout.json').read_text())['fonts']}


def hash_table(src):
    raw = (src / 'MFatigue.exe').read_bytes()
    return struct.unpack_from('<256I', raw, 0x10bffc)


def nh(tbl, s):
    e = 0xFFFFFFFF
    for c in s.encode():
        e = ((e >> 8) ^ tbl[(e ^ c) & 0xff]) & 0xFFFFFFFF
    return e


def check_site(path, pe, rva, target):
    raw = Path(path).read_bytes()
    sec = [s for s in pe.sections
           if s.VirtualAddress <= rva < s.VirtualAddress + max(s.Misc_VirtualSize, s.SizeOfRawData)][0]
    fo = sec.PointerToRawData + rva - sec.VirtualAddress
    bb = raw[fo:fo + 5]
    if bb[0] != 0xE8:
        bad('site not call', hex(rva), bb.hex())
        return
    rel = struct.unpack('<i', bb[1:5])[0]
    got = (pe.OPTIONAL_HEADER.ImageBase + rva + 5 + rel) & 0xFFFFFFFF
    if got != target:
        bad('site target', hex(rva), hex(got), hex(target))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', default='build/stage')
    ap.add_argument('--src', default='source/game')
    args = ap.parse_args()
    stage, src = Path(args.stage), Path(args.src)
    layout = load_layout(stage)
    tbl = hash_table(src)

    # ---- font.tbd ----
    font = (stage / 'TBD/font.tbd').read_bytes()
    fch, _ = tbdutil.parse(font)
    fdat = fch['DATA']['body']
    fimpt = dict(tbdutil.entries(fch, 'IMPT'))
    for name, key in (('TheFont', 'TheFont'), ('MenuFont', 'MenuFont')):
        first = fimpt.get(nh(tbl, 'KThe00' if name == 'TheFont' else 'KMenu00'))
        if first != layout[name]['first']:
            bad('font first', name, first, layout[name]['first'])
    check_font_table(fdat, 0, 'TheFont')
    check_font_table(fdat, 52024, 'MenuFont')
    for name, bank in (('TheFont', 'KThe'), ('MenuFont', 'KMenu')):
        for b in range(10):
            check_font_table(fdat, layout[name]['first'] + b * layout[name]['stride'],
                             '%s bank%d' % (name, b))
    for name, base, bank, nm in (('TheFont', 0, 'KThe', 1), ('MenuFont', 52024, 'KMenu', 2)):
        if struct.unpack_from('<I', fdat, base + 28)[0] != 0:
            bad('base font table[0] nonzero (constructor would follow it)', name)
        tex = struct.unpack_from('<I', fdat, base + 1820)[0]
        if not page_ok(fdat, tex):
            bad('retail A desc', name, hex(tex))
        h = struct.unpack_from('<I', fdat, base + 0x10)[0]
        if h != layout[name]['height']:
            bad('height signature', name, h, layout[name]['height'])
        if struct.unpack_from('<I', fdat, base + 0x120)[0] == 0:
            bad('table A zero', name)
        for b in range(10):
            off = fimpt.get(nh(tbl, '%s%02d' % (bank, b)))
            want = layout[name]['first'] + b * layout[name]['stride']
            if off != want:
                bad('bank IMPT', name, b, off, want)
        tex0 = struct.unpack_from('<I', fdat, layout[name]['first'] + 1052)[0]
        if not page_ok(fdat, tex0):
            bad('bank page', name, hex(tex0))
    cells = tbdutil.cells(fch)
    if cells != sorted(cells) or len(cells) != len(set(cells)):
        bad('font OFFS not sorted/unique', len(cells))
    print('font.tbd:', len(font), 'bytes,', len(cells), 'OFFS cells,', len(fimpt), 'IMPT')

    # ---- toolbar X/Y/Z ----
    for letter in ('X', 'Y', 'Z'):
        path = stage / ('TBD/toolbar%s.tbd' % letter)
        data = path.read_bytes()
        ch, _ = tbdutil.parse(data)
        dat = ch['DATA']['body']
        impt = dict(tbdutil.entries(ch, 'IMPT'))
        tool = impt.get(nh(tbl, 'ToolbarFont'))
        if tool != 900000:
            bad('ToolbarFont IMPT', letter, tool)
        first = impt.get(nh(tbl, 'KTool00'))
        if first != layout['ToolbarFont']['first']:
            bad('toolbar first', letter, first, layout['ToolbarFont']['first'])
        if struct.unpack_from('<I', dat, 900000 + 28)[0] != 0:
            bad('toolbar table[0] nonzero', letter)
        if struct.unpack_from('<I', dat, 900000 + 28 + 0x41 * 4)[0] != 901820:
            bad('toolbar A', letter)
        if struct.unpack_from('<I', dat, 900000 + 0x10)[0] != 9:
            bad('toolbar height', letter)
        if struct.unpack_from('<I', dat, 900000 + 0x120)[0] == 0:
            bad('toolbar table A zero', letter)
        check_font_table(dat, 900000, 'ToolbarFont ' + letter)
        for b in range(10):
            check_font_table(dat, layout['ToolbarFont']['first'] + b * 67400,
                             'Toolbar bank%d %s' % (b, letter))
        for b in range(10):
            off = impt.get(nh(tbl, 'KTool%02d' % b))
            want = layout['ToolbarFont']['first'] + b * 67400
            if off != want:
                bad('toolbar bank', letter, b, off, want)
        for i in range(8):
            tex = 900000 + 7196 + i * 2076
            if struct.unpack_from('<I', dat, tex)[0] and not page_ok(dat, tex):
                bad('toolbar page', letter, i, hex(tex))
        cells = tbdutil.cells(ch)
        if cells != sorted(cells) or len(cells) != len(set(cells)):
            bad('toolbar OFFS not sorted/unique', letter)
        print('toolbar%s.tbd:' % letter, len(data), 'bytes,', len(cells), 'OFFS,', len(impt), 'IMPT')

    # ---- exe ----
    exe = stage / 'MFatigue.exe'
    pe = pefile.PE(str(exe))
    sec = pe.sections[-1]
    kva = pe.OPTIONAL_HEADER.ImageBase + sec.VirtualAddress
    if sec.Name.rstrip(b'\0') != b'.kfont':
        bad('exe section name')
    if not (sec.Characteristics & 0x20000000 and sec.Characteristics & 0x80000000):
        bad('exe section not exec/write', hex(sec.Characteristics))
    blob = sec.get_data()[:sec.Misc_VirtualSize]
    print('exe .kfont VA', hex(kva), 'size', len(blob), 'SizeOfImage', hex(pe.OPTIONAL_HEADER.SizeOfImage))
    layout_list = [layout[n] for n in ('TheFont', 'MenuFont', 'ToolbarFont')]
    _, offs = patch_exe.build_section(kva, layout_list)
    check_site(exe, pe, 0x17733, kva + offs['tramp_center'])
    check_site(exe, pe, 0x17859, kva + offs['tramp_measure'])
    check_site(exe, pe, 0x17930, kva + offs['tramp_wrap'])
    # helper layout table at .kfont+0x400: dummy + id 1..N
    n = len(layout)
    for i, name in enumerate(('TheFont', 'MenuFont', 'ToolbarFont'), start=1):
        a, f, s = struct.unpack_from('<III', blob, 0x400 + i * 12)
        e = layout[name]
        if (a, f, s) != (e['a_off'], e['first'], e['stride']):
            bad('helper table', name, (a, f, s), (e['a_off'], e['first'], e['stride']))
    starts = [i.address for i in md.disasm(blob, kva) if i.mnemonic in ('pushal', 'pushad')]
    if len(starts) != 4:
        bad('helper count', len(starts))
    for rva, delta in patch_exe.TBD_POOL_SITES:
        got = pe.get_dword_at_rva(rva)
        if got != patch_exe.TBD_POOL_NEW + delta:
            bad('TBD pool size at', hex(rva), hex(got))

    # ---- dll ----
    dll = stage / 'GlideRendEng.dll'
    dpe = pefile.PE(str(dll))
    dsec = dpe.sections[-1]
    dva = dpe.OPTIONAL_HEADER.ImageBase + dsec.VirtualAddress
    if dsec.Name.rstrip(b'\0') != b'.kstub':
        bad('dll section name')
    print('dll .kstub VA', hex(dva), 'size', hex(dsec.Misc_VirtualSize),
          'SizeOfImage', hex(dpe.OPTIONAL_HEADER.SizeOfImage))
    check_site(dll, dpe, 0xA703, dva)
    check_site(dll, dpe, 0xAE06, dva + 0x2A)

    print('STATIC CHECK', 'OK' if ok else 'FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
