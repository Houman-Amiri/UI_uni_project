"""Generate a static, editable component-state sheet; no PNG exports are written."""
from pathlib import Path
import base64
import html

root = Path(__file__).resolve().parent
out = root / 'components'
out.mkdir(exist_ok=True)
fonts = ''.join(
    f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,"
    f"{base64.b64encode((root/'fonts'/'woff2'/file).read_bytes()).decode()}) format('woff2');font-weight:{weight}}}"
    for family, file, weight in [('Lalezar','Lalezar-Regular.woff2',400),
                                  ('Vazirmatn','Vazirmatn-Regular.woff2',400),
                                  ('Vazirmatn','Vazirmatn-Bold.woff2',700)])
def text(x, y, label, size=20, color='#fff', family='Vazirmatn', weight=700):
    if label.endswith(('.', '!', '?', '؟', '…')):
        label += '\u200f'
    return f'<text x="{x}" y="{y}" text-anchor="middle" direction="rtl" unicode-bidi="plaintext" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{color}">{html.escape(label)}</text>'
def rect(x,y,w,h,fill,stroke,sw=2,rx=18):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def arrow(x,y,color):
    return f'<path d="M{x} {y} l14 9 -14 9z" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>'

states = [
    ('عادی', '#efb63b', '#ffe4a0', '#302348', '#283c70', '#86ace7', '#fff'),
    ('اشاره', '#ffd46a', '#fff1ba', '#302348', '#36558c', '#c4eaff', '#fff'),
    ('فوکوس', '#efb63b', '#ffe4a0', '#302348', '#283c70', '#86ace7', '#fff'),
    ('فشرده', '#cf902d', '#ffe4a0', '#302348', '#192b56', '#b3cef5', '#fff'),
    ('غیرفعال', '#c6cad6', '#eef1f7', '#343b4d', '#65728b', '#cbd5e5', '#fff'),
]
s = rect(0,0,1280,720,'#0c1032','none',0,0)
s += text(640,57,'حالت‌های اجزا',36,'#fff1bf','Lalezar',400)
s += text(640,87,'نمونهٔ بصری ایستا؛ فاصله و اندازهٔ کنترل‌ها در بوم ۱۲۸۰ پیکسل',18,'#d2def8',weight=400)
for i,(label,primary,outline,ink,secondary,line,fg) in enumerate(states):
    x = 65 + i*235
    s += f'<g id="state-{i+1}">' + text(x+100,137,label,20,'#fff1bf')
    for y,kind in ((160,'primary'),(290,'secondary')):
        fill,stroke,color = (primary,outline,ink) if kind=='primary' else (secondary,line,fg)
        s += f'<g id="{kind}-{i+1}" data-state="{label}">'
        if i==2: s += rect(x-5,y-5,210,74,'none','#fff1bf',3,24)
        s += rect(x,y+5,200,64,'#101831','#101831')
        s += rect(x,y,200,64,fill,stroke)
        s += text(x+100,y+36,'ادامه',21,color)+arrow(x+160,y+22,color)+'</g>'
    y=425
    s += f'<g id="icon-button-{i+1}" data-state="{label}">'
    if i==2:s+=rect(x+64,y-5,74,74,'none','#fff1bf',3,24)
    s+=rect(x+69,y,64,64,secondary,line)+f'<path d="M{x+87} {y+32} h28 m-10 -10 10 10 -10 10" fill="none" stroke="{fg}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>'
    s += '</g>'
s += text(640,268,'دکمهٔ اصلی • ۲۰۰ × ۶۴',18,'#d2def8',weight=400)
s += text(640,398,'دکمهٔ ثانویه • ۲۰۰ × ۶۴',18,'#d2def8',weight=400)
s += text(640,534,'دکمهٔ آیکونی • ۶۴ × ۶۴',18,'#d2def8',weight=400)
s += rect(195,570,890,100,'#1c2d59','#7898ca',2,24)
s += text(640,610,'فوکوس با قاب بیرونی مشخص است؛ غیرفعال علاوه بر رنگ، برچسب دارد.',19,'#fff',weight=400)
s += text(640,642,'ابعاد، کنتراست و حالت‌ها باید در اجرای نهایی دوباره آزمون شوند.',17,'#d2def8',weight=400)
svg = f'<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" lang="fa"><title>حالت‌های اجزای رابط</title><defs><style>{fonts}</style></defs><g id="component-state-sheet">{s}</g></svg>'
(out/'01-control-states.svg').write_text(svg, encoding='utf8')
print('Created vector component state sheet; no PNG exports written.')

