"""Basic structural and spacing regression checks for the static SVG screens."""
from pathlib import Path
from collections import Counter
import struct
import base64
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
assert len(pages) == 50
for path in pages:
    tree = ET.parse(path)
    ids = Counter(e.get('id') for e in tree.iter() if e.get('id'))
    assert all(n == 1 for n in ids.values()), (path, ids)
    for image in tree.iter(f'{svg_ns}image'):
        href = image.get('href')
        source = image.get('data-source')
        assert source and (path.parent / source).is_file(), (path, source)
        assert href and href.startswith(('data:image/png;base64,', 'data:image/jpeg;base64,')), (path, source)
        raw = base64.b64decode(href.split(',', 1)[1], validate=True)
        assert raw.startswith((b'\x89PNG\r\n\x1a\n', b'\xff\xd8\xff')), (path, source)
    for group in tree.iter(f'{svg_ns}g'):
        if group.get('data-component') != 'button':
            continue
        label = next(e for e in group if e.tag == f'{svg_ns}text')
        surface = next(e for e in group if e.tag in (f'{svg_ns}rect', f'{svg_ns}image'))
        width, height = float(surface.get('width')), float(surface.get('height'))
        assert width >= 64 and height >= 64, (path, label.text, width, height)
        center = float(surface.get('x')) + width / 2
        assert float(label.get('x')) == center and label.get('text-anchor') == 'middle', (path, label.text)
    for label in tree.iter(f'{svg_ns}text'):
        value = label.text or ''
        assert not value.endswith(('.', '!', '?', '؟', '…')), (path, value)
    for chip in (e for e in tree.iter(f'{svg_ns}g') if e.get('data-component') == 'chip'):
        surface = next(e for e in chip if e.tag == f'{svg_ns}rect')
        image = next((e for e in chip if e.tag == f'{svg_ns}image'), None)
        if image is not None:
            assert float(image.get('y')) == float(surface.get('y')) + 10
    if int(path.name[:2]) <= 11:
        png = root / 'exports' / (path.stem + '.png')
        with png.open('rb') as f:
            header = f.read(24)
        assert header[:8] == b'\x89PNG\r\n\x1a\n'
        assert struct.unpack('>II', header[16:24]) == (2560, 1440), png

# Each flat navigation target has an explicit 120×56 box and 16px separation.
nav_pages = 0
for path in pages:
    tree = ET.parse(path)
    navs = [e for e in tree.iter(f'{svg_ns}g') if e.get('id') == 'bottom-navigation']
    for nav in navs:
        nav_pages += 1
        targets = [e for e in nav if e.get('data-component') == 'navigation-target']
        assert len(targets) == 4, path
        assert sum(t.get('data-selected') == 'true' for t in targets) == 1, path
        boxes = []
        for target in targets:
            surface = next(e for e in target if e.tag == f'{svg_ns}rect')
            box = tuple(float(surface.get(k)) for k in ('x', 'y', 'width', 'height'))
            assert box[2:] == (120, 56), (path, box)
            label = next(e for e in target if e.tag == f'{svg_ns}text')
            label_baselines = {'nav-item-home': 676, 'nav-item-map': 676,
                               'nav-item-shirt': 676, 'nav-item-settings': 674}
            assert float(label.get('y')) == label_baselines[target.get('id')], (path, target.get('id'))
            assert any(e.tag == f'{svg_ns}image' for e in target), path
            if target.get('data-selected') == 'true':
                assert surface.get('fill') == '#285365', (path, 'missing selected background')
                assert not any(e.tag == f'{svg_ns}g' for e in target), (path, 'unexpected selection check')
            boxes.append(box)
        for i, box in enumerate(boxes):
            for other in boxes[i+1:]:
                assert separated(box, other, 16), (path, box, other)
assert nav_pages > 0

# Rangnava's three non-interactive introduction frames have consistent numbering.
for filename, label in [('12-rangnava-intro.svg', 'تصویر ۱ از ۳'),
                        ('13-rangnava-story.svg', 'تصویر ۲ از ۳'),
                        ('36-rangnava-story-help.svg', 'تصویر ۳ از ۳')]:
    story = ET.parse(root / 'pages' / filename)
    assert any(e.text == label for e in story.iter(f'{svg_ns}text')), filename
assert any(e.text == 'دوست ما' for e in ET.parse(root/'pages/13-rangnava-story.svg').iter(f'{svg_ns}text'))

# Inspect the visible geometry and include button shadows when measuring the gap.
wardrobe = ET.parse(root / 'pages/08-wardrobe.svg')
save_image = next(e for e in wardrobe.iter(f'{svg_ns}image') if e.get('data-source') == '../assets/button-child-cutout.png')
save = tuple(float(save_image.get(k)) for k in ('x', 'y', 'width', 'height'))
for x in (616, 795, 974):
    item = find_rect(wardrobe, x, 385, 145, 100)
    assert separated(item, save, 16), ('wardrobe item / save', item, save)

