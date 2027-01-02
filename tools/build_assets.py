#!/usr/bin/env python3
"""Normalize user textures and generate matching 9x9-style textures for SoloCraft.

User block textures: 1200x1200 canvas, actual texture is a 108x108 crop
(9 logical pixels x 12). Coal is an irregular item sprite.
Generated textures follow the same rules: 9x9 logical pixels, 2-4 flat
colors, no gradients/outlines, sparse single-pixel noise.
"""
import os, sys, json, base64, io
from PIL import Image

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/workspace/solocraft')
SRC = os.path.join(ROOT, 'textures')
NORM = os.path.join(ROOT, 'assets-normalized')
GEN = os.path.join(ROOT, 'assets-generated')
os.makedirs(NORM, exist_ok=True)
os.makedirs(GEN, exist_ok=True)

# --- normalize user textures: crop alpha bbox ---
for name in sorted(os.listdir(SRC)):
    if not name.endswith('.png'):
        continue
    im = Image.open(os.path.join(SRC, name)).convert('RGBA')
    bbox = im.getchannel('A').getbbox()
    crop = im.crop(bbox) if bbox else im
    crop.save(os.path.join(NORM, name))
    print('normalized', name, im.size, '->', crop.size)

# --- generated textures in the same 9x9 style ---
# Each texture: palette dict char->hex, rows of 9 chars.
def tex(palette, rows):
    assert len(rows) == 9 and all(len(r) == 9 for r in rows), rows
    im = Image.new('RGBA', (9, 9))
    px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            c = palette[ch]
            if c is None:
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) + (255,)
    return im.resize((108, 108), Image.NEAREST)

GENERATED = {
    # log side: brown base, darker vertical streaks (like bomb stripes but organic)
    '原木.png': ({'.': '#8a5a2b', 'd': '#6e451f', 'l': '#a06a35'}, [
        '.d..d..l.',
        '.d..d....',
        'ld..d..d.',
        '.d..l..d.',
        '.d..d..d.',
        '.d..d....',
        '.l..d..d.',
        '.d..d..l.',
        '.d..d..d.',
    ]),
    # log top: rings
    '原木頂.png': ({'.': '#c9a35f', 'd': '#8a5a2b'}, [
        'ddddddddd',
        'd.......d',
        'd.ddddd.d',
        'd.d...d.d',
        'd.d.d.d.d',
        'd.d...d.d',
        'd.ddddd.d',
        'd.......d',
        'ddddddddd',
    ]),
    # leaves: two greens, sparse dark holes
    '樹葉.png': ({'.': '#1e9e3a', 'd': '#14702a', 'l': '#35c24f'}, [
        '.d..l..d.',
        '..d...d..',
        'l..d.l...',
        '.d...d.l.',
        '...l..d..',
        'd..d...l.',
        '..l..d...',
        '.d...l.d.',
        '...d..d..',
    ]),
    # planks: horizontal boards with seams + nail pixels
    '木板.png': ({'.': '#c9a35f', 'd': '#a37f42', 'l': '#dbb878'}, [
        '....l....',
        '.d.....d.',
        'ddddddddd',
        '..l......',
        '.....d...',
        'ddddddddd',
        '....l..d.',
        '.d.......',
        'ddddddddd',
    ]),
    # glass: pale cyan, white diagonal streak, mostly light
    '玻璃.png': ({'.': '#cfeef2', 'w': '#ffffff', 'd': '#9fd4dc'}, [
        'ddddddddd',
        'd....w..d',
        'd...w...d',
        'd..w....d',
        'd.w.....d',
        'dw......d',
        'd.......d',
        'd.......d',
        'ddddddddd',
    ]),
    # coal ore: stone base (#b4b4b4/#999799 from user stone) + black clusters
    '煤礦石.png': ({'.': '#b4b4b4', 'd': '#999799', 'k': '#212121'}, [
        '.d..kk...',
        '....kk.d.',
        '..d......',
        '.kk...d..',
        '.kk......',
        '....d.kk.',
        '.d....kk.',
        '...d.....',
        '..d...d..',
    ]),
    # grass side: dirt with green top rows (dirt palette from user texture)
    '草側面.png': ({'.': '#9c5a3c', 'g': '#00bf36', 'd': '#22b14c', 's': '#b4b4b4'}, [
        'ggggggggg',
        'gdgdgdgdg',
        '.g..g..g.',
        '....s....',
        '.s.......',
        '......s..',
        '..s......',
        '.......s.',
        '....s....',
    ]),
    # water: two blues, sparse light pixels
    '水.png': ({'.': '#2b7de0', 'l': '#5aa7f0', 'd': '#1d63bd'}, [
        '..l...d..',
        '....l....',
        '.d....l..',
        '...l.....',
        'l.....d..',
        '....l....',
        '.d....l..',
        '...l..d..',
        '..l......',
    ]),
    # brick: red bricks, pale mortar
    '磚塊.png': ({'.': '#b23a2e', 'm': '#d8cfc4', 'd': '#93301f'}, [
        '....m....',
        '.d..m..d.',
        'mmmmmmmmm',
        '..m....m.',
        '..m.d..m.',
        'mmmmmmmmm',
        '....m....',
        '.d..m....',
        'mmmmmmmmm',
    ]),
    # snow: near white, pale blue noise
    '雪.png': ({'.': '#ffffff', 'd': '#dcebf5'}, [
        '....d....',
        '.d.......',
        '......d..',
        '..d......',
        '.......d.',
        '...d.....',
        '.d....d..',
        '.....d...',
        '..d......',
    ]),
}

