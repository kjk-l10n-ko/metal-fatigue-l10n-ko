#!/usr/bin/env python3
"""Build Korean font banks for Metal Fatigue (bold) and rebuild the font TBDs.

Production font builder.  Adds ten CRendFont/CRendScaledFont banks holding the
2,350 KS X 1001 Hangul syllables (CP949 leads 0xB0-0xC8, trails 0xA1-0xFE) to:

  * TBD/font.tbd      -- TheFont (16 px, Galmuri14 + 1 px synthetic bold)
                         MenuFont (12 px, Galmuri11-Bold native)
  * TBD/toolbarX/Y/Z  -- ToolbarFont (9 px glyph in a 10 px cell, Galmuri9 +
                         1 px synthetic bold).  The retail ToolbarFont object is
                         copied to a uniform DATA offset (900000) and its IMPT
                         entry repointed, so one helper layout works for X/Y/Z.

No font table or header field is modified.  The exe helper identifies the
font by height (16 = TheFont, 12 = MenuFont, 9 + nonzero table['A'] =
ToolbarFont).  In particular table[0] stays 0: the Glide font constructor
walks all 256 table entries and follows every nonzero one.

Writes `<out>/font_layout.json` for patch_exe.py / test_wrap.py.

Usage:
  python3 scripts/build_font.py --src source/game --out build/stage \
          [--assets <Galmuri dir>] [--preview-dir docs/font_preview]
"""
import argparse
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tbdutil

HASH_TABLE_OFF = 0x10BFFC
TYPE_CRENDFONT = 0x3FCA843D        # hash("CRendFont")
TYPE_CRENDSCALEDFONT = 0x058EE0C7  # hash("CRendScaledFont")

BANKS = 10
SYLLABLES = 2350
DEFAULT_ASSETS = '/mnt/h/02_Workspace/40_WSL/font-libs/fonts/이민서/갈무리7'
TOOLBAR_NEW_BASE = 900000

THE = dict(name='TheFont', base=0, cell=16, grid=2, stride=16, baseline=13, xpad=1, id=1,
           magic=0x10002, type_id=TYPE_CRENDFONT, bank_name='KThe',
           bdf='Galmuri11-Bold.bdf', synthetic=False)
MENU = dict(name='MenuFont', base=52024, cell=12, grid=2, stride=16, baseline=12, xpad=0, id=2,
            magic=0x10000, type_id=TYPE_CRENDSCALEDFONT, bank_name='KMenu',
            bdf='Galmuri11-Bold.bdf', synthetic=False)
TOOL = dict(name='ToolbarFont', cell=10, grid=3, stride=11, baseline=9, xpad=0, id=3,
            magic=0x10000, type_id=TYPE_CRENDFONT, bank_name='KTool',
            bdf='Galmuri9.bdf', synthetic=True)


def load_hash_table(exe_path):
    return struct.unpack_from('<256I', Path(exe_path).read_bytes(), HASH_TABLE_OFF)


def name_hash(table, s):
    e = 0xFFFFFFFF
    for c in s.encode('latin1'):
        e = ((e >> 8) ^ table[(e ^ c) & 0xFF]) & 0xFFFFFFFF
    return e


def parse_bdf(path):
    out = {}
    cp = None
    adv = 0
    bbx = None
    rows = []
    in_bitmap = False
    for line in open(path, encoding='latin1'):
        line = line.rstrip('\n')
        if line.startswith('STARTCHAR'):
            cp = None; adv = 0; bbx = None; rows = []; in_bitmap = False
        elif line.startswith('ENCODING'):
            cp = int(line.split()[1])
        elif line.startswith('DWIDTH'):
            adv = int(line.split()[1])
        elif line.startswith('BBX'):
            bbx = tuple(int(x) for x in line.split()[1:5])
        elif line.startswith('BITMAP'):
            in_bitmap = True
        elif line.startswith('ENDCHAR'):
            if cp is not None and bbx is not None:
                out[cp] = (adv, bbx[2], bbx[3], bbx[0], bbx[1], rows)
            in_bitmap = False
        elif in_bitmap:
            rows.append(int(line.strip() or '0', 16))
    return out