# Selection cards and flat navigation, presented as static examples.
def star(cx, cy, color):
    return (f'<path d="M{cx} {cy-15} l4.5 9.5 10.5 1.5 -7.5 7.5 1.8 10.5 '
            f'-9.3 -5 -9.3 5 1.8 -10.5 -7.5 -7.5 10.5 -1.5z" '
            f'fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>')

def check(cx,cy,color):
    return f'<path d="M{cx-8} {cy} l6 6 12 -13" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'

s = rect(0,0,1280,720,'#0c1032','none',0,0)
s += text(640,52,'کارت و ناوبری',36,'#fff1bf','Lalezar',400)
s += text(640,84,'نمونه‌های ایستا برای بررسی ظاهر و حالت انتخاب',18,'#d2def8',weight=400)
s += text(640,125,'کارت انتخاب',22,'#fff1bf')
card_states = [
    ('عادی', '#293f76', '#93b1ec', '#fff', False),
    ('اشاره', '#36558c', '#c4eaff', '#fff', False),
    ('فوکوس', '#293f76', '#93b1ec', '#fff', False),
    ('انتخاب‌شده', '#285365', '#9bf4dc', '#fff', True),
    ('فشرده', '#192b56', '#b3cef5', '#fff', False),
    ('غیرفعال', '#596982', '#cbd5e5', '#fff', False),
]
for i, (state, fill, line, fg, selected) in enumerate(card_states):
    x=40+i*204; y=165
    s += f'<g id="card-{i+1}" data-state="{state}">'
    s += text(x+90,150,state,19,'#fff1bf')
    if state == 'فوکوس': s += rect(x-5,y-5,190,154,'none','#fff1bf',3,24)
    s += rect(x,y,180,144,fill,line,2,20)
    s += star(x+90,y+43,fg)
    s += text(x+90,y+93,'سیاره',22,fg)
    if selected:
        s += f'<circle cx="{x+155}" cy="{y+23}" r="14" fill="#143c43" stroke="#9bf4dc" stroke-width="2"/>'
        s += check(x+155,y+23,'#fff')
        s += text(x+90,y+124,'انتخاب شد',16,fg)
    elif state == 'غیرفعال':
        s += text(x+90,y+124,'در دسترس نیست',16,fg)
    s += '</g>'
s += text(640,345,'هر کارت ۱۸۰ × ۱۴۴ • فاصلهٔ افقی ۲۴ پیکسل',17,'#d2def8',weight=400)
s += text(640,402,'ناوبری تخت',22,'#fff1bf')
s += rect(140,432,1000,150,'#172651','#7292c4',2,26)
# Flat, non-nested independent targets; icons remain paired with words.
nav_items = [('خانه','home'),('نقشه','map'),('کمد','shirt'),('تنظیمات','settings')]
nav_states = [('عادی','#283c70','#86ace7'),('انتخاب‌شده','#285365','#9bf4dc'),
              ('فوکوس','#283c70','#86ace7'),('غیرفعال','#596982','#cbd5e5')]
paths = {
 'home':'M-12 -1 L0 -12 L12 -1 V12 H4 V4 H-4 V12 H-12 Z',
 'map':'M-13 -9 L-5 -12 L5 -8 L13 -11 V9 L5 12 L-5 8 L-13 11 Z M-5 -12 V8 M5 -8 V12',
 'shirt':'M-6 -11 L0 -7 L6 -11 L13 -6 L9 0 L7 -2 V12 H-7 V-2 L-9 0 L-13 -6 Z',
 'settings':'M-2 -11 H2 L2.6 -8.5 L4.6 -7.6 L6.8 -8.9 L9.6 -6.1 L8.3 -3.9 L9.2 -1.9 L11 -1 V3 L8.5 3.6 L7.6 5.6 L8.9 7.8 L6.1 10.6 L3.9 9.3 L1.9 10.2 L1 11 H-3 L-3.6 8.5 L-5.6 7.6 L-7.8 8.9 L-10.6 6.1 L-9.3 3.9 L-10.2 1.9 L-11 1 V-3 L-8.5 -3.6 L-7.6 -5.6 L-8.9 -7.8 L-6.1 -10.6 L-3.9 -9.3 L-1.9 -10.2 Z M3 0 A3 3 0 1 1 -3 0 A3 3 0 0 1 3 0 Z',
}
for i, ((label, icon), (state, fill, line)) in enumerate(zip(nav_items, nav_states)):
    x=160+(3-i)*240; y=468
    s += f'<g id="nav-{i+1}" data-state="{state}">'
    if state == 'فوکوس': s += rect(x-5,y-5,210,74,'none','#fff1bf',3,23)
    s += rect(x,y,200,64,fill,line,2,18)
    s += f'<path d="{paths[icon]}" transform="translate({x+164} {y+32})" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    s += text(x+77,y+36,label,20,'#fff')
    s += text(x+100,564,state,15,'#e4efff',weight=400)
    if state == 'انتخاب‌شده': s += check(x+18,y+32,'#fff')
    s += '</g>'