GENERATED.update({
    '木棍.png': ({'.': None, 'w': '#8a5a33', 'd': '#6b4a2b'}, [
        '.......ww',
        '......wwd',
        '.....wwd.',
        '....wwd..',
        '...wwd...',
        '..wwd....',
        '.wwd.....',
        'wwd......',
        'wd.......',
    ]),
    '木鎬.png': ({'.': None, 'w': '#8a5a33', 'p': '#c8a165', 'd': '#a97f4c'}, [
        '.ppppppp.',
        'pp..w..pp',
        'p...w...p',
        '....w....',
        '...ww....',
        '...w.....',
        '..ww.....',
        '..w......',
        '.ww......',
    ]),
    '石鎬.png': ({'.': None, 'w': '#8a5a33', 'p': '#9a9a9a', 'd': '#6e6e6e'}, [
        '.ppppppp.',
        'pp..w..pp',
        'p...w...p',
        '....w....',
        '...ww....',
        '...w.....',
        '..ww.....',
        '..w......',
        '.ww......',
    ]),
    '火把.png': ({'.': None, 'f': '#f7d154', 'o': '#f2a03d', 'w': '#6b4a2b'}, [
        '....f....',
        '...fof...',
        '...ooo...',
        '....w....',
        '....w....',
        '....w....',
        '....w....',
        '....w....',
        '....w....',
    ]),
    '蘋果.png': ({'.': None, 'r': '#d93b3b', 'd': '#b02a2a', 'g': '#3e7c3a', 'w': '#6b4a2b'}, [
        '....wg...',
        '...w.gg..',
        '..rrrrr..',
        '.rrrrrrr.',
        '.rrdrrrr.',
        '.rrrrrrr.',
        '..rrrrr..',
        '..rr.rr..',
        '.........',
    ]),
    '工作台.png': ({'.': '#c9a35f', 'd': '#6b4a2b', 'l': '#dbb878'}, [
        'ddddddddd',
        'd.......d',
        'd.ddddd.d',
        'd.d...d.d',
        'd.d.d.d.d',
        'd.d...d.d',
        'd.ddddd.d',
        'd...l...d',
        'ddddddddd',
    ]),
    '工作台側面.png': ({'.': '#a37f42', 'd': '#6b4a2b', 'l': '#c9a35f'}, [
        'ddddddddd',
        'd.......d',
        'd.lldll.d',
        'd.......d',
        'ddddddddd',
        'd..d.d..d',
        'd..d.d..d',
        'd..d.d..d',
        'ddddddddd',
    ]),
})