def glyph_bits(g):
    adv, xoff, yoff, w, h, rows = g
    nbytes = (w + 7) // 8
    bits = []
    for y in range(h):
        row = rows[y] if y < len(rows) else 0
        bits.append([(row >> (nbytes * 8 - 1 - x)) & 1 for x in range(w)])
    return adv, xoff, yoff, w, h, bits


def draw_glyph(grid, cell, baseline, g, synthetic, xpad=0):
    adv, xoff, yoff, w, h, bits = glyph_bits(g)
    top = baseline - (yoff + h)
    for y in range(h):
        yy = top + y
        if not (0 <= yy < cell):
            continue
        for x in range(w):
            xx = xoff + x + xpad
            if 0 <= xx < cell and bits[y][x]:
                grid[yy][xx] = 0xFFFF
    if synthetic:
        # 1 px emboldening to the right: OR with the row shifted right.
        for y in range(cell):
            for x in range(cell - 1, 0, -1):
                if grid[y][x - 1]:
                    grid[y][x] = 0xFFFF
    adv = adv if adv else cell
    if synthetic:
        adv = min(adv + 1, cell)
    return min(adv + xpad, cell)


def syllable_list():
    out = []
    for lead in range(0xB0, 0xC9):
        for trail in range(0xA1, 0xFF):
            try:
                ch = bytes([lead, trail]).decode('cp949')
            except UnicodeDecodeError:
                continue
            if '\uac00' <= ch <= '\ud7a3':
                out.append((lead, trail, ch))
    assert len(out) == SYLLABLES, len(out)
    return out


