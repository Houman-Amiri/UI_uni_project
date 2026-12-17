from pathlib import Path
import base64, html, json
from itertools import count

# Reusable groups need unique IDs so they never shadow gradient definitions.
group_ids = count(1)
root=Path(__file__).resolve().parent
text_metrics = json.loads((root/'text-metrics.json').read_text(encoding='utf8'))
fonts=''.join(f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,{base64.b64encode((root/'fonts'/'woff2'/filename).read_bytes()).decode()}) format('woff2');font-weight:{weight}}}" for family,filename,weight in [('Lalezar','Lalezar-Regular.woff2',400),('Vazirmatn','Vazirmatn-Regular.woff2',400),('Vazirmatn','Vazirmatn-Bold.woff2',700)])
icons={
'home':'M3 11 12 3l9 8v9h-6v-6H9v6H3z','back':'M4 12h16M13 5l7 7-7 7','play':'M8 4v16l12-8z','star':'M12 2l3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z','settings':'M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M18.4 5.6 17 7M7 17l-1.4 1.4 M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0z','shirt':'M8 4l4 2 4-2 5 4-3 4-2-1v9H8v-9l-2 1-3-4z','map':'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z M9 3v15 M15 6v15','user':'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z M4 21a8 8 0 0 1 16 0','sound':'M4 9h4l5-4v14l-5-4H4z M16 9a5 5 0 0 1 0 6 M19 6a9 9 0 0 1 0 12','pause':'M8 5v14M16 5v14','check':'M4 12l5 5L20 6','lock':'M6 10h12v11H6z M9 10V7a3 3 0 0 1 6 0v3','help':'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M9.5 9a2.5 2.5 0 1 1 4 2c-1 .7-1.5 1.4-1.5 2.5 M12 17h.01','refresh':'M20 7v5h-5 M4 17v-5h5 M5 9a7 7 0 0 1 12-3l3 6 M19 15a7 7 0 0 1-12 3l-3-6','music':'M9 18V5l10-2v13 M9 8l10-2 M9 18a3 3 0 1 1-6 0 3 3 0 0 1 6 0 M19 16a3 3 0 1 1-6 0 3 3 0 0 1 6 0','close':'M5 5l14 14M19 5L5 19','spark':'M12 2l2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5z'}
def rect(x,y,w,h,fill,rx=20,stroke='none',sw=0,extra=''):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def text(x,y,s,size=24,color='#f7f6ff',font='Vazirmatn',weight=400,anchor='middle',extra=''):
 # Center anchoring is independent of text direction in SVG renderers.
 if anchor == 'end':
  key = f'{font}|{weight}|{size}|{s}'
  x -= text_metrics[key] / 2
  anchor = 'middle'
 # A trailing RTL mark binds sentence punctuation to the end of the RTL run,
 # without changing the stored wording or replacing editable text with paths.
 if s.endswith(('.', '!', '?', '؟', '…')):
  s += '\u200f'
 return f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" direction="rtl" unicode-bidi="plaintext" {extra}>{html.escape(s)}</text>'
def ico(name,x,y,size=28,color='#ffffff',sw=2):
 art = {'home':'home','map':'map','settings':'settings','star':'star','shirt':'shirt'}
 if name in art:
  return f'<image href="../assets/{art[name]}-child-cutout.png" x="{x}" y="{y}" width="{size}" height="{size}" preserveAspectRatio="xMidYMid meet"/>'
 return f'<g transform="translate({x} {y}) scale({size/24})" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"><path d="{icons[name]}"/></g>'