s += text(640,635,'انتخاب با علامت تیک و فوکوس با قاب بیرونی مشخص می‌شود.',19,'#fff',weight=400)
s += text(640,665,'چیدمان نمونه است؛ وضعیت‌ها و برچسب‌های واقعی باید در هر صفحه بررسی شوند.',17,'#d2def8',weight=400)
svg = f'<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" lang="fa"><title>کارت و ناوبری</title><defs><style>{fonts}</style></defs><g id="card-navigation-sheet">{s}</g></svg>'
(out/'02-cards-navigation.svg').write_text(svg, encoding='utf8')
print('Created card and navigation state sheet; no PNG exports written.')

# Complete interaction-state examples for navigation and settings controls.
s = rect(0,0,1280,720,'#0c1032','none',0,0)
s += text(640,51,'ناوبری و تنظیمات',36,'#fff1bf','Lalezar',400)
s += text(640,83,'حالت‌های بصری • بدون عملکرد تعاملی',18,'#d2def8',weight=400)
control_states = [
    ('عادی','#283c70','#86ace7','#3b9b86'),
    ('اشاره','#36558c','#c4eaff','#327d6d'),
    ('فوکوس','#283c70','#86ace7','#3b9b86'),
    ('فشرده','#192b56','#b3cef5','#287662'),
    ('غیرفعال','#596982','#cbd5e5','#65728b'),
]
for i,(state,fill,line,toggle_fill) in enumerate(control_states):
    x=65+235*i
    s += f'<g id="settings-state-{i+1}" data-state="{state}">'
    s += text(x+100,127,state,20,'#fff1bf')
    # Navigation target, icon and text paired in every state.
    y=149
    s += f'<g id="nav-state-{i+1}" data-state="{state}">'
    if state == 'فوکوس': s += rect(x-5,y-5,210,74,'none','#fff1bf',3,24)
    s += rect(x,y,200,64,fill,line)
    s += f'<path d="{paths["map"]}" transform="translate({x+164} {y+32})" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    s += text(x+77,y+36,'نقشه',21,'#fff')+'</g>'
    # Toggle has an explicit word and an independent 96x56 visual target.
    y=294; tx=x+52
    s += f'<g id="toggle-state-{i+1}" data-state="{state}">'
    if state == 'فوکوس': s += rect(tx-5,y-5,106,66,'none','#fff1bf',3,33)
    s += rect(tx,y,96,56,toggle_fill,line,2,28)
    knob=tx+28 if state!='غیرفعال' else tx+68
    s += f'<circle cx="{knob}" cy="{y+28}" r="21" fill="#fff"/>'
    s += text(tx+(68 if state!='غیرفعال' else 28),y+34,'روشن' if state!='غیرفعال' else 'خاموش',12, '#fff' if state in ('اشاره','فشرده','غیرفعال') else '#091a18')+'</g>'
    # Slider target is a full 200x56 area, not just the narrow track.
    y=445
    s += f'<g id="slider-state-{i+1}" data-state="{state}">'
    if state == 'فوکوس': s += rect(x-5,y-5,210,66,'none','#fff1bf',3,23)
    s += rect(x,y,200,56,fill,line,2,18)
    s += rect(x+20,y+23,160,10,'#101831','#101831',0,5)
    s += rect(x+20,y+23,100,10,'#ffd36b','#ffd36b',0,5)
    s += f'<circle cx="{x+120}" cy="{y+28}" r="13" fill="#fff1bf" stroke="#91632e" stroke-width="2"/>'
    s += '</g></g>'