def make_bank(base, glyphs, spec, bdf):
    cell = spec['cell']
    grid = spec['grid']
    stride = spec.get('stride', cell)
    xpad = spec.get('xpad', 0)
    per = grid * grid
    baseline = spec['baseline']
    n = len(glyphs)
    npages = (n + per - 1) // per
    desc_off = 28 + 1024
    pages_off = desc_off + 256 * 24
    page_size = 28 + 2048

    out = bytearray()
    out += struct.pack('<7I', *spec['header'])
    table = [0] * 256
    descs = [b'\0' * 24 for _ in range(256)]
    pages = []

    for slot in range(n):
        g = bdf.get(ord(glyphs[slot][2]))
        if g is None:
            continue
        page_i = slot // per
        cell_i = slot % per
        sx = (cell_i % grid) * stride
        sy = (cell_i // grid) * stride
        gridb = [[0] * cell for _ in range(cell)]
        adv = draw_glyph(gridb, cell, baseline, g, spec['synthetic'], xpad=xpad)
        while len(pages) <= page_i:
            pages.append([[0] * 32 for _ in range(32)])
        for yy in range(cell):
            for xx in range(cell):
                if gridb[yy][xx] and sy + yy < 32 and sx + xx < 32:
                    pages[page_i][sy + yy][sx + xx] = 0xFFFF
        doff = base + desc_off + slot * 24
        table[slot] = doff
        page_off = base + pages_off + page_i * page_size
        # Keep UVs strictly inside the padded cell to prevent bilinear bleed
        # from adjacent glyphs in the 32x32 texture page.
        descs[slot] = struct.pack('<II4f', page_off, adv,
                                  (sx + 0.25) / 32.0, (sy + 0.25) / 32.0,
                                  min((sx + adv - 0.25) / 32.0, 1.0),
                                  min((sy + cell - 0.25) / 32.0, 1.0))

    out += b''.join(struct.pack('<I', v) for v in table)
    out += b''.join(descs)
    for pi, pg in enumerate(pages):
        page_off = base + pages_off + pi * page_size
        out += struct.pack('<7I', spec['magic'], 0, 0, 32, 32, 16, page_off + 28)
        for row in pg:
            out += b''.join(struct.pack('<H', v) for v in row)
    assert len(out) == pages_off + npages * page_size, (len(out), pages_off, npages)
    return bytes(out)


def bank_cells(base, n, per):
    """OFFS cells for one bank: table entries, descriptor tex, page data offsets."""
    cells = []
    desc_off = base + 28 + 1024
    pages_off = base + 28 + 1024 + 256 * 24
    npages = (n + per - 1) // per
    for slot in range(n):
        cells.append(base + 28 + slot * 4)
        cells.append(desc_off + slot * 24)
    for pi in range(npages):
        cells.append(pages_off + pi * (28 + 2048) + 0x18)
    return cells


def append_font(chunks, out_dat, spec, syl, bdf, table, fixup, impt_add, type_add):
    first = len(out_dat)
    spec['first'] = first
    per = spec['grid'] * spec['grid']
    for bank in range(BANKS):
        glyphs = syl[bank * 256:(bank + 1) * 256]
        if not glyphs:
            continue
        base = len(out_dat)
        blob = make_bank(base, glyphs, spec, bdf)
        out_dat += blob
        while len(out_dat) & 3:
            out_dat.append(0)
        fixup.extend(bank_cells(base, len(glyphs), per))
        bank_name = '%s%02d' % (spec['bank_name'], bank)
        impt_add.append((name_hash(table, bank_name), base))
        type_add.append((spec['type_id'], base))
        print('%-12s bank %2d base %8d size %7d glyphs %d' %
              (spec['name'], bank, base, len(blob), len(glyphs)))
    return first


def build_font_tbd(src, out, table, syl, assets):
    data = (src / 'TBD/font.tbd').read_bytes()
    chunks, order = tbdutil.parse(data)
    dat = bytearray(chunks['DATA']['body'])
    if len(dat) != 98588:
        raise SystemExit('unexpected font.tbd DATA size %d' % len(dat))
    for spec in (THE, MENU):
        spec['header'] = struct.unpack_from('<7I', dat, spec['base'])

    out_dat = bytearray(dat)
    while len(out_dat) & 3:
        out_dat.append(0)
    fixup = list(tbdutil.cells(chunks))
    impt_add = []
    type_add = []
    bdfs = {}
    for spec in (THE, MENU):
        bdfs[spec['name']] = parse_bdf(Path(assets) / spec['bdf'])
        append_font(chunks, out_dat, spec, syl, bdfs[spec['name']], table,
                    fixup, impt_add, type_add)

    chunks['DATA']['body'] = bytes(out_dat)
    tbdutil.set_cells(chunks, sorted(set(fixup)))
    for ident, off in type_add:
        tbdutil.add_entry(chunks, 'TYPE', ident, off)
    for ident, off in impt_add:
        tbdutil.add_entry(chunks, 'IMPT', ident, off)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(tbdutil.build(chunks, order))
    print('wrote', out, out.stat().st_size, 'bytes; TYPE', len(tbdutil.entries(chunks, 'TYPE')),
          'IMPT', len(tbdutil.entries(chunks, 'IMPT')))
    return out_dat


def build_toolbar_tbd(src, out, table, syl, assets, letter):
    path = src / ('TBD/toolbar%s.tbd' % letter)
    data = path.read_bytes()
    chunks, order = tbdutil.parse(data)
    dat = bytearray(chunks['DATA']['body'])
    impt = dict(tbdutil.entries(chunks, 'IMPT'))
    tool_hash = name_hash(table, 'ToolbarFont')
    retail_base = impt.get(tool_hash)
    if retail_base is None:
        raise SystemExit('%s: no ToolbarFont' % path)
    hdr = struct.unpack_from('<7I', dat, retail_base)
    retail_table = struct.unpack_from('<256I', dat, retail_base + 28)
    used = [b for b in range(256) if retail_table[b]]

    # one retail page (assert), copied into the new uniform object
    pages = []
    for b in used:
        tex = struct.unpack_from('<I', dat, retail_table[b])[0]
        if tex not in pages:
            pages.append(tex)
    MAX_PAGES = 8
    if len(pages) > MAX_PAGES:
        raise SystemExit('%s: %d retail ToolbarFont pages > %d' % (path, len(pages), MAX_PAGES))
    obj = bytearray()
    obj += struct.pack('<7I', *hdr)
    tab = [0] * 256
    desc_bytes = bytearray(256 * 24)
    page_base = {tex: TOOLBAR_NEW_BASE + 7196 + i * 2076 for i, tex in enumerate(pages)}
    for b in used:
        slot = b - 0x21
        tex, adv, u0, v0, u1, v1 = struct.unpack_from('<II4f', dat, retail_table[b])
        new_desc = TOOLBAR_NEW_BASE + 1052 + slot * 24
        tab[b] = new_desc
        desc_bytes[slot * 24:slot * 24 + 24] = struct.pack(
            '<II4f', page_base[tex], adv, u0, v0, u1, v1)
    obj += b''.join(struct.pack('<I', v) for v in tab)
    obj += desc_bytes
    # copy all retail pages (padded to MAX_PAGES so the bank base is uniform)
    for tex in pages:
        page = bytearray(dat[tex:tex + 2076])
        struct.pack_into('<I', page, 0x18, page_base[tex] + 28)
        obj += page
    obj += b'\0' * ((MAX_PAGES - len(pages)) * 2076)

    if len(dat) > TOOLBAR_NEW_BASE:
        raise SystemExit('%s: DATA %d > %d' % (path, len(dat), TOOLBAR_NEW_BASE))
    out_dat = bytearray(dat)
    out_dat += b'\0' * (TOOLBAR_NEW_BASE - len(out_dat))
    out_dat += obj

    fixup = list(tbdutil.cells(chunks))
    # new object pointer cells
    for b in used:
        fixup.append(TOOLBAR_NEW_BASE + 28 + b * 4)        # table entry
        fixup.append(TOOLBAR_NEW_BASE + 1052 + (b - 0x21) * 24)  # descriptor tex
    for tex in pages:
        fixup.append(page_base[tex] + 0x18)      # page data offset

    type_id = TYPE_CRENDFONT
    for ident, off in tbdutil.entries(chunks, 'TYPE'):
        if off == retail_base:
            type_id = ident
            break

    spec = dict(TOOL)
    spec['header'] = hdr
    spec['base'] = TOOLBAR_NEW_BASE
    spec['type_id'] = type_id
    bdf = parse_bdf(Path(assets) / spec['bdf'])
    impt_add = []
    type_add = []
    first = append_font(chunks, out_dat, spec, syl, bdf, table, fixup,
                        impt_add, type_add)
    type_add.append((type_id, TOOLBAR_NEW_BASE))

    chunks['DATA']['body'] = bytes(out_dat)
    tbdutil.set_cells(chunks, sorted(set(fixup)))
    idx = next(i for i, (ident, off) in enumerate(tbdutil.entries(chunks, 'IMPT'))
               if ident == tool_hash and off == retail_base)
    tbdutil.set_entry(chunks, 'IMPT', idx, tool_hash, TOOLBAR_NEW_BASE)
    for ident, off in type_add:
        tbdutil.add_entry(chunks, 'TYPE', ident, off)
    for ident, off in impt_add:
        tbdutil.add_entry(chunks, 'IMPT', ident, off)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(tbdutil.build(chunks, order))
    print('wrote', out, out.stat().st_size, 'bytes; ToolbarFont ->', TOOLBAR_NEW_BASE,
          'bank0', first)
    return first


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True, help='game dir (contains TBD/, MFatigue.exe)')
    ap.add_argument('--out', required=True, help='stage dir (writes TBD/ and font_layout.json)')
    ap.add_argument('--assets', default=DEFAULT_ASSETS)
    ap.add_argument('--preview-dir', default=None)
    args = ap.parse_args()

    src = Path(args.src)
    out = Path(args.out)
    if not (src / 'TBD').is_dir():
        raise SystemExit('--src must be the game dir containing TBD/')
    out.mkdir(parents=True, exist_ok=True)
    table = load_hash_table(src / 'MFatigue.exe')
    syl = syllable_list()

    build_font_tbd(src, out / 'TBD/font.tbd', table, syl, args.assets)
    tool_first = None
    for letter in ('X', 'Y', 'Z'):
        tool_first = build_toolbar_tbd(src, out / ('TBD/toolbar%s.tbd' % letter),
                                       table, syl, args.assets, letter)

    layout = {'fonts': [
        dict(name='TheFont', id=THE['id'], a_off=THE['base'] + 1820,
             first=THE['first'], stride=140060, height=16),
        dict(name='MenuFont', id=MENU['id'], a_off=MENU['base'] + 1820,
             first=MENU['first'], stride=140060, height=12),
        dict(name='ToolbarFont', id=TOOL['id'], a_off=TOOLBAR_NEW_BASE + 1820,
             first=tool_first, stride=67400, height=9),
    ], 'toolbar_new_base': TOOLBAR_NEW_BASE}
    (out / 'font_layout.json').write_text(json.dumps(layout, indent=2) + '\n')
    print('layout', json.dumps(layout))

    if args.preview_dir:
        make_previews(src, out, layout, args.assets, Path(args.preview_dir))


