#!/usr/bin/env python3
"""Patch MFatigue.exe + GlideRendEng.dll for CP949 (KS X 1001) Hangul.

Five glyph-lookup loops are 4-byte `mov reg,[font+idx*4+0x1c]` instructions.
A 5-byte call overwrites one byte of the following 2-byte instruction, so each
site calls a trampoline that re-executes it and jumps back to site+6.

Font identification uses the font's height: 16 = TheFont, 12 = MenuFont,
9 + nonzero table['A'] = ToolbarFont; other heights fall back to the original
single-byte path.  No font table or header field is modified (the Glide font
constructor walks all 256 table entries, so table[0] stays 0).

Usage:
  python3 scripts/patch_exe.py --src <game or stage dir> --out <stage dir>
"""
import argparse
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_font import load_hash_table, name_hash  # noqa: E402

IMAGE_BASE = 0x400000
DLL_BASE = 0x10000000
DESC_TABLE_OFF = 1052
TABLE_OFF_IN_SECTION = 0x400
DEFAULT_LAYOUT = [
    dict(name='TheFont', id=1, a_off=1820, first=98588, stride=140060),
    dict(name='MenuFont', id=2, a_off=53844, first=1391236, stride=140060),
    dict(name='ToolbarFont', id=3, a_off=901820, first=923804, stride=67400),
]

SITES_EXE = [
    (0x17733, 'center', 'cmp ecx, ebx', 0x417739),
    (0x17859, 'measure', 'test eax, eax', 0x41785F),
    (0x17930, 'wrap', 'test ecx, ecx', 0x417936),
]
SITES_DLL = [
    (0xA703, 'draw', 0x1000A709),
    (0xAE06, 'draw_scaled', 0x1000AE0C),
]

# The TBD resource pool is one fixed GlobalAlloc block set up at 0x40D280
# (push size / lea ecx,[eax+size-0xC]). The Hangul banks in font.tbd and
# toolbar*.tbd push 8-player maps past the retail 0x1150000 bytes:
# "Out of TBD memory!" -> exit(1). Grow it by 16 MB.
TBD_POOL_OLD = 0x1150000
TBD_POOL_NEW = 0x2150000
TBD_POOL_SITES = [(0xD281, 0), (0xD293, -0xC)]   # (rva of imm32/disp32, delta from size)

BASE_ESP = {'draw': 0x10, 'measure': 0x18, 'wrap': 0x14, 'center': 0x04}
OUT_ESP = {'draw': 0x04, 'measure': 0x1C, 'wrap': 0x18, 'center': 0x18}
ADV_ESP = {'draw': 0x00, 'measure': 0x14, 'wrap': 0x04, 'center': 0x14}
CHAR_ESP = {'draw': 0x1C, 'measure': 0x1C, 'wrap': 0x18, 'center': 0x18}
TRAIL_ESP = {'draw': 0x00, 'measure': 0x14, 'wrap': 0x04, 'center': 0x14}


def asm(text, addr):
    from keystone import Ks, KS_ARCH_X86, KS_MODE_32
    ks = Ks(KS_ARCH_X86, KS_MODE_32)
    code, _ = ks.asm(text, addr=addr)
    return bytes(code)


def helper_asm(name, base_esp, out_esp, adv_esp, char_esp, trail_esp, table_va):
    return f"""
        pushad
        movzx eax, byte ptr [esp + {char_esp}]
        cmp eax, 0xB0
        jb .normal
        cmp eax, 0xC8
        ja .normal
        mov edx, dword ptr [esp + {trail_esp}]
        movzx ebx, byte ptr [edx]
        cmp ebx, 0xA1
        jb .normal
        cmp ebx, 0xFE
        ja .normal
        sub eax, 0xB0
        imul eax, eax, 94
        sub ebx, 0xA1
        add eax, ebx
        mov ecx, dword ptr [esp + {base_esp}]
        mov ebx, dword ptr [ecx + 0x10]
        cmp ebx, 16
        je .the
        cmp ebx, 12
        je .menu
        cmp ebx, 9
        jne .normal
        cmp dword ptr [ecx + 0x120], 0
        je .normal
        mov esi, {table_va + 36:#x}
        jmp .calc
    .the:
        mov esi, {table_va + 12:#x}
        jmp .calc
    .menu:
        mov esi, {table_va + 24:#x}
    .calc:
        mov edi, dword ptr [ecx + 0x120]
        sub edi, dword ptr [esi]
        mov ebx, eax
        shr ebx, 8
        imul ebx, dword ptr [esi + 8]
        add ebx, dword ptr [esi + 4]
        add ebx, edi
        add ebx, {DESC_TABLE_OFF}
        and eax, 0xFF
        imul eax, eax, 24
        add eax, ebx
        mov dword ptr [esp + {out_esp}], eax
        inc dword ptr [esp + {adv_esp}]
        popad
        ret
    .normal:
        mov ecx, dword ptr [esp + {base_esp}]
        mov eax, dword ptr [esp + {char_esp}]
        mov eax, dword ptr [ecx + eax*4 + 0x1C]
        mov dword ptr [esp + {out_esp}], eax
        popad
        ret
    """