GENERATED.update({
    '圓石.png': ({'.': '#8d8d8d', 'd': '#5f5f5f', 'l': '#a8a8a8'}, [
        'dd..dd..d','d..ld..ld','..dd..dd.','dd..dd..d','d..ld..ld',
        '..dd..dd.','dd..dd..d','d..ld..ld','..dd..dd.']),
    '苔石.png': ({'.': '#8d8d8d', 'd': '#5f5f5f', 'g': '#3e8c3a'}, [
        'ddg.dd..d','d..gd..gd','g.ddg.dd.','dd..ddg.d','d..gd..gd',
        '..ddg.dd.','ddg.dd..d','d..gd..gd','g.dd..dd.']),
    '石磚.png': ({'.': '#9a9a9a', 'd': '#6e6e6e'}, [
        'ddddddddd','d...d...d','d...d...d','ddddddddd','..d...d..',
        '..d...d..','ddddddddd','d...d...d','ddddddddd']),
    '砂岩.png': ({'.': '#e3d29b', 'd': '#c9b478'}, [
        '.........','.d.....d.','.........','ddddddddd','.........',
        '..d...d..','.........','ddddddddd','.........']),
    '黏土.png': ({'.': '#a8a4b8', 'd': '#8b87a0'}, [
        '.........','..d......','......d..','.........','....d....',
        '.........','d........','.....d...','.........']),
    '冰.png': ({'.': '#bfe8f5', 'd': '#8fd0e8', 'w': '#ffffff'}, [
        '..d......','...d..w..','....d....','..w...d..','.....d...',
        '.d.......','..d...w..','...d.....','....d..d.']),
    '仙人掌.png': ({'.': '#2e8c3a', 'd': '#1e6b28', 'l': '#e8f5d8'}, [
        'd.......d','.l..d..l.','d.......d','....d....','.l..d..l.',
        'd...d...d','....d..l.','.l..d....','d.......d']),
    '南瓜.png': ({'.': '#e8871e', 'd': '#c46a10', 'g': '#3e7c3a'}, [
        '....g....','..d...d..','.d..d..d.','d...d...d','d...d...d',
        'd...d...d','.d..d..d.','..d...d..','.........']),
    '鐵礦石.png': ({'.': '#8d8d8d', 'i': '#e0b48f', 'd': '#6e6e6e'}, [
        '...d.....','.ii...d..','.ii......','.....ii..','..d..ii..',
        '.........','.ii...d..','.ii......','....d....']),
    '鐵錠.png': ({'.': None, 'i': '#e8e8e8', 'd': '#7a7a7a'}, [
        '.........','.........','..iiiii..','.iiiiiii.','.iddddii.',
        'iiiiiiiii','.........','.........','.........']),
})

GENERATED.update({
    '鐵鎬.png': ({'.': None, 'w': '#8a5a33', 'p': '#e8e8e8', 'd': '#9a9a9a'}, [
        '.ppppppp.','pp..w..pp','p...w...p','....w....','...ww....',
        '...w.....','..ww.....','..w......','.ww......']),
})

GENERATED.update({
    '麵包.png': ({'.': None, 'b': '#d9a45b', 'd': '#b57f3a'}, [
        '.........','..bbbbb..','.bbbbbbb.','bbdbbdbbb','bbbbbbbbb',
        '.bbbbbbb.','..ddddd..','.........','.........']),
    '小麥.png': ({'.': None, 'w': '#e3c95c', 'd': '#c9a83a'}, [
        '.w..w..w.','.w..w..w.','..w.w.w..','...www...','....w....',
        '....w....','....d....','....d....','.........']),
    '生肉.png': ({'.': None, 'r': '#c94f4f', 'd': '#a83a3a', 'w': '#f2d8d8'}, [
        '.........','..rrrr...','.rrrrrr..','rrwrrrrr.','rrrrrrrd.',
        '.rrrrdd..','..rr.....','.........','.........']),
})

GENERATED.update({
    '熔爐.png': ({'.': '#7a7a7a', 'd': '#4a4a4a', 'f': '#f2a03d'}, [
        'ddddddddd','d.......d','d.ddddd.d','d.dfffd.d','d.dfffd.d',
        'd.ddddd.d','d.......d','d..ddd..d','ddddddddd']),
    '木門.png': ({'.': '#a97f4c', 'd': '#6b4a2b', 'g': '#3a3a3a'}, [
        'ddddddddd','d...d...d','d...d...d','ddddddddd','d...d.ggd',
        'd...d...d','d...d...d','ddddddddd','d...d...d']),
    '梯子.png': ({'.': None, 'w': '#8a5a33'}, [
        '.w.....w.','.wwwwwww.','.w.....w.','.w.....w.','.wwwwwww.',
        '.w.....w.','.w.....w.','.wwwwwww.','.w.....w.']),
    '羊毛.png': ({'.': '#f2f2f2', 'd': '#d8d8d8'}, [
        '.........','..d...d..','.........','....d....','.........','..d...d..','.........','....d....','.........']),
    '紅羊毛.png': ({'.': '#c93b3b', 'd': '#a82a2a'}, [
        '.........','..d...d..','.........','....d....','.........','..d...d..','.........','....d....','.........']),
    '黑羊毛.png': ({'.': '#3a3a3a', 'd': '#222222'}, [
        '.........','..d...d..','.........','....d....','.........','..d...d..','.........','....d....','.........']),
    '綠羊毛.png': ({'.': '#3e9e4f', 'd': '#2e7c3a'}, [
        '.........','..d...d..','.........','....d....','.........','..d...d..','.........','....d....','.........']),
    '黃羊毛.png': ({'.': '#e8c93a', 'd': '#c9a81e'}, [
        '.........','..d...d..','.........','....d....','.........','..d...d..','.........','....d....','.........']),
    '玻璃.png': ({'.': None, 'd': '#bfe8f5', 'w': '#ffffff'}, [
        'ddddddddd','d.......d','d..w....d','d...w...d','d....w..d',
        'd.......d','d.......d','d.......d','ddddddddd']),
})