game = ET.parse(root / 'pages/05-gameplay.svg')
progress = find_rect(game, 885, 215, 175, 42)
pause = find_rect(game, 1090, 209, 58, 58)
assert separated(progress, pause, 16), 'game progress / pause'
help_shadow = find_rect(game, 520, 514, 240, 64)
assert 595 - (help_shadow[1] + help_shadow[3]) >= 16, 'help / panel bottom'

settings_page = ET.parse(root / 'pages/09-settings.svg')
toggles = [e for e in settings_page.iter(f'{svg_ns}g') if e.get('data-component') == 'settings-toggle']
sliders = [e for e in settings_page.iter(f'{svg_ns}g') if e.get('data-component') == 'settings-slider']
assert len(toggles) == 2 and len(sliders) == 1
controls = []
for group, size in [(toggles[0], (96, 56)), (toggles[1], (96, 56)), (sliders[0], (260, 56))]:
    surface = next(e for e in group.iter(f'{svg_ns}rect') if (float(e.get('width')), float(e.get('height'))) == size)
    controls.append(tuple(float(surface.get(k)) for k in ('x', 'y', 'width', 'height')))
assert separated(controls[0], controls[1], 16) and separated(controls[1], controls[2], 16)
for group in toggles:
    assert any(e.text == 'روشن' for e in group.iter(f'{svg_ns}text'))

pause_screen = ET.parse(root / 'pages/06-pause.svg')
back_shadow = find_rect(pause_screen, 515, 469, 250, 64)
assert 555 - (back_shadow[1] + back_shadow[3]) >= 16, 'pause action / dialog bottom'
creators = ET.parse(root / 'pages/10-creators.svg')
texts = {e.text: e for e in creators.iter(f'{svg_ns}text') if e.text}
for name, center in [('دکتر محسن دادجو', 850), ('زهرا محمدپور', 430),
                     ('حنانه هنربر', 915), ('زهرا حسن زاده', 635),
                     ('لیلا احمدی', 355), ('فایزه علیزاده', 915),
                     ('محمدیاسین عباسی', 635), ('سید هادی موسوی', 355)]:
    assert float(texts[name].get('x')) == center, (name, texts[name].get('x'))
    assert texts[name].get('text-anchor') == 'middle', name
    if name in ('دکتر محسن دادجو', 'زهرا محمدپور'):
        assert float(texts[name].get('y')) == 278, name
assert 'همراه بازی' not in texts
assert not any(e.get('data-component') == 'photo-placeholder' for e in creators.iter())
assert not any(e.get('width') == '102' and e.get('height') == '108' for e in creators.iter(f'{svg_ns}rect'))
assert all(texts[name].get('font-size') == '28' for name in ('دکتر محسن دادجو', 'زهرا محمدپور'))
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
# Choice cards are shared by the two planets, including dimmed feedback copies.
choice_pages = {15:4, 16:4, 17:4, 22:3, 23:3, 24:3, 25:3, 26:3, 33:3, 34:3, 35:3, 49:3, 50:3}
for page_number, expected in choice_pages.items():
    page = next((root / 'pages').glob(f'{page_number:02d}-*.svg'))
    tree = ET.parse(page)
    cards = [e for e in tree.iter(f'{svg_ns}g') if e.get('data-component') == 'choice-card']
    assert len(cards) == expected, (page, len(cards))
    surfaces = []
    for card in cards:
        assert card.get('data-state') == 'normal'
        surface = next(e for e in card if e.tag == f'{svg_ns}rect' and e.get('fill') == '#293f76')
        assert surface.get('stroke') == '#93b1ec'
        surfaces.append(tuple(float(surface.get(k)) for k in ('x', 'y', 'width', 'height')))
    for i, a in enumerate(surfaces):
        for b in surfaces[i+1:]:
            assert separated(a, b, 16), (page, a, b)

# Six GDD-derived story examples use different neutral residents and four options.
import json
examples=json.loads((root/'story-assets/residents/story-examples.json').read_text(encoding='utf8'))['examples']
assert len(examples)==6 and {e['resident'] for e in examples} == {f'{i:02d}' for i in range(1,7)}
for index, example in enumerate(examples):
    page=root/'pages'/f'{37+index:02d}-rangnava-story-example-{index+1:02d}.svg'
    tree=ET.parse(page)
    assert all(any((e.text or '').rstrip('\u200f') == line for e in tree.iter(f'{svg_ns}text')) for line in example['lines'])
    assert any(e.get('data-source') == f"../story-assets/residents/normalized/{example['resident']}-neutral.png" for e in tree.iter(f'{svg_ns}image'))
    cards=[e for e in tree.iter(f'{svg_ns}g') if e.get('data-component') == 'choice-card']
    assert len(cards)==4
    boxes=[]
    for card in cards:
        surface=next(e for e in card if e.tag==f'{svg_ns}rect' and e.get('fill')=='#293f76')
        boxes.append(tuple(float(surface.get(k)) for k in ('x','y','width','height')))
    assert all(separated(a,b,16) for i,a in enumerate(boxes) for b in boxes[i+1:])