def panel(x,y,w,h):return f'<g id="panel-{next(group_ids)}" data-component="panel">{rect(x,y+8,w,h,"#080f31",28)}{rect(x,y,w,h,"url(#panel)",28,"#7289c8",2)}{rect(x+6,y+6,w-12,h-12,"none",23,"#ffffff",1)}</g>'
def btn(x,y,w,label,icon='play',kind='gold'):
 colors={'gold':('url(#gold)','#ffe8a4','#8a4f23','#35254c'),'blue':('url(#blue)','#a1e6ff','#142b82','#ffffff'),'purple':('url(#purple)','#d3b8ff','#2b1d7b','#ffffff'),'dark':('#283c70','#86ace7','#101b4c','#ffffff')};fill,line,shadow,fg=colors[kind]
 if kind == 'gold':
  surface = f'<image href="../assets/button-child-cutout.png" x="{x}" y="{y}" width="{w}" height="68" preserveAspectRatio="none"/>'
  fg = '#35254c'
 else:
  surface = rect(x,y+4,w,64,shadow,19)+rect(x,y,w,64,fill,19,line,2)
 label_y=y+(38 if kind=='gold' else 37)
 icon_y=y+(20 if kind=='gold' else 18)
 return f'<g id="button-{icon}-{next(group_ids)}" data-component="button">{surface}{text(x+w/2,label_y,label,21,fg,weight=700)}{ico(icon,x+w-44,icon_y,28,fg)}</g>'
def iconbtn(x,y,ic):return rect(x,y+4,58,58,'#111a4e',18)+rect(x,y,58,58,'url(#blue)',18,'#9be2ff',2)+ico(ic,x+15,y+15,28)
def chip(x,y,w,label,ic='star'):
 # Optical baselines account for the distinct Persian ascenders/descenders.
 baseline={'دوست رنگ‌نوایی':25, 'سیاره رنگ‌نوا':25, 'فضانورد کوچولو':24.5}.get(label,24)
 return f'<g id="chip-{next(group_ids)}" data-component="chip">'+rect(x,y,w,42,'#14254f',21,'#6a8bba',1.5)+ico(ic,x+w-33,y+10,22,'#ffdb70')+text(x+w/2,y+baseline,label,16,'#fff',weight=700)+'</g>'
def choice_card(x,y,w,h,content,card_id,rx=22):
 # Shared normal-state card from the component kit; content stays independently editable.
 return (f'<g id="{card_id}" data-component="choice-card" data-state="normal">'
  +rect(x,y+5,w,h,'#101a42',rx)
  +rect(x,y,w,h,'#293f76',rx,'#93b1ec',2)
  +content+'</g>')
def settings_toggle(x,y):
 # The whole visible 96×56 control is the target; label and thumb both signal state.
 return (f'<g id="settings-toggle-{next(group_ids)}" data-component="settings-toggle">'
  +rect(x,y,96,56,'#3b9b86',28,'#86ace7',2)
  +f'<circle cx="{x+28}" cy="{y+28}" r="21" fill="#fff"/>'
  +text(x+68,y+34,'روشن',12,'#091a18',weight=700)+'</g>')
def settings_slider(x,y):
 # Width fills the available row while retaining the kit’s 56px target height.
 return (f'<g id="settings-slider-{next(group_ids)}" data-component="settings-slider">'
  +rect(x,y,260,56,'#283c70',18,'#86ace7',2)
  +rect(x+20,y+23,220,10,'#101831',5)
  +rect(x+20,y+23,155,10,'#ffd36b',5)
  +f'<circle cx="{x+175}" cy="{y+28}" r="13" fill="#fff1bf" stroke="#91632e" stroke-width="2"/></g>')