for name, (palette, rows) in GENERATED.items():
    tex(palette, rows).save(os.path.join(GEN, name))
    print('generated', name)

# --- contrast / glyph overrides (user-approved 2027-01-01, Solovia review) ---
# Originals in textures/ stay untouched; overrides apply to normalized copies.
# Bomb family: distinct glyph in the white band so color is not the only cue.
def _grid(name):
    im = Image.open(os.path.join(NORM, name)).convert('RGBA')
    assert im.size == (108, 108), (name, im.size)
    return im, im.resize((9, 9), Image.NEAREST)

def _save_grid(name, small):
    small.resize((108, 108), Image.NEAREST).save(os.path.join(NORM, name))
    print('override', name)

_GLYPHS = {
    # diamond
    '炸彈.png': ([(4,3),(3,4),(5,4),(4,5)], (153,0,48,255)),
    # radiation fan
    '核彈.png': ([(4,3),(4,4),(3,5),(5,5)], (120,72,0,255)),
    # ring
    '黑洞炸彈.png': ([(3,3),(4,3),(5,3),(3,4),(5,4),(3,5),(4,5),(5,5)], (0,0,0,255)),
    # star
    '虛空炸彈.png': ([(4,3),(3,4),(4,4),(5,4),(4,5)], (90,70,120,255)),
}
for _name, (_cells, _color) in _GLYPHS.items():
    _im, _small = _grid(_name)
    for _x, _y in _cells:
        _small.putpixel((_x, _y), _color)
    _save_grid(_name, _small)

# void bomb stripes: near-white -> pale violet-gray for contrast
_im, _small = _grid('虛空炸彈.png')
for _y in range(9):
    for _x in range(9):
        _c = _small.getpixel((_x, _y))
        if _c[:3] == (235, 232, 235):
            _small.putpixel((_x, _y), (168, 160, 184, 255))
        elif _c[:3] == (222, 222, 222):
            _small.putpixel((_x, _y), (128, 118, 150, 255))
_save_grid('虛空炸彈.png', _small)

# grass: gray specks -> dark green; gravel: warm gray to split from stone
for _name, _map in {
    '草.png': {(180,180,180): (0,140,40,255)},
    '碎石.png': {(153,151,153): (168,152,138,255), (180,180,180): (198,182,166,255)},
}.items():
    _im, _small = _grid(_name)
    for _y in range(9):
        for _x in range(9):
            _c = _small.getpixel((_x, _y))
            if _c[:3] in _map:
                _small.putpixel((_x, _y), _map[_c[:3]])
    _save_grid(_name, _small)

# coal sprite: light-gray facet highlights so it does not read as a hole
_coal = Image.open(os.path.join(NORM, '煤炭.png')).convert('RGBA')
_cw, _ch = _coal.size
for _fx, _fy in ((0.32,0.28),(0.52,0.38),(0.42,0.55)):
    _x, _y = int(_cw*_fx), int(_ch*_fy)
    for _dy in range(14):
        for _dx in range(14):
            if _coal.getpixel((_x+_dx, _y+_dy))[3] > 10:
                _coal.putpixel((_x+_dx, _y+_dy), (180,180,180,255))
_coal.save(os.path.join(NORM, '煤炭.png'))
print('override 煤炭.png')

# --- emit data URIs for embedding ---
def data_uri(path):
    buf = io.BytesIO()
    Image.open(path).convert('RGBA').save(buf, format='PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

assets = {}
for folder in (NORM, GEN):
    for name in sorted(os.listdir(folder)):
        if name.endswith('.png'):
            assets[name[:-4]] = data_uri(os.path.join(folder, name))

out = os.path.join(ROOT, 'assets.json')
with open(out, 'w', encoding='utf-8') as f:
    json.dump(assets, f, ensure_ascii=False)
print('assets.json', len(assets), 'textures,', os.path.getsize(out), 'bytes')