s += text(640,251,'ناوبری • هدف ۲۰۰ × ۶۴',18,'#d2def8',weight=400)
s += text(640,398,'کلید روشن و خاموش • هدف ۹۶ × ۵۶',18,'#d2def8',weight=400)
s += text(640,548,'تنظیم مقدار • هدف ۲۰۰ × ۵۶',18,'#d2def8',weight=400)
s += rect(140,581,1000,94,'#1c2d59','#7898ca',2,24)
s += text(640,620,'وضعیت کلید با متن و جای دکمه مشخص است، نه فقط با رنگ.',19,'#fff',weight=400)
s += text(640,649,'غیرفعال و فوکوس نمونه‌اند؛ آزمون کنتراست و کاربردپذیری در اجرا لازم است.',17,'#d2def8',weight=400)
svg = f'<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" lang="fa"><title>ناوبری و تنظیمات</title><defs><style>{fonts}</style></defs><g id="navigation-settings-sheet">{s}</g></svg>'
(out/'03-navigation-settings.svg').write_text(svg, encoding='utf8')
print('Created navigation and settings state sheet; no PNG exports written.')

# Vector icon inventory, with the same artwork shown at three display scales.
icon_paths = {
    'home':'M3 11 12 3l9 8v9h-6v-6H9v6H3z',
    'back':'M4 12h16 M13 5l7 7-7 7',
    'play':'M8 4v16l12-8z',
    'map':'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z M9 3v15 M15 6v15',
    'pause':'M8 5v14 M16 5v14',
    'settings':'M10 2h4l.6 2.5 2 .9 2.2-1.3 2.8 2.8-1.3 2.2.9 2L23 10v4l-2.5.6-.9 2 1.3 2.2-2.8 2.8-2.2-1.3-2 .9L14 23h-4l-.6-2.5-2-.9-2.2 1.3-2.8-2.8 1.3-2.2-.9-2L1 14v-4l2.5-.6.9-2L3.1 5.2l2.8-2.8 2.2 1.3 2-.9z M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0z',
    'star':'M12 2l3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z',
    'check':'M4 12l5 5L20 6',
    'lock':'M6 10h12v11H6z M9 10V7a3 3 0 0 1 6 0v3',
}
def vector_icon(name, x, y, size, color='#fff'):
    return (f'<g transform="translate({x} {y}) scale({size/24})" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{icon_paths[name]}"/></g>')
s = rect(0,0,1280,720,'#0c1032','none',0,0)
s += text(640,51,'آیکن‌ها و نشان‌ها',36,'#fff1bf','Lalezar',400)
s += text(640,83,'دارایی‌های برداری • سه اندازهٔ نمایش',18,'#d2def8',weight=400)
icons_inventory = [('خانه','home'),('بازگشت','back'),('شروع','play'),('نقشه','map'),('مکث','pause'),('تنظیمات','settings')]
for i,(label,name) in enumerate(icons_inventory):
    x=1060-i*170
    s += f'<g id="icon-{name}" data-label="{label}">'
    s += text(x,133,label,19,'#fff1bf')
    for j,(size,y) in enumerate(((24,160),(48,218),(72,304))):
        s += f'<g id="icon-{name}-{size}">' + vector_icon(name,x-size/2,y,size,'#d5e8ff') + '</g>'
    s += '</g>'
for y, label in [(180,'۲۴'),(250,'۴۸'),(350,'۷۲')]:
    s += text(75,y,label,16,'#b9cae9',weight=400)
s += text(640,414,'نشان‌های متنی',22,'#fff1bf')
badges=[('پیشرفت','مرحله ۲ از ۶','star'),('بازخورد','انجام شد','check'),('قفل','هنوز باز نشده','lock')]
for i,(state,label,icon) in enumerate(badges):
    x=190+(2-i)*310; y=450
    s += f'<g id="badge-{icon}" data-label="{label}">'
    s += text(x+140,y-10,state,17,'#d2def8',weight=400)
    s += rect(x,y,280,64,'#223968','#86ace7',2,22)
    s += vector_icon(icon,x+232,y+18,28,'#fff1bf')
    s += text(x+112,y+40,label,19,'#fff')+'</g>'
s += rect(140,561,1000,104,'#1c2d59','#7898ca',2,24)
s += text(640,599,'آیکن‌ها با متن همراه‌اند؛ اندازهٔ نقش، اندازهٔ ناحیهٔ لمس نیست.',19,'#fff',weight=400)
s += text(640,631,'برای کنترل مستقل هدف حداقل ۵۶ × ۵۶ و فاصلهٔ ۱۶ پیکسل لازم است.',17,'#d2def8',weight=400)
svg = f'<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" lang="fa"><title>آیکن‌ها و نشان‌ها</title><defs><style>{fonts}</style></defs><g id="icon-badge-sheet">{s}</g></svg>'
(out/'04-icons-badges.svg').write_text(svg, encoding='utf8')
print('Created vector icons and badges sheet; no PNG exports written.')