def planet(cx,cy,r,c1,c2):return f'<g><circle cx="{cx}" cy="{cy}" r="{r+8}" fill="#70d5ff" opacity=".08"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="{c1}" stroke="{c2}" stroke-width="3"/><ellipse cx="{cx}" cy="{cy}" rx="{r*1.35}" ry="{r*.34}" fill="none" stroke="{c2}" stroke-width="6" transform="rotate(-18 {cx} {cy})"/><circle cx="{cx-r*.28}" cy="{cy-r*.28}" r="{r*.13}" fill="#ffffff" opacity=".35"/></g>'
def nav(active):
 out=rect(357,642,566,58,'#111d49',25,'#6383b6',1.5)
 for i,(label,ic) in enumerate([('خانه','home'),('نقشه','map'),('کمد','shirt'),('تنظیمات','settings')]):
  x=784-i*136
  selected=label==active
  out+=f'<g id="nav-item-{ic}" data-component="navigation-target" data-selected="{str(selected).lower()}">'
  out+=rect(x,643,120,56,'#285365' if selected else 'none',17,'#9bf4dc' if selected else 'none',1.5 if selected else 0)
  # Baselines are optically adjusted for Persian glyph ascenders/descenders.
  baseline={'home':676,'map':676,'shirt':676,'settings':674}[ic]
  out+=ico(ic,x+89,659,23,'#ffdb72' if selected else '#c6d9fa')+text(x+49,baseline,label,16,'#fff' if selected else '#d3dffa',weight=700)+'</g>'
 return f'<g id="bottom-navigation">{out}</g>'
def common(title=None,sub=None,active=None):
 s='<image href="../assets/galaxy.png" x="0" y="0" width="1280" height="720" preserveAspectRatio="xMidYMid slice"/><rect width="1280" height="720" fill="#0c1032" opacity=".59"/>'
 s+=f'<g id="header">{ico("spark",1193,27,34,"#ffdc6a")}{text(1175,54,"کهکشان ذهن من",28,"#fff1bf","Lalezar",anchor="end")}{chip(150,27,140,"۱۲ ستاره")}{iconbtn(70,20,"back")}</g>'
 if title:s+=text(1168,128,title,39,'#fff2c4','Lalezar',anchor='end')+text(1168,160,sub or '',18,'#d2def8',anchor='end')
 if active:s+=nav(active)
 return s
def card(x,y,w,h,heading,desc,art,accent):
 s=panel(x,y,w,h)+planet(x+w/2,y+100,47,accent,'#b3e8ff')+ico(art,x+w/2-15,y+85,30,'#fff')
 return s+text(x+w/2,y+191,heading,26,'#fff','Lalezar')+text(x+w/2,y+224,desc,16,'#d2dffa')+btn(x+(w-180)/2,y+h-82,180,'انتخاب','play','blue')
def make(name,body):
 defs=f'''<defs><style>{fonts}</style><linearGradient id="panel" x2=".7" y2="1"><stop stop-color="#2c477e"/><stop offset="1" stop-color="#18234d"/></linearGradient><linearGradient id="gold" x2="0" y2="1"><stop stop-color="#fff1a8"/><stop offset="1" stop-color="#ffb83f"/></linearGradient><linearGradient id="blue" x2="0" y2="1"><stop stop-color="#38baf1"/><stop offset="1" stop-color="#3553c9"/></linearGradient><linearGradient id="purple" x2="0" y2="1"><stop stop-color="#aa80ff"/><stop offset="1" stop-color="#6338ce"/></linearGradient></defs>'''
 svg=f'''<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" lang="fa"><title>{name}</title>{defs}<g id="{name}">{body}</g></svg>'''
 (root/'pages'/f'{name}.svg').write_text(svg,encoding='utf8')
