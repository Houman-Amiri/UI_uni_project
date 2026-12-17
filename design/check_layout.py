"""Basic structural and spacing regression checks for the static SVG screens."""
from pathlib import Path
from collections import Counter
import struct
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
svg_ns = '{http://www.w3.org/2000/svg}'

def rects(tree):
    return [e for e in tree.iter(f'{svg_ns}rect') if all(k in e.attrib for k in ('x', 'y', 'width', 'height'))]

def find_rect(tree, x, y, width, height):
    for e in rects(tree):
        if tuple(float(e.get(k)) for k in ('x', 'y', 'width', 'height')) == (x, y, width, height):
            return (x, y, width, height)
    raise AssertionError(f'Missing rectangle: {(x, y, width, height)}')

def separated(a, b, gap=0):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax + aw + gap <= bx or bx + bw + gap <= ax or ay + ah + gap <= by or by + bh + gap <= ay

pages = sorted((root / 'pages').glob('*.svg'))
assert len(pages) == 35
for path in pages:
    tree = ET.parse(path)
    ids = Counter(e.get('id') for e in tree.iter() if e.get('id'))
    assert all(n == 1 for n in ids.values()), (path, ids)
    for image in tree.iter(f'{svg_ns}image'):
        href = image.get('href')
        assert href and (path.parent / href).is_file(), (path, href)
    if int(path.name[:2]) <= 11:
        png = root / 'exports' / (path.stem + '.png')
        with png.open('rb') as f:
            header = f.read(24)
        assert header[:8] == b'\x89PNG\r\n\x1a\n'
        assert struct.unpack('>II', header[16:24]) == (2560, 1440), png

# Inspect the visible geometry and include button shadows when measuring the gap.
wardrobe = ET.parse(root / 'pages/08-wardrobe.svg')
save_image = next(e for e in wardrobe.iter(f'{svg_ns}image') if e.get('href') == '../assets/button-child-cutout.png')
save = tuple(float(save_image.get(k)) for k in ('x', 'y', 'width', 'height'))
for x in (616, 795, 974):
    item = find_rect(wardrobe, x, 385, 145, 100)
    assert separated(item, save, 16), ('wardrobe item / save', item, save)

game = ET.parse(root / 'pages/05-gameplay.svg')
progress = find_rect(game, 885, 215, 175, 42)
pause = find_rect(game, 1090, 209, 58, 58)
assert separated(progress, pause, 16), 'game progress / pause'
help_shadow = find_rect(game, 520, 518, 240, 60)
assert 595 - (help_shadow[1] + help_shadow[3]) >= 16, 'help / panel bottom'

pause_screen = ET.parse(root / 'pages/06-pause.svg')
back_shadow = find_rect(pause_screen, 515, 471, 250, 60)
assert 555 - (back_shadow[1] + back_shadow[3]) >= 16, 'pause action / dialog bottom'
creators = ET.parse(root / 'pages/10-creators.svg')
texts = {e.text: e for e in creators.iter(f'{svg_ns}text') if e.text}
for name, center in [('دکتر محسن دادجو', 786), ('زهرا محمدپور', 366),
                     ('حنانه هنربر', 915), ('زهرا حسن زاده', 635),
                     ('لیلا احمدی', 355), ('فایزه علیزاده', 915),
                     ('محمدیاسین عباسی', 635), ('سید هادی موسوی', 355)]:
    assert float(texts[name].get('x')) == center, (name, texts[name].get('x'))
    assert texts[name].get('text-anchor') == 'middle', name
for path in sorted((root / 'pages').glob('2[2-6]-shadowzar-*.svg')) + [root / 'pages/33-shadowzar-assembly-hard.svg']:
    game_tree = ET.parse(path)
    find_rect(game_tree, 330, 20, 58, 58)
    for x in (420, 665, 910):
        find_rect(game_tree, x, 277, 215, 240)

for page in ('15-rangnava-face-game.svg', '17-rangnava-story-game.svg'):
    game_tree = ET.parse(root / 'pages' / page)
    assert find_rect(game_tree, 330, 20, 58, 58)
    for x in (420, 780):
        for y in ((205,390) if page.startswith('15') else (312,468)):
            find_rect(game_tree, x, y, 310, 155 if page.startswith('15') else 125)
print('35 SVGs validated; referenced assets, creator labels and critical control spacing pass. Original PNG dimensions verified.')
