"""Embed optimized copies of local raster art in generated SVGs.

Run after the generators. Original artwork and PNG exports remain untouched.
Requires Pillow; data-source records the editable source file for each image.
"""
from pathlib import Path
import base64
from io import BytesIO
import re
from PIL import Image

root = Path(__file__).resolve().parent
pattern = re.compile(r'<image\b[^>]*?/>')
attr = re.compile(r'([\w:-]+)="([^"]*)"')
cache = {}

def embed(match, page):
    tag = match.group()
    a = dict(attr.findall(tag))
    href = a.get('href', '')
    if not href.startswith('../'):
        return tag
    source = (page.parent / href).resolve()
    if not source.is_relative_to(root) or not source.is_file():
        raise ValueError(f'Invalid image source: {href}')
    # Twice the displayed size retains detail on common high-density displays.
    # Nested SVG crops retain their full declared image coordinate system.
    width = min(1408, max(1, round(float(a.get('width', '1280')) * 2)))
    height = min(1408, max(1, round(float(a.get('height', '720')) * 2)))
    key = (source, width, height)
    if key not in cache:
        image = Image.open(source).convert('RGBA')
        image.thumbnail((width, height), Image.Resampling.LANCZOS)
        buf = BytesIO()
        if image.getchannel('A').getextrema() == (255, 255):
            image.convert('RGB').save(buf, 'JPEG', quality=88, optimize=True, subsampling=0)
            mime = 'jpeg'
        else:
            image.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(buf, 'PNG', optimize=True)
            mime = 'png'
        cache[key] = f'data:image/{mime};base64,' + base64.b64encode(buf.getvalue()).decode('ascii')
    return tag.replace(f'href="{href}"', f'data-source="{href}" href="{cache[key]}"', 1)

for page in sorted((root / 'pages').glob('*.svg')):
    svg = page.read_text(encoding='utf8')
    page.write_text(pattern.sub(lambda match: embed(match, page), svg), encoding='utf8')
print('Embedded local images in SVG pages; source art and PNG exports unchanged.')