def build_section(sec_va, layout):
    table_va = sec_va + TABLE_OFF_IN_SECTION
    code = b''
    offsets = {}
    for name in ('draw', 'measure', 'wrap', 'center'):
        offsets[name] = len(code)
        text = helper_asm(name, BASE_ESP[name], OUT_ESP[name], ADV_ESP[name],
                          CHAR_ESP[name], TRAIL_ESP[name], table_va)
        code += asm(text, sec_va + offsets[name])
    assert len(code) <= TABLE_OFF_IN_SECTION, len(code)
    code += b'\0' * (TABLE_OFF_IN_SECTION - len(code))
    table = [b'\0' * 12]
    for ent in layout:
        table.append(struct.pack('<III', ent['a_off'], ent['first'], ent['stride']))
    code += b''.join(table)
    for site, name, insn, target in SITES_EXE:
        key = 'tramp_' + name
        offsets[key] = len(code)
        code += asm(f"""
            call 0x{sec_va + offsets[name]:08X}
            add esp, 4
            {insn}
            jmp {target:#x}
        """, sec_va + offsets[key])
    return code, offsets


def build_dll_tramps(sec_va, iat_va, export_rva, helper_va, targets):
    blob = b''
    offsets = {}
    cur = sec_va
    for name, target in targets:
        eip_va = cur + 8
        delta = iat_va - eip_va
        text = f"""
            push eax
            push ecx
            push edx
            call .eip
        .eip:
            pop edx
            mov esi, dword ptr [edx + {delta}]
            sub esi, {export_rva}
            add esi, {helper_va}
            pop edx
            pop ecx
            pop eax
            call esi
            add esp, 4
            cmp esi, ecx
            jmp {target:#x}
        """
        offsets[name] = cur - sec_va
        code = asm(text, cur)
        blob += code
        cur += len(code)
    return blob, offsets


def align(x, a):
    return (x + a - 1) // a * a


def parse_pe(raw):
    e = struct.unpack_from('<I', raw, 0x3C)[0]
    opt = e + 0x18
    nsec = struct.unpack_from('<H', raw, e + 6)[0]
    optsz = struct.unpack_from('<H', raw, e + 0x14)[0]
    st = opt + optsz
    secs = []
    for i in range(nsec):
        o = st + i * 40
        vs, va, rs, rp = struct.unpack_from('<IIII', raw, o + 8)
        secs.append(dict(name=raw[o:o + 8].rstrip(b'\0'), vs=vs, va=va, rs=rs, rp=rp))
    return dict(raw=raw, e=e, opt=opt, nsec=nsec, st=st, secs=secs,
                imagebase=struct.unpack_from('<I', raw, opt + 0x1C)[0],
                sealign=struct.unpack_from('<I', raw, opt + 0x20)[0],
                filealign=struct.unpack_from('<I', raw, opt + 0x24)[0],
                sizeheaders=struct.unpack_from('<I', raw, opt + 0x3C)[0],
                dllchar=struct.unpack_from('<H', raw, opt + 0x46)[0])


def rva_to_off(pe, rva):
    for s in pe['secs']:
        if s['va'] <= rva < s['va'] + max(s['vs'], s['rs']):
            return s['rp'] + (rva - s['va'])
    raise ValueError('rva %x not mapped' % rva)


def plan_section(pe):
    last = pe['secs'][-1]
    return align(last['va'] + max(last['vs'], last['rs']), pe['sealign'])


def write_with_section(in_path, out_path, data, patches, chars, name):
    raw = Path(in_path).read_bytes()
    pe = parse_pe(raw)
    new_va = plan_section(pe)
    new_raw = align(len(raw), pe['filealign'])
    size = align(len(data), pe['filealign'])
    hdr_off = pe['st'] + pe['nsec'] * 40
    assert hdr_off + 40 <= pe['sizeheaders']
    out = bytearray(raw)
    if len(out) < new_raw:
        out += b'\0' * (new_raw - len(out))
    out += data
    out += b'\0' * (size - len(data))
    hdr = bytearray(40)
    hdr[0:8] = name.ljust(8, b'\0')
    struct.pack_into('<IIII', hdr, 8, len(data), new_va, size, new_raw)
    struct.pack_into('<I', hdr, 36, chars)
    out[hdr_off:hdr_off + 40] = hdr
    struct.pack_into('<H', out, pe['e'] + 6, pe['nsec'] + 1)
    struct.pack_into('<I', out, pe['opt'] + 0x38, align(new_va + len(data), pe['sealign']))
    struct.pack_into('<H', out, pe['opt'] + 0x46, pe['dllchar'] & ~0x40)
    for rva, blob in patches:
        off = rva_to_off(pe, rva)
        out[off:off + len(blob)] = blob
    Path(out_path).write_bytes(out)
    return new_va, pe


