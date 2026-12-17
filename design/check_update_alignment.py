"""Check text centering, icon clearances and RTL punctuation in generated pages.

Requires uharfbuzz. Width checks use shaped advance widths; they do not replace
visual inspection on the target renderer.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
import re
import uharfbuzz as hb

root=Path(__file__).resolve().parent
ns='{http://www.w3.org/2000/svg}'
face=hb.Face((root/'fonts/Vazirmatn-Bold.ttf').read_bytes())
font=hb.Font(face);font.scale=(face.upem,face.upem)
count=0; minimum=float('inf')
for page in sorted((root/'pages').glob('*.svg')):
    tree=ET.parse(page)
    for group in tree.iter(ns+'g'):
        if group.get('data-component')!='button':
            continue
        label=next(e for e in group if e.tag==ns+'text')
        candidates=[e for e in group if e.tag in (ns+'rect',ns+'image')]
        surface=min(candidates, key=lambda e:float(e.get('y')))
        x,y,w=float(surface.get('x')),float(surface.get('y')),float(surface.get('width'))
        assert float(label.get('x'))==x+w/2 and label.get('text-anchor')=='middle', (page,label.text)
        body=(label.text or '').rstrip('\u200f')
        buf=hb.Buffer();buf.add_str(body);buf.guess_segment_properties();hb.shape(font,buf)
        width=sum(pos.x_advance for pos in buf.glyph_positions)*float(label.get('font-size'))/face.upem
        image=surface.tag==ns+'image'
        assert float(label.get('y'))==y+(38 if image else 37), (page,body)
        icon_x=x+w-44
        gap=icon_x-(x+w/2+width/2)
        assert gap>=8, (page,body,round(gap,2))
        minimum=min(minimum,gap);count+=1
    for text in tree.iter(ns+'text'):
        value=text.text or ''
        if value.rstrip('\u200f').endswith(('.', '!', '?', '؟', '…')):
            assert value.endswith('\u200f'), (page,value)
assert count
print(f'{count} button labels centered; shaped text/icon gap at least {minimum:.1f}px. RTL punctuation marks present.')
