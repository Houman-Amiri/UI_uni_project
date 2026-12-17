"""Build the downloadable student design package in an isolated temporary folder.
Requires Pillow, arabic-reshaper, python-bidi, Node.js and @resvg/resvg-js (available on NODE_PATH).
Never changes the original PNG exports. SVG art is live vector where available;
character and illustrated artwork remains raster and is supplied as PNG.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET
from PIL import Image, ImageDraw, ImageFont, features
import arabic_reshaper
from bidi.algorithm import get_display
import json, os, shutil, subprocess

root=Path(__file__).resolve().parent
repo=root.parent
output=Path(os.environ.get('DELIVERY_OUTPUT', repo/'MyBrainGalaxy-design-deliverables.zip'))
ns='{http://www.w3.org/2000/svg}'

def load_sheet(name):
    tree=ET.parse(root/'components'/name)
    return (next(tree.iter(ns+'defs')),
            {e.get('id'):e for e in tree.iter() if e.get('id')})

def asset_svg(defs, group, view):
    x,y,w,h=view
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}" lang="fa">'
            +ET.tostring(defs,encoding='unicode')+ET.tostring(group,encoding='unicode')+'</svg>')

def crop_art(source, target):
    im=Image.open(source).convert('RGBA')
    a=im.getchannel('A').point(lambda v: 255 if v>=32 else 0)
    box=a.getbbox()
    if box:
        l,t,r,b=box; box=(max(0,l-4),max(0,t-4),min(im.width,r+4),min(im.height,b+4))
        im=im.crop(box)
    im.save(target,optimize=True)

def paste_fit(canvas, im, box):
    x,y,w,h=box; im=im.convert('RGBA'); im.thumbnail((w,h),Image.Resampling.LANCZOS)
    canvas.alpha_composite(im,(round(x+(w-im.width)/2),round(y+(h-im.height)/2)))

def draw_text(draw,xy,text,font,fill,anchor='mm'):
    kw={'font':font,'fill':fill,'anchor':anchor}
    if features.check('raqm'):
        kw.update(direction='rtl',language='fa')
    else:
        text=get_display(arabic_reshaper.reshape(text))
    draw.text(xy,text,**kw)

with TemporaryDirectory(prefix='brain-galaxy-') as tmp:
    base=Path(tmp)/'MyBrainGalaxy'; base.mkdir()
    screen_svg=base/'01-pages'/'svg'; screen_png=base/'01-pages'/'png-2x'
    comp_svg=base/'02-components'/'svg'; comp_png=base/'02-components'/'png-3x'
    arts=base/'03-illustrations-png'; sheets=base/'04-reference-sheets-png'
    for d in (screen_svg,screen_png,comp_svg,comp_png,arts,sheets):d.mkdir(parents=True)
    jobs=[]
    for page in sorted((root/'pages').glob('*.svg')):
        target=screen_svg/page.name;shutil.copyfile(page,target)
        jobs.append({'svg':str(target),'png':str(screen_png/(page.stem+'.png')),'scale':2})

    defs1,g1=load_sheet('01-control-states.svg')
    defs2,g2=load_sheet('02-cards-navigation.svg')
    defs3,g3=load_sheet('03-navigation-settings.svg')
    defs4,g4=load_sheet('04-icons-badges.svg')
    def emit(category,name,defs,group,box):
        path=comp_svg/category/(name+'.svg');path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(asset_svg(defs,group,box),encoding='utf8')
        png=comp_png/category/(name+'.png')
        jobs.append({'svg':str(path),'png':str(png),'scale':3})
    states=('normal','hover','focus','pressed','disabled')
    for i,state in enumerate(states):
        x=65+i*235
        for typ,y in (('primary',160),('secondary',290)):
            emit('buttons',f'{typ}-{state}',defs1,g1[f'{typ}-{i+1}'],(x-8,y-8,216,85))
        emit('buttons',f'icon-button-{state}',defs1,g1[f'icon-button-{i+1}'],(x+61,417,80,80))
        emit('navigation',f'nav-{state}',defs3,g3[f'nav-state-{i+1}'],(x-8,141,216,80))
        emit('settings',f'toggle-{state}',defs3,g3[f'toggle-state-{i+1}'],(x+44,286,112,72))
        emit('settings',f'slider-{state}',defs3,g3[f'slider-state-{i+1}'],(x-8,437,216,72))
    for i,state in enumerate(('normal','hover','focus','selected','pressed','disabled')):
        x=40+i*204
        emit('cards',f'choice-{state}',defs2,g2[f'card-{i+1}'],(x-8,157,196,160))
    for i,name in enumerate(('home','back','play','map','pause','settings')):
        x=1060-i*170
        for size,y in ((24,160),(48,218),(72,304)):
            emit('icons',f'{name}-{size}',defs4,g4[f'icon-{name}-{size}'],(x-size/2-2,y-2,size+4,size+4))
    for i,name in enumerate(('star','check','lock')):
        x=190+(2-i)*310
        emit('badges',f'badge-{name}',defs4,g4[f'badge-{name}'],(x-4,446,288,72))

    jobfile=base/'render-jobs.json';jobfile.write_text(json.dumps(jobs),encoding='utf8')
    subprocess.run(['node',str(root/'render_delivery.cjs'),str(jobfile),str(root/'fonts')],check=True)
    jobfile.unlink()
    # 2x screen PNGs use a 256-color palette to keep the package downloadable.
    # Images are generated from current SVGs, not old exports.
    for png in screen_png.glob('*.png'):
        im=Image.open(png).convert('RGB')
        assert im.size==(2560,1440), (png,im.size)
        im.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(png,optimize=True)
    for person in range(1,7):
        d=arts/'residents';d.mkdir(exist_ok=True)
        for state in ('neutral','happy','sad','angry','surprised'):
            source=root/'story-assets'/'residents'/'normalized'/f'{person:02d}-{state}.png'
            crop_art(source,d/source.name)
    d=arts/'guide';d.mkdir(exist_ok=True)
    for source in sorted((root/'story-assets/guide/normalized').glob('*.png')):crop_art(source,d/source.name)
    d=arts/'devices';d.mkdir(exist_ok=True)
    for source in sorted((root/'story-assets/objects/normalized').glob('*.png')):crop_art(source,d/source.name)
    d=arts/'wardrobe-icons';d.mkdir(exist_ok=True)
    for source in sorted((root/'assets').glob('*-child-cutout.png')):crop_art(source,d/source.name)
    crop_art(root/'assets/astronaut-cutout.png',arts/'astronaut.png')
    # Existing scene illustrations are delivered individually; no generation claims.
    d=arts/'backgrounds';d.mkdir(exist_ok=True)
    for source in sorted((root/'story-assets/scenes').glob('*')):
        if source.suffix.lower() in ('.jpg','.png'):shutil.copyfile(source,d/source.name)
    shutil.copyfile(root/'assets/galaxy.png',d/'galaxy.png')
    d=arts/'game-stimuli';d.mkdir(exist_ok=True)
    for source in sorted((root/'story-assets/stimuli').iterdir()):
        if source.suffix.lower() in ('.png','.json'):shutil.copyfile(source,d/source.name)

    titlefont=ImageFont.truetype(str(root/'fonts/Vazirmatn-Bold.ttf'),46)
    labelfont=ImageFont.truetype(str(root/'fonts/Vazirmatn-Regular.ttf'),25)
    smallfont=ImageFont.truetype(str(root/'fonts/Vazirmatn-Regular.ttf'),21)
    # Reference-style overview: variants in aligned rows, with isolated assets.
    sheet=Image.new('RGBA',(2400,1430),'white');draw=ImageDraw.Draw(sheet)
    draw_text(draw,(1200,55),'اجزای رابط • حالت‌های بصری',titlefont,'#18234d')
    samples=[('buttons','primary','دکمهٔ اصلی'),('buttons','secondary','دکمهٔ ثانویه'),('navigation','nav','ناوبری'),('settings','toggle','کلید'),('settings','slider','کنترل مقدار')]
    state_labels=['عادی','اشاره','فوکوس','فشرده','غیرفعال']
    for i,label in enumerate(state_labels):draw_text(draw,(370+i*400,125),label,labelfont,'#243761')
    for row,(cat,prefix,label) in enumerate(samples):
        y=165+row*205
        draw_text(draw,(125,y+72),label,labelfont,'#243761')
        for i,state in enumerate(states):
            x=210+i*400
            draw.rounded_rectangle((x,y,x+320,y+145),radius=20,fill='#142139')
            paste_fit(sheet,Image.open(comp_png/cat/f'{prefix}-{state}.png'),(x+12,y+8,296,129))
    draw_text(draw,(1200,1280),'هر جزء به‌صورت SVG مستقل و PNG شفاف نیز در بسته موجود است.',labelfont,'#243761')
    sheet.convert('RGB').save(sheets/'01-interface-variants.png',optimize=True)
    sheet=Image.new('RGBA',(2400,2200),'white');draw=ImageDraw.Draw(sheet)
    draw_text(draw,(1200,55),'ساکنان رنگ‌نوا • پنج حالت چهره',titlefont,'#18234d')
    for i in range(6):draw_text(draw,(345+i*365,125),f"دوست {str(i+1).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))}",labelfont,'#243761')
    rows=[('neutral','معمولی'),('happy','شادی'),('sad','غم'),('angry','عصبانیت'),('surprised','تعجب')]
    for row,(state,label) in enumerate(rows):
        y=160+row*385;draw_text(draw,(95,y+170),label,smallfont,'#243761')
        for i in range(6):
            x=190+i*365
            draw.rounded_rectangle((x,y,x+310,y+325),radius=26,fill='#f0f4fb',outline='#c6d4eb',width=2)
            paste_fit(sheet,Image.open(arts/'residents'/f'{i+1:02d}-{state}.png'),(x+15,y+10,280,305))
    sheet.convert('RGB').save(sheets/'02-resident-expressions.png',optimize=True)
    sheet=Image.new('RGBA',(2400,1500),'white');draw=ImageDraw.Draw(sheet)
    draw_text(draw,(1200,55),'راهنما، دستگاه‌ها و لوازم',titlefont,'#18234d')
    all_art=[arts/'astronaut.png']+sorted((arts/'guide').glob('*.png'))+sorted((arts/'devices').glob('*.png'))+sorted((arts/'wardrobe-icons').glob('*.png'))
    art_labels={'astronaut':'فضانورد','angry':'عصبانی','happy':'شاد','sad':'غمگین','surprised':'متعجب','rotation-machine':'چرخش‌نما','shadow-machine':'سایه‌نما','shape-machine':'شکل‌ساز','backpack':'کوله','button':'دکمه','crown':'تاج','helmet':'کلاه','home':'خانه','map':'نقشه','settings':'تنظیمات','shirt':'لباس','star':'ستاره','suit':'لباس فضایی'}
    for i,p in enumerate(all_art):
        col=i%6;row=i//6;x=65+col*385;y=120+row*330
        draw.rounded_rectangle((x,y,x+335,y+275),radius=24,fill='#f0f4fb',outline='#c6d4eb',width=2)
        paste_fit(sheet,Image.open(p),(x+15,y+10,305,240))
        draw_text(draw,(x+167,y+290),art_labels.get(p.stem.replace('-child-cutout',''),p.stem),smallfont,'#243761')
    sheet.convert('RGB').save(sheets/'03-characters-devices-items.png',optimize=True)
    sheet=Image.new('RGBA',(2400,1500),'white');draw=ImageDraw.Draw(sheet)
    draw_text(draw,(1200,55),'محرک‌های نمونهٔ سایه‌زار',titlefont,'#18234d')
    stimulus_samples=[('rocket.png','موشک'),('rocket-silhouette.png','سایهٔ موشک'),
      ('telescope.png','تلسکوپ'),('telescope-silhouette.png','سایهٔ تلسکوپ'),
      ('satellite.png','ماهواره'),('satellite-silhouette.png','سایهٔ ماهواره'),
      ('rocket-incomplete.png','شکل ناقص'),('rocket-piece.png','قطعهٔ موشک'),
      ('rocket-variant-round.png','موشک مشابه'),('rocket-variant-wide.png','موشک پهن'),
      ('shuttle.png','شاتل'),('shuttle-rotated-90.png','شاتل چرخیده')]
    for i,(name,label) in enumerate(stimulus_samples):
        col=i%6;row=i//6;x=65+col*385;y=140+row*380
        draw.rounded_rectangle((x,y,x+335,y+305),radius=24,fill='#eef3fa',outline='#c6d4eb',width=2)
        paste_fit(sheet,Image.open(arts/'game-stimuli'/name),(x+15,y+10,305,280))
        draw_text(draw,(x+167,y+330),label,smallfont,'#243761')
    draw_text(draw,(1200,1100),'این محرک‌ها نمونهٔ طراحی‌اند و اعتبارسنجی تخصصی نشده‌اند.',labelfont,'#243761')
    sheet.convert('RGB').save(sheets/'04-shadowzar-stimuli.png',optimize=True)
    shutil.copyfile(repo/'design-spec.md',base/'design-spec.md')
    shutil.copyfile(root/'PROJECT_PLAN.md',base/'project-plan.md')
    shutil.copytree(root/'fonts',base/'fonts')
    guide='''# راهنمای بستهٔ طراحی «کهکشان ذهن من»\n\n- `01-pages/svg`: ۵۰ صفحهٔ SVG مستقل.\n- `01-pages/png-2x`: PNG تازهٔ همان ۵۰ صفحه در ۲۵۶۰×۱۴۴۰؛ برای کاهش حجم، رنگ‌ها به ۲۵۶ رنگ در هر تصویر تبدیل شده‌اند.\n- `02-components/svg`: هر دکمه، حالت، کارت، ناوبری، کنترل، آیکن و نشان به‌صورت SVG مجزا و برداری.\n- `02-components/png-3x`: نسخهٔ PNG شفاف هر جزء در مقیاس سه‌برابر.\n- `03-illustrations-png`: تصویرهای مستقل ساکنان، راهنما، دستگاه‌ها، لباس‌ها، محرک‌های بازی و پس‌زمینه‌ها. این تصویرسازی‌ها رستری هستند و SVG برداری نیستند.\n- `04-reference-sheets-png`: شیت‌های مروری شبیه برگه‌های مرجع؛ فایل‌های اصلی هر جزء جداگانه در پوشه‌های قبل‌اند.\n\nاین‌ها فایل‌های بصری ثابت هستند، نه رابط اجرایی. آزمون با کودکان و اعتبارسنجی تخصصی انجام نشده است. SVG صفحه‌ها تصاویر رستری جاسازی‌شده دارند. PNGهای قدیمی مخزن تغییر نکرده‌اند و در این بسته استفاده نشده‌اند.\n'''
    (base/'README-FA.md').write_text(guide,encoding='utf8')
    entries=[f for f in sorted(base.rglob('*')) if f.is_file()]
    assert len(list(screen_svg.glob('*.svg')))==50
    assert len(list(screen_png.glob('*.png')))==50
    assert len(list(comp_svg.rglob('*.svg')))==len(list(comp_png.rglob('*.png')))==57
    assert len(list(sheets.glob('*.png')))==4
    with ZipFile(output,'w',ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for p in entries:z.write(p,Path('MyBrainGalaxy')/p.relative_to(base))
with ZipFile(output) as z:
    assert z.testzip() is None
    print(f'{output.name}: {len(z.namelist())} files, {output.stat().st_size/1024/1024:.1f} MiB, integrity OK')