def make_previews(src, out, layout, assets, dest):
    """Side-by-side original English vs Korean bold candidate, 4x scale."""
    from PIL import Image, ImageDraw
    dest.mkdir(parents=True, exist_ok=True)

    def cell_pixels(dat, tex, x, y):
        off = tex + 28 + (y * 32 + x) * 2
        return max(struct.unpack_from('<H', dat, off)[0] >> 8, struct.unpack_from('<H', dat, off)[0] & 0xFF)

    def strip(dat, base, glyphs, cell, scale, desc_for):
        width = sum(g[1] for g in glyphs) * scale + 8
        img = Image.new('L', (width, cell * scale + 8), 0)
        px = 4
        for ch, adv, desc in glyphs:
            if desc is None:
                px += adv * scale
                continue
            tex, dadv, u0, v0, u1, v1 = struct.unpack_from('<II4f', dat, desc)
            gx = int(round(u0 * 32)); gy = int(round(v0 * 32))
            for y in range(cell):
                for x in range(adv):
                    v = cell_pixels(dat, tex, gx + x, gy + y)
                    if v:
                        for sy in range(scale):
                            for sx in range(scale):
                                img.putpixel((px + x * scale + sx, 4 + y * scale + sy), v)
            px += adv * scale
        return img

    def ascii_glyphs(dat, base, text):
        tab = struct.unpack_from('<256I', dat, base + 28)
        outg = []
        for ch in text:
            desc = tab[ord(ch)]
            if desc:
                adv = struct.unpack_from('<I', dat, desc + 4)[0]
                outg.append((ch, adv, desc))
            else:
                outg.append((ch, 6, None))
        return outg

    def ko_glyphs(dat, spec, text):
        # use the built banks: CP949 index -> bank/slot
        outg = []
        for ch in text:
            b = ch.encode('cp949')
            idx = (b[0] - 0xB0) * 94 + (b[1] - 0xA1)
            bank, slot = idx >> 8, idx & 0xFF
            desc = spec['first'] + bank * spec['stride'] + 1052 + slot * 24
            adv = struct.unpack_from('<I', dat, desc + 4)[0]
            outg.append((ch, adv, desc))
        return outg

    src_dat = (src / 'TBD/font.tbd').read_bytes()
    sch, so = tbdutil.parse(src_dat)
    sdat = sch['DATA']['body']
    built = (out / 'TBD/font.tbd').read_bytes()
    bch, bo = tbdutil.parse(built)
    bdat = bch['DATA']['body']
    tool_src = (src / 'TBD/toolbarX.tbd').read_bytes()
    tch, to = tbdutil.parse(tool_src)
    tdat = tch['DATA']['body']
    tool_built = (out / 'TBD/toolbarX.tbd').read_bytes()
    tch2, to2 = tbdutil.parse(tool_built)
    tbdat = tch2['DATA']['body']

    jobs = [
        ('TheFont', 0, sdat, bdat, layout['fonts'][0], 'Metal Fatigue', '메탈파티그', 16),
        ('MenuFont', 52024, sdat, bdat, layout['fonts'][1], 'Tactics', '전술', 12),
        ('ToolbarFont', 5232, tdat, tbdat, layout['fonts'][2], 'Plasma', '플라스마', 10),
    ]
    scale = 4
    for name, base, sdat_, bdat_, spec, en, ko, cell in jobs:
        top = strip(sdat_, base, ascii_glyphs(sdat_, base, en), cell, scale,
                    lambda d: d)
        bot = strip(bdat_, spec['first'] if name != 'ToolbarFont' else spec['a_off'] - 1820,
                    ko_glyphs(bdat_, spec, ko), cell, scale, lambda d: d)
        # for TheFont/MenuFont ko_glyphs uses spec.first directly; base unused
        w = max(top.width, bot.width)
        img = Image.new('L', (w, 20 + top.height + 20 + bot.height + 8), 0)
        img.paste(top, (0, 16))
        img.paste(bot, (0, 16 + top.height + 20))
        d = ImageDraw.Draw(img)
        d.text((2, 1), name + '  EN', fill=255)
        d.text((2, 16 + top.height + 5), name + '  KO bold', fill=255)
        img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(dest / (name + '.png'))
        print('preview', dest / (name + '.png'))


if __name__ == '__main__':
    main()