# Menu
s=common(active='خانه')+f'<g id="astronaut"><image href="../assets/astronaut-cutout.png" x="115" y="128" width="306" height="480" preserveAspectRatio="xMidYMid meet"/></g>'
s+=chip(792,165,312,'یک سفر تازه در انتظار توست','spark')+text(1104,255,'کهکشان ذهن من',52,'#fff3be','Lalezar',anchor='end')+text(1104,310,'خوش اومدی!',45,'#fff3be','Lalezar',anchor='end')+text(1104,350,'با هم به سیاره‌های رنگارنگ سفر کنیم،',21,'#e4edff',anchor='end')+text(1104,382,'بازی کنیم و چیزهای تازه یاد بگیریم.',21,'#e4edff',anchor='end')+btn(866,410,240,'شروع بازی','play','gold')+btn(613,410,230,'کمد لباس','shirt','purple')+btn(866,494,240,'راهنما','help','dark')+btn(613,494,230,'سازندگان','user','dark')+text(1100,591,'یک ماجراجویی برای ذهن‌های کنجکاو',16,'#d3dffa',anchor='end')
make('01-main-menu',s)
# Map
s=common('نقشه کهکشان','یک سیاره انتخاب کن و ماجراجویی رو شروع کن.','نقشه')
for x,title,desc,color in [(155,'سیاره سایه','راز شکل‌ها','#7063c7'),(485,'سیاره رنگ','دنیای احساس‌ها','#d85caa'),(815,'سیاره نور','دقت و کشف','#379de1')]:s+=card(x,205,290,375,title,desc,'star',color)
make('02-galaxy-map',s)
# missions
s=common('سیاره نور','یک مأموریت انتخاب کن.','نقشه')
s+=card(185,200,400,375,'ستاره‌یاب','به آسمون نگاه کن و ستاره‌ها رو پیدا کن.','spark','#4e89df')+card(695,200,400,375,'رد نور','شکل‌های درخشان رو با دقت دنبال کن.','star','#ae6bca')
make('03-missions',s)
# difficulty
s=common('انتخاب مرحله','آماده‌ای؟ مرحله‌ای رو که دوست داری انتخاب کن.','نقشه')
s+=card(185,200,400,375,'آرام','برای شروع و تمرین','star','#65bcae')+card(695,200,400,375,'ماجراجو','برای یک چالش تازه','spark','#cf83be')
make('04-difficulty',s)
# task
s=common('ستاره‌یاب','به تصویر نگاه کن و جواب درست رو انتخاب کن.','نقشه')+panel(90,195,1100,400)
s+=text(640,253,'کدوم یکی شبیه ستاره است؟',30,'#fff','Lalezar')+chip(885,215,175,'مرحله ۲ از ۶','star')
for x,ic,col in [(350,'spark','#944fbb'),(575,'star','#e4a940'),(800,'help','#367fc6')]:
 s+=rect(x,305,150,145,'#101944',25,'#7596d0',2)+rect(x+8,313,134,129,'#2b4278',20,'#6589c7',1)+ico(ic,x+43,339,64,col,1.8)
s+=text(640,492,'با دقت نگاه کن؛ می‌تونی دوباره امتحان کنی.',19,'#d6e7ff')+btn(520,510,240,'راهنمایی','help','dark')+iconbtn(1090,209,'pause')
make('05-gameplay',s)
# Pause
a=s+rect(0,0,1280,720,'#070d28',0,extra='opacity=".72"')+panel(385,170,510,385)+ico('pause',608,204,64,'#ffdc73')+text(640,318,'بازی مکث شد',39,'#fff2c4','Lalezar')+text(640,354,'هر وقت آماده بودی، ادامه بده.',19,'#d5e3fa')+btn(515,385,250,'ادامه بازی','play','gold')+btn(515,465,250,'بازگشت به نقشه','map','dark')
make('06-pause',a)
# result
s=common('پایان مأموریت','تو یک ماجراجویی دیگه رو تموم کردی!','نقشه')+panel(285,186,710,410)
for x,size in [(530,55),(609,78),(705,55)]:s+=ico('star',x,220,size,'#ffda70',1.7)
s+=text(640,360,'آفرین به تلاش تو!',42,'#fff2c4','Lalezar')+text(640,401,'تو با دقت و شجاعت به سفرت ادامه دادی.',20,'#dce8ff')+btn(660,453,240,'مرحله بعد','play','gold')+btn(380,453,250,'دوباره بازی کن','refresh','dark')
make('07-reward',s)
# wardrobe
s=common('کمد فضایی','لباس دلخواهت رو برای سفر انتخاب کن.','کمد')+panel(90,190,435,410)+panel(550,190,640,410)
s+='<image href="../assets/astronaut-cutout.png" x="170" y="198" width="275" height="350" preserveAspectRatio="xMidYMid meet"/>'+chip(190,548,230,'فضانورد کوچولو','star')+text(1125,245,'وسایل من',28,'#fff2c4','Lalezar',anchor='end')
for x,y,ic,label in [(974,270,'star','تاج'),(795,270,'spark','نشان'),(616,270,'shirt','لباس'),(974,385,'user','کلاه'),(795,385,'map','کوله'),(616,385,'help','وسیله')]:
 s+=rect(x,y,145,100,'#202e64',19,'#819cda',2)+f'<image href="../assets/{ {"تاج":"crown","نشان":"star","لباس":"shirt","کلاه":"helmet","کوله":"backpack","وسیله":"star"}[label]}-child-cutout.png" x="{x+44}" y="{y+4}" width="56" height="62" preserveAspectRatio="xMidYMid meet"/>'+text(x+72,y+83,label,16,'#eaf4ff',weight=700)
