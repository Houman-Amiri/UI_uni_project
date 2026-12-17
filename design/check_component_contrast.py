"""Check solid-color text on selected flat component surfaces (WCAG contrast).

This does not evaluate screenshots, image backgrounds, antialiasing, non-text
contrast, interaction, or layouts outside these identified component groups.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
ns = '{http://www.w3.org/2000/svg}'

def luminance(color):
    h = color.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f'Expected opaque solid color: {color}')
    values = [int(h[i:i+2], 16)/255 for i in (0,2,4)]
    values = [v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4 for v in values]
    return 0.2126*values[0]+0.7152*values[1]+0.0722*values[2]

def contrast(fg, bg):
    a,b = sorted((luminance(fg), luminance(bg)))
    return (b+0.05)/(a+0.05)

cases = [
    ('01-control-states.svg', [(f'{kind}-{i}', (200,64)) for kind in ('primary','secondary') for i in range(1,6)]),
    ('02-cards-navigation.svg', [(f'card-{i}', (180,144)) for i in range(1,7)] + [(f'nav-{i}', (200,64)) for i in range(1,5)]),
    ('03-navigation-settings.svg', [(f'nav-state-{i}', (200,64)) for i in range(1,6)] + [(f'toggle-state-{i}', (96,56)) for i in range(1,6)]),
    ('04-icons-badges.svg', [(f'badge-{icon}', (280,64)) for icon in ('star','check','lock')]),
]
results = []
for filename, groups in cases:
    tree = ET.parse(root/'components'/filename)
    by_id = {e.get('id'):e for e in tree.iter() if e.get('id')}
    for group_id, (width,height) in groups:
        group = by_id[group_id]
        surfaces = [e for e in group.iter(ns+'rect') if float(e.get('width')) == width and float(e.get('height')) == height]
        # Button shadows use the same size but are offset down by five pixels.
        surface = min(surfaces, key=lambda e:float(e.get('y')))
        x,y = float(surface.get('x')),float(surface.get('y'))
        bg = surface.get('fill')
        labels = [e for e in group.iter(ns+'text') if x <= float(e.get('x')) <= x+width and y <= float(e.get('y')) <= y+height]
        assert labels, (filename, group_id, 'no label in surface')
        for label in labels:
            fg = label.get('fill')
            ratio = contrast(fg,bg)
            results.append((ratio,filename,group_id,label.text,fg,bg))
            assert ratio >= 4.5, (filename,group_id,label.text,fg,bg,round(ratio,2))
worst = min(results)
print(f'{len(results)} component labels checked: minimum {worst[0]:.2f}:1 ({worst[1]}, {worst[2]}); all >= 4.5:1.')

# Scoped non-text checks: icon strokes against their flat component surface,
# and the component outline against its surrounding flat background.
# This does not certify every icon, focus ring, gradient, or raster in the UI.
nontext_cases = [
    ('01-control-states.svg', [(f'{kind}-{i}', (200,64), '#0c1032') for kind in ('primary','secondary') for i in range(1,6)]),
    ('02-cards-navigation.svg', [(f'card-{i}', (180,144), '#0c1032') for i in range(1,7)] + [(f'nav-{i}', (200,64), '#172651') for i in range(1,5)]),
    ('03-navigation-settings.svg', [(f'nav-state-{i}', (200,64), '#0c1032') for i in range(1,6)] + [(f'toggle-state-{i}', (96,56), '#0c1032') for i in range(1,6)] + [(f'slider-state-{i}', (200,56), '#0c1032') for i in range(1,6)]),
    ('04-icons-badges.svg', [(f'badge-{icon}', (280,64), '#0c1032') for icon in ('star','check','lock')]),
]
nontext=[]
def icon_strokes(node, inherited=None):
    stroke = node.get('stroke', inherited)
    if node.tag == ns+'path' and stroke and stroke.startswith('#'):
        yield stroke
    for child in node:
        yield from icon_strokes(child, stroke)

for filename, groups in nontext_cases:
    tree = ET.parse(root/'components'/filename)
    by_id = {e.get('id'):e for e in tree.iter() if e.get('id')}
    for group_id, (width,height), outside in groups:
        group = by_id[group_id]
        surfaces = [e for e in group.iter(ns+'rect') if float(e.get('width')) == width and float(e.get('height')) == height]
        surface = min(surfaces, key=lambda e:float(e.get('y')))
        bg = surface.get('fill')
        line = surface.get('stroke')
        if line and line.startswith('#'):
            ratio = contrast(line,outside)
            nontext.append((ratio,filename,group_id,'outline',line,outside))
            assert ratio >= 3, (filename,group_id,'outline',line,outside,round(ratio,2))
        for stroke in icon_strokes(group):
            ratio=contrast(stroke,bg)
            nontext.append((ratio,filename,group_id,'icon',stroke,bg))
            assert ratio >= 3, (filename,group_id,'icon',stroke,bg,round(ratio,2))
worst = min(nontext)
print(f'{len(nontext)} icon strokes and control outlines checked: minimum {worst[0]:.2f}:1 ({worst[1]}, {worst[2]}, {worst[3]}); all >= 3:1.')

# Toggle thumbs must remain distinguishable from their track, including hover.
settings = ET.parse(root/'components/03-navigation-settings.svg')
settings_ids = {e.get('id'):e for e in settings.iter() if e.get('id')}
extra=[]
for i in range(1,6):
    toggle=settings_ids[f'toggle-state-{i}']
    track=next(e for e in toggle.iter(ns+'rect') if (float(e.get('width')),float(e.get('height'))) == (96,56))
    thumb=next(toggle.iter(ns+'circle'))
    ratio=contrast(thumb.get('fill'), track.get('fill'))
    extra.append((ratio,f'toggle-state-{i}', 'thumb / track'))
    assert ratio>=3, extra[-1]
    slider=settings_ids[f'slider-state-{i}']
    surface=next(e for e in slider.iter(ns+'rect') if (float(e.get('width')),float(e.get('height'))) == (200,56))
    active=next(e for e in slider.iter(ns+'rect') if (float(e.get('width')),float(e.get('height'))) == (100,10))
    knob=next(slider.iter(ns+'circle'))
    for fg,bg,description in ((active.get('fill'),surface.get('fill'),'active track / surface'),
                              (knob.get('stroke'),active.get('fill'),'thumb outline / active track'),
                              (knob.get('fill'),surface.get('fill'),'thumb / surface')):
        ratio=contrast(fg,bg)
        extra.append((ratio,f'slider-state-{i}',description))
        assert ratio>=3, extra[-1]
for filename, group_id in [('01-control-states.svg','primary-3'),('02-cards-navigation.svg','card-3'),('03-navigation-settings.svg','toggle-state-3')]:
    tree=ET.parse(root/'components'/filename)
    group=next(e for e in tree.iter() if e.get('id') == group_id)
    ring=next(e for e in group.iter(ns+'rect') if e.get('fill')=='none' and e.get('stroke')=='#fff1bf')
    ratio=contrast(ring.get('stroke'),'#0c1032')
    extra.append((ratio,group_id,'focus ring / backdrop'))
    assert ratio>=3, extra[-1]
worst=min(extra)
print(f'{len(extra)} selected thumb, track and focus pairs checked: minimum {worst[0]:.2f}:1 ({worst[1]}, {worst[2]}); all >= 3:1.')

# Spot-check the actual settings page after applying the kit's normal controls.
settings_page = ET.parse(root/'pages/09-settings.svg')
toggles = [e for e in settings_page.iter(ns+'g') if e.get('data-component') == 'settings-toggle']
sliders = [e for e in settings_page.iter(ns+'g') if e.get('data-component') == 'settings-slider']
assert len(toggles) == 2 and len(sliders) == 1
for group in toggles:
    track = next(e for e in group.iter(ns+'rect') if (float(e.get('width')),float(e.get('height'))) == (96,56))
    label = next(group.iter(ns+'text'))
    thumb = next(group.iter(ns+'circle'))
    assert contrast(label.get('fill'), track.get('fill')) >= 4.5
    assert contrast(thumb.get('fill'), track.get('fill')) >= 3
slider = sliders[0]
surface = next(e for e in slider.iter(ns+'rect') if (float(e.get('width')),float(e.get('height'))) == (260,56))
active = next(e for e in slider.iter(ns+'rect') if (float(e.get('width')),float(e.get('height'))) == (155,10))
thumb = next(slider.iter(ns+'circle'))
assert contrast(active.get('fill'), surface.get('fill')) >= 3
assert contrast(thumb.get('stroke'), active.get('fill')) >= 3
assert contrast(thumb.get('fill'), surface.get('fill')) >= 3
print('Settings-page normal controls: text and selected non-text contrast checks passed.')

# Text within the actual Rangnava choice cards (not the imagery behind them).
choice_labels=[]
for number in (15, 16, 17, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48):
    page=next((root/'pages').glob(f'{number:02d}-*.svg'))
    tree=ET.parse(page)
    for group in tree.iter(ns+'g'):
        if group.get('data-component') != 'choice-card':
            continue
        surface=next(e for e in group if e.tag == ns+'rect' and e.get('fill')=='#293f76')
        label=next(group.iter(ns+'text'))
        ratio=contrast(label.get('fill'),surface.get('fill'))
        assert ratio>=4.5, (page.name, label.text, ratio)
        choice_labels.append(ratio)
print(f'{len(choice_labels)} Rangnava choice labels checked; minimum {min(choice_labels):.2f}:1 on the card surface (before feedback overlay).')

# Actual flat navigation text uses a known solid bar or selected surface.
nav_labels=[]
for page in (root/'pages').glob('*.svg'):
    tree=ET.parse(page)
    for target in tree.iter(ns+'g'):
        if target.get('data-component') != 'navigation-target':
            continue
        selected=target.get('data-selected')=='true'
        label=next(target.iter(ns+'text'))
        bg='#285365' if selected else '#111d49'
        ratio=contrast(label.get('fill'),bg)
        assert ratio>=4.5, (page.name,label.text,ratio)
        nav_labels.append(ratio)
print(f'{len(nav_labels)} navigation labels checked against flat backgrounds; minimum {min(nav_labels):.2f}:1 (before overlays).')
