"""Generate normalized derivatives only; original art and exports are never changed.

Requires Pillow, numpy and scipy. Source images remain alongside derivatives.
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageChops
from scipy.ndimage import binary_propagation, distance_transform_edt

root=Path(__file__).resolve().parent/'story-assets'
states=('neutral','happy','sad','angry','surprised')

def remove_edge_spill(im):
    a=np.array(im.convert('RGBA')); c=a[:,:,:3].astype(np.int16);alpha=a[:,:,3]
    d=np.minimum(c[:,:,0],c[:,:,2])-c[:,:,1]
    boundary=distance_transform_edt(alpha>0)<=3
    pink=boundary&(alpha>0)&(c[:,:,0]>150)&(c[:,:,2]>135)&(d>75)
    safe=(alpha>220)&~pink
    if pink.any() and safe.any():
        _,indices=distance_transform_edt(~safe,return_indices=True)
        a[pink,:3]=a[indices[0][pink],indices[1][pink],:3]
        a[:,:,3][pink]=np.minimum(alpha[pink],np.clip((145-d[pink])*255/70,0,255)).astype(np.uint8)
    return Image.fromarray(a)

def virtual(im):
    canvas=Image.new('RGBA',(1024,572)); im=im.copy();im.thumbnail(canvas.size,Image.Resampling.LANCZOS)
    canvas.alpha_composite(im,((1024-im.width)//2,(572-im.height)//2));return canvas

def union(a,b):
    if a is None:return b
    if b is None:return a
    return min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])

def compose(im,box,size=(512,640),within=(480,610)):
    crop=im.crop(box);crop.thumbnail(within,Image.Resampling.LANCZOS)
    out=Image.new('RGBA',size);out.alpha_composite(crop,((size[0]-crop.width)//2,(size[1]-crop.height)//2));return remove_edge_spill(out)

folder=root/'residents'; dest=folder/'normalized';dest.mkdir(exist_ok=True); manifest={}
for number in range(1,7):
    label=f'{number:02}'; images={};bounds=None
    for state in states:
        stem=f'{label}-'+('clean' if state=='neutral' and number in (3,5) else state)+'-transparent.png'
        p=folder/stem
        im=virtual(remove_edge_spill(Image.open(p)))
        # Low-alpha speckles left by background removal can span the source
        # canvas; they should not determine a resident's shared crop.
        alpha=im.getchannel('A').point(lambda a:255 if a>=32 else 0)
        bounds=union(bounds,alpha.getbbox());images[state]=(im,stem)
    assert bounds is not None
    manifest[label]={}
    for state,(im,stem) in images.items():
        name=f'{label}-{state}.png';compose(im,bounds).save(dest/name,optimize=True)
        manifest[label][state]={'file':name,'source':stem}
(dest/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

# Clean and normalize machine artwork; no source is overwritten.
folder=root/'objects';dest=folder/'normalized';dest.mkdir(exist_ok=True)
for name in ('shadow','shape','rotation'):
    src=folder/f'{name}-machine-transparent.png';im=remove_edge_spill(Image.open(src));bbox=im.getchannel('A').point(lambda a:255 if a>=16 else 0).getbbox()
    compose(im,bbox,(512,512),(470,470)).save(dest/f'{name}-machine.png',optimize=True)
# Start from original magenta-backdrop portraits so cropping stays reproducible.
folder=root/'guide';dest=folder/'normalized';dest.mkdir(exist_ok=True)
for name in ('happy','sad','angry','surprised'):
    a=np.array(Image.open(folder/f'{name}.png').convert('RGBA'))
    rgb=a[:,:,:3].astype(np.int16);r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2];d=np.minimum(r,b)-g
    mask=(r>150)&(b>135)&(d>65);seed=np.zeros(mask.shape,dtype=bool)
    seed[0,:]=mask[0,:];seed[-1,:]=mask[-1,:];seed[:,0]=mask[:,0];seed[:,-1]=mask[:,-1]
    bg=binary_propagation(seed,mask=mask);a[:,:,3][bg]=np.clip((130-d[bg])*255/65,0,255).astype(np.uint8)
    im=remove_edge_spill(Image.fromarray(a));box=im.getchannel('A').point(lambda a:255 if a>=16 else 0).getbbox()
    compose(im,box).save(dest/f'{name}.png',optimize=True)
print('30 residents, four guide portraits and three machine derivatives generated. Source art and exports were not modified.')