s+=btn(795,520,310,'ذخیره انتخاب','check','gold');make('08-wardrobe',s)
# settings
s=common('تنظیمات','بازی رو همون‌طور که دوست داری تنظیم کن.','تنظیمات')+panel(245,190,790,405)
for y,ic,label,desc in [(222,'music','موسیقی','موسیقی پس‌زمینه'),(312,'sound','صداها','صداهای بازی'),(402,'sound','بلندی صدا','کم یا زیاد کن')]:
 s+=rect(275,y,730,72,'#223968',18,'#6b89c4',1)+ico(ic,938,y+20,30,'#a6efff')+text(917,y+31,label,20,'#fff',weight=700,anchor='end')+text(917,y+56,desc,15,'#d4e1f6',anchor='end')
 if y!=402:s+=settings_toggle(315,y+8)
 else:s+=settings_slider(315,y+8)
s+=btn(400,508,225,'بازنشانی','refresh','dark')+btn(655,508,225,'انجام شد','check','gold');make('09-settings',s)
# creators
s=common('سازندگان بازی','آدم‌هایی که با هم این سفر رو ساختند.','خانه')
for x,name in [(665,'دکتر محسن دادجو'),(245,'زهرا محمدپور')]:
 s+=panel(x,195,370,155)+text(x+185,278,name,28,'#fff2c4','Lalezar')
for i,name in enumerate(['حنانه هنربر','زهرا حسن زاده','لیلا احمدی','فایزه علیزاده','محمدیاسین عباسی','سید هادی موسوی']):
 col=i%3;row=i//3;x=810-col*280;y=390+row*77;s+=rect(x,y,250,61,'#223662',18,'#7694ce',1.5)+ico('star',x+205,y+19,24,'#ffda6e')+text(x+105,y+40,name,18,'#fff',weight=700)
make('10-creators',s)
# guide
s=common('راهنمای سفر','فقط چند قدم ساده تا شروع بازی!','خانه')+panel(210,190,860,405)
for i,(ic,txt) in enumerate([('map','از نقشه یک سیاره انتخاب کن.'),('play','مأموریت رو انتخاب کن و بازی رو شروع کن.'),('star','جواب رو انتخاب کن؛ می‌تونی دوباره امتحان کنی.'),('pause','هر وقت خواستی بازی رو مکث کن.')]):
 y=215+i*78;s+=rect(240,y,800,62,'#243a6b',18,'#7191c9',1)+ico(ic,978,y+17,28,'#ffe17b')+text(955,y+41,txt,19,'#fff',anchor='end')+text(278,y+41,str(i+1).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')),22,'#9eeeff',weight=700)
make('11-guide',s)
print('Generated 11 base SVG screens')