def has_section(pe, name):
    return any(s['name'] == name for s in pe['secs'])


def pick(src, fallback, name):
    p = src / name
    if p.exists():
        return p
    q = fallback / name
    if q.exists():
        return q
    raise SystemExit('missing %s (looked in %s and %s)' % (name, src, fallback))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--fallback', default=str(HERE.parent / 'source/game'))
    ap.add_argument('--only', default=None)
    args = ap.parse_args()
    src, out = Path(args.src), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    fallback = Path(args.fallback)

    layout_path = out / 'font_layout.json'
    layout = json.loads(layout_path.read_text())['fonts'] if layout_path.exists() else DEFAULT_LAYOUT
    layout = sorted(layout, key=lambda e: e['id'])
    assert [e['id'] for e in layout] == list(range(1, len(layout) + 1)), layout

    exe = pick(src, fallback, 'MFatigue.exe')
    dll = pick(src, fallback, 'GlideRendEng.dll')
    only = set(args.only.split(',')) if args.only else None
    sites_exe = [x for x in SITES_EXE if only is None or x[1] in only]
    sites_dll = [x for x in SITES_DLL if only is None or x[1] in only]

    raw_exe = exe.read_bytes()
    pe = parse_pe(raw_exe)
    if has_section(pe, b'.kfont'):
        raise SystemExit('%s already patched (.kfont); pass the pristine or adapter exe' % exe)
    sec_va = pe['imagebase'] + plan_section(pe)
    blob, offs = build_section(sec_va, layout)
    assert len(blob) <= 0x1000, len(blob)
    patches = []
    for rva, name, insn, target in sites_exe:
        rel = (sec_va + offs['tramp_' + name]) - (IMAGE_BASE + rva + 5)
        patches.append((rva, b'\xE8' + struct.pack('<i', rel)))
    for rva, delta in TBD_POOL_SITES:
        off = rva_to_off(pe, rva)
        old = struct.unpack_from('<I', raw_exe, off)[0]
        assert old == TBD_POOL_OLD + delta, 'TBD pool site %X: %08X' % (rva, old)
        patches.append((rva, struct.pack('<I', TBD_POOL_NEW + delta)))
    # Register CAlienGenericArm button (0x00573B70) in the NULL-terminated
    # Robot Part Factory button list at 0x512D08..0x512DD0 (0x512DD4 is 0 padding).
    # Invisible unless techtree.tbd unlocks CAlienGenericArm (value > 0).
    btn_off = rva_to_off(pe, 0x112DD0)
    assert raw_exe[btn_off:btn_off + 8] == b'\x00' * 8, 'factory button tail not zero'
    patches.append((0x112DD0, struct.pack('<I', 0x00573B70)))
    write_with_section(str(exe), str(out / 'MFatigue.exe'), blob, patches,
                       chars=0xE0000020, name=b'.kfont')
    print('exe section VA %08X, %d bytes' % (sec_va, len(blob)))

    dpe = parse_pe(dll.read_bytes())
    if has_section(dpe, b'.kstub'):
        raise SystemExit('%s already patched (.kstub); pass the pristine DLL' % dll)
    dll_va = DLL_BASE + plan_section(dpe)
    iat_va = 0x1002E1C0
    export_rva = 0x8300
    helper_va = sec_va + offs['draw'] - IMAGE_BASE
    targets = []
    if any(rva == 0xA703 for rva, _, _ in sites_dll):
        targets.append(('draw', 0x1000A709))
    if any(rva == 0xAE06 for rva, _, _ in sites_dll):
        targets.append(('draw_scaled', 0x1000AE0C))
    stub, doffs = build_dll_tramps(dll_va, iat_va, export_rva, helper_va, targets)
    dpatches = []
    for rva, name, target in sites_dll:
        tname = 'draw' if rva == 0xA703 else 'draw_scaled'
        rel = (dll_va + doffs[tname]) - (DLL_BASE + rva + 5)
        dpatches.append((rva, b'\xE8' + struct.pack('<i', rel)))
    write_with_section(str(dll), str(out / 'GlideRendEng.dll'), stub, dpatches,
                       chars=0x60000020, name=b'.kstub')
    print('DLL stub VA %08X; helper %08X' % (dll_va, helper_va))


if __name__ == '__main__':
    main()