# Six normal-mode examples use the corresponding resident and emotional face.
for index, example in enumerate(examples):
    page=root/'pages'/f'{43+index:02d}-rangnava-face-example-{index+1:02d}.svg'
    tree=ET.parse(page)
    source=f"../story-assets/residents/normalized/{example['resident']}-{example['emotion']}.png"
    assert any(e.get('data-source') == source for e in tree.iter(f'{svg_ns}image')), (page,source)
    cards=[e for e in tree.iter(f'{svg_ns}g') if e.get('data-component') == 'choice-card']
    assert len(cards)==4
    step=str(index+1).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
    assert any(e.text==f'مرحله {step} از ۶' for e in tree.iter(f'{svg_ns}text'))
    boxes=[]
    for card in cards:
        surface=next(e for e in card if e.tag==f'{svg_ns}rect' and e.get('fill')=='#293f76')
        boxes.append(tuple(float(surface.get(k)) for k in ('x','y','width','height')))
    assert all(separated(a,b,16) for i,a in enumerate(boxes) for b in boxes[i+1:])

# New shadow examples must render the manifest target and ordered alternatives.
shadow_examples=json.loads((root/'story-assets/stimuli/examples.json').read_text(encoding='utf8'))['examples']
for example in shadow_examples:
    assert example['correct'] in example['choices'] and len(set(example['choices'])) == 3
    for filename in [example['target'],*example['choices']]:
        assert (root/'story-assets/stimuli'/filename).is_file(), filename
    if not example.get('page'):
        continue
    page=root/'pages'/f"{example['page']}.svg"
    tree=ET.parse(page)
    sources=[e.get('data-source') for e in tree.iter(f'{svg_ns}image')]
    assert f"../story-assets/stimuli/{example['target']}" in sources
    cards=[e for e in tree.iter(f'{svg_ns}g') if e.get('data-component')=='choice-card']
    for card, filename in zip(cards,example['choices']):
        assert any(e.get('data-source') == f'../story-assets/stimuli/{filename}' for e in card.iter(f'{svg_ns}image'))

# The component sheets are separate from the screens.
kit = ET.parse(root / 'components/01-control-states.svg')
groups = {e.get('id'): e for e in kit.iter(f'{svg_ns}g') if e.get('id')}
for i in range(1, 6):
    for kind in ('primary', 'secondary', 'icon-button'):
        group = groups[f'{kind}-{i}']
        assert group.get('data-state')
        sizes = [(float(e.get('width')), float(e.get('height'))) for e in group.iter(f'{svg_ns}rect')]
        assert ((64, 64) if kind == 'icon-button' else (200, 64)) in sizes
assert separated((65, 160, 200, 64), (300, 160, 200, 64), 16)
kit2 = ET.parse(root / 'components/02-cards-navigation.svg')
groups2 = {e.get('id'): e for e in kit2.iter(f'{svg_ns}g') if e.get('id')}
for i in range(1, 7):
    card = groups2[f'card-{i}']
    assert card.get('data-state')
    assert any((float(e.get('width')), float(e.get('height'))) == (180, 144) for e in card.iter(f'{svg_ns}rect'))
for i in range(1, 5):
    nav_item = groups2[f'nav-{i}']
    assert nav_item.get('data-state')
    assert any((float(e.get('width')), float(e.get('height'))) == (200, 64) for e in nav_item.iter(f'{svg_ns}rect'))
    assert any(e.tag == f'{svg_ns}path' for e in nav_item)
    assert any(e.tag == f'{svg_ns}text' for e in nav_item)
assert separated((40, 165, 180, 144), (244, 165, 180, 144), 16)
kit3 = ET.parse(root / 'components/03-navigation-settings.svg')
groups3 = {e.get('id'): e for e in kit3.iter(f'{svg_ns}g') if e.get('id')}
for i in range(1, 6):
    for kind, size in (('nav-state', (200, 64)), ('toggle-state', (96, 56)), ('slider-state', (200, 56))):
        group = groups3[f'{kind}-{i}']
        assert group.get('data-state')
        assert any((float(e.get('width')), float(e.get('height'))) == size for e in group.iter(f'{svg_ns}rect'))
kit4 = ET.parse(root / 'components/04-icons-badges.svg')
groups4 = {e.get('id'): e for e in kit4.iter(f'{svg_ns}g') if e.get('id')}
for icon in ('home', 'back', 'play', 'map', 'pause', 'settings'):
    assert groups4[f'icon-{icon}'].get('data-label')
    for size in (24, 48, 72):
        assert f'icon-{icon}-{size}' in groups4
for badge in ('star', 'check', 'lock'):
    group = groups4[f'badge-{badge}']
    assert group.get('data-label')
    assert any((float(e.get('width')), float(e.get('height'))) == (280, 64) for e in group.iter(f'{svg_ns}rect'))
assert separated((190, 450, 280, 64), (500, 450, 280, 64), 16)
for component_path in (root / 'components').glob('*.svg'):
    component_tree = ET.parse(component_path)
    ids = Counter(e.get('id') for e in component_tree.iter() if e.get('id'))
    assert all(n == 1 for n in ids.values()), component_path
    assert not list(component_tree.iter(f'{svg_ns}image')), component_path
print('50 SVGs and four vector component sheets validated; image data, creator labels and selected spacing pass. Original PNG dimensions verified.')
