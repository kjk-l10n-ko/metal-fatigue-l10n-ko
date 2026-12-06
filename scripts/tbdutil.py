#!/usr/bin/env python3
"""Minimal TBDF (RIFF) reader/writer + string repointer.

Used by the Metal Fatigue Korean spike.  All offsets are DATA-relative, as in
the game loader.  A string is replaced by appending the new bytes at the end
of DATA and repointing every table entry / OFFS cell that referenced the old
offset.  No bytes are shifted, so no relocation is needed.
"""
import struct


def parse(data):
    if data[:4] != b'RIFF' or data[8:12] != b'TBDF':
        raise ValueError('not a TBDF file')
    pos = 12
    chunks = {}
    order = []
    while pos + 8 <= len(data):
        cid = data[pos:pos + 4].decode('latin1')
        sz = struct.unpack_from('<I', data, pos + 4)[0]
        chunks[cid] = {'body': data[pos + 8:pos + 8 + sz], 'size': sz}
        order.append(cid)
        pos += 8 + sz + (sz & 1)
    return chunks, order


def build(chunks, order):
    out = bytearray(b'RIFF\0\0\0\0TBDF')
    for cid in order:
        b = chunks[cid]['body']
        out += cid.encode('latin1') + struct.pack('<I', len(b)) + b
        if len(b) & 1:
            out += b'\0'
    out[4:8] = struct.pack('<I', len(out) - 8)
    return bytes(out)


def entries(chunks, tab):
    if tab not in chunks:
        return []
    b = chunks[tab]['body']
    n = struct.unpack_from('<I', b, 0)[0]
    return [struct.unpack_from('<II', b, 4 + i * 8) for i in range(n)]


def set_entry(chunks, tab, i, ident, off):
    b = bytearray(chunks[tab]['body'])
    struct.pack_into('<II', b, 4 + i * 8, ident, off)
    chunks[tab]['body'] = bytes(b)


def add_entry(chunks, tab, ident, off):
    ents = entries(chunks, tab)
    ents.append((ident, off))
    b = struct.pack('<I', len(ents))
    for ident, off in ents:
        b += struct.pack('<II', ident, off)
    b += b'\0' * 32
    chunks[tab]['body'] = b


def cells(chunks):
    b = chunks['OFFS']['body']
    n = struct.unpack_from('<I', b, 0)[0]
    return [struct.unpack_from('<I', b, 4 + i * 4)[0] for i in range(n)]


def set_cells(chunks, cells):
    b = struct.pack('<I', len(cells)) + b''.join(struct.pack('<I', c) for c in cells) + b'\0' * 32
    chunks['OFFS']['body'] = b


def set_cell(chunks, i, off):
    b = bytearray(chunks['OFFS']['body'])
    struct.pack_into('<I', b, 4 + i * 4, off)
    chunks['OFFS']['body'] = bytes(b)


def cstr(dat, off):
    end = dat.find(b'\0', off)
    if end < 0:
        end = len(dat)
    return dat[off:end]


def find_refs(chunks, target):
    """All places that point at DATA+target."""
    refs = []
    for tab in ('TYPE', 'IMPT', 'EXPT'):
        for i, (ident, off) in enumerate(entries(chunks, tab)):
            if off == target:
                refs.append((tab, i))
    dat = chunks['DATA']['body']
    for i, cell in enumerate(cells(chunks)):
        if cell + 4 <= len(dat) and struct.unpack_from('<I', dat, cell)[0] == target:
            refs.append(('OFFS', i))
    return refs


def append_bytes(chunks, payload):
    dat = bytearray(chunks['DATA']['body'])
    while len(dat) & 3:
        dat.append(0)
    off = len(dat)
    dat += payload
    chunks['DATA']['body'] = bytes(dat)
    return off


def repoint(chunks, old, new):
    for tab, i in find_refs(chunks, old):
        if tab == 'OFFS':
            cell = cells(chunks)[i]
            dat = bytearray(chunks['DATA']['body'])
            struct.pack_into('<I', dat, cell, new)
            chunks['DATA']['body'] = bytes(dat)
        else:
            ident, _ = entries(chunks, tab)[i]
            set_entry(chunks, tab, i, ident, new)


def replace_string(data, old_text, new_text, encoding='cp949'):
    """Replace a NUL-terminated string, returning (new_bytes, report).

    old_text/new_text are bytes or str (str is encoded with `encoding`).
    Raises if the old string is not found or has no references (callers can
    fall back to an in-place patch in that case).
    """
    chunks, order = parse(data)
    dat = chunks['DATA']['body']
    if isinstance(old_text, str):
        old_text = old_text.encode(encoding)
    target = dat.find(old_text + b'\0')
    if target < 0:
        raise ValueError('string not found: %r' % old_text[:60])
    refs = find_refs(chunks, target)
    if not refs:
        raise ValueError('string has no table/OFFS reference: %r' % old_text[:60])
    if isinstance(new_text, str):
        new_text = new_text.encode(encoding)
    new_off = append_bytes(chunks, new_text + b'\0')
    repoint(chunks, target, new_off)
    return build(chunks, order), {'old': target, 'new': new_off, 'refs': refs}


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print('usage: tbdutil.py FILE  (prints chunk summary)')
        sys.exit(1)
    data = open(sys.argv[1], 'rb').read()
    ch, order = parse(data)
    print('chunks', order)
    for c in order:
        print(' ', c, ch[c]['size'])
    for tab in ('TYPE', 'IMPT', 'EXPT'):
        print(tab, len(entries(ch, tab)))
    print('OFFS', len(cells(ch)))
