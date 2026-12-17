"""Create static Rangnava SVG screens. Existing PNG exports are never touched."""
from pathlib import Path
from itertools import count
import json
import runpy

root=Path(__file__).resolve().parent
# Reuse the palette, embedded fonts and primitives used in the original screens.
lib=runpy.run_path(str(root/'generate.py'))
rect,text,ico,panel,btn,iconbtn,nav,chip,choice_card=[lib[n] for n in ('rect','text','ico','panel','btn','iconbtn','nav','chip','choice_card')]
fonts=lib['fonts']
names=count(1)

def bg(file='rangnava-dark.png',opacity=.55):
    shade = rect(0,0,1280,720,'#0b1235',0,extra=f'opacity="{opacity}"')
    return f'<g id="background"><image href="../story-assets/scenes/{file}" width="1280" height="720" preserveAspectRatio="xMidYMid slice"/>{shade}</g>' 

def sprite(href,x,y,w,h,view='400 0 600 768'):
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{view}" preserveAspectRatio="xMidYMid meet" overflow="hidden"><image href="{href}" width="1408" height="768"/></svg>'

def guide(emotion,x,y,w,h):
    return f'<image href="../story-assets/guide/normalized/{emotion}.png" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/>'

def resident(emotion,x,y,w,h,person="01"):
    return f'<image href="../story-assets/residents/normalized/{person}-{emotion}.png" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/>'

def top(title,subtitle=''):
    out=f'<g id="header">{iconbtn(60,20,"back")}{chip(145,28,160,"سیاره رنگ‌نوا","star")}{text(1040,53,"کهکشان ذهن من",26,"#fff1bf","Lalezar")}{ico("spark",1190,25,32,"#ffdc6a")}</g>'
    if title:
        out+=text(640,115,title,37,'#fff3c8','Lalezar')
        if subtitle:out+=text(640,149,subtitle,18,'#edf5ff')
    return out

def actionbar():
    return f'<g id="navigation">{nav("نقشه")}</g>'

def save(name,body):
    defs=f'''<defs><style>{fonts}</style><linearGradient id="panel" x2=".7" y2="1"><stop stop-color="#2c477e"/><stop offset="1" stop-color="#18234d"/></linearGradient><linearGradient id="gold" x2="0" y2="1"><stop stop-color="#fff1a8"/><stop offset="1" stop-color="#ffb83f"/></linearGradient><linearGradient id="blue" x2="0" y2="1"><stop stop-color="#38baf1"/><stop offset="1" stop-color="#3553c9"/></linearGradient><linearGradient id="purple" x2="0" y2="1"><stop stop-color="#aa80ff"/><stop offset="1" stop-color="#6338ce"/></linearGradient></defs>'''
    svg=f'<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" lang="fa"><title>{name}</title>{defs}<g id="{name}">{body}</g></svg>'
    (root/'pages'/f'{name}.svg').write_text(svg,encoding='utf8')

def story(text1,text2,index,person=False,speaker="راهنما"):
    s=bg(opacity=.45)+top('داستان رنگ‌نوا',f'تصویر {index} از ۳')
    s+=guide('happy',145,175,210,235)
    if person:s+=resident('sad',912,178,190,245)
    s+=panel(200,425,880,180)+chip(886,443,160,speaker,'spark')
    s+=text(640,510,text1,22,'#fff')+text(640,550,text2,22,'#fff')
    s+=btn(790,628,230,'ادامه','play','gold')+btn(260,628,230,'بازگشت','back','dark')
    return s

save('12-rangnava-intro',story('اینجا شهر رنگ‌نواست؛ خونهٔ دوستای کوچولومون.','اما چراغ‌های شهر خاموش شدن.', '۱'))
save('13-rangnava-story',story('ابرهای تیره اومدن و چراغ‌های شهر خاموش شدن.','حالا نمی‌دونیم چه احساسی داریم.', '۲',True,'دوست ما'))
save('36-rangnava-story-help',story('با چهره‌ها و داستان‌های دوستامون آشنا می‌شیم.','بیا به شش دوست کمک کنیم شهر روشن بشه!', '۳'))

# Difficulty: two equally visible, non-nested choices.
s=bg(opacity=.67)+top('انتخاب مرحله','کدوم مرحله رو دوست داری؟')+actionbar()
for x,title,desc1,desc2,em in [(210,'معمولی','به چهره نگاه کن','احساسش رو پیدا کن','happy'),(700,'دشوار','داستان رو بشنو','احساسش رو پیدا کن','surprised')]:
    s+=panel(x,190,370,400)+guide(em,x+118,220,135,145)
    s+=text(x+185,397,title,29,'#fff2c4','Lalezar')+text(x+185,433,desc1,18,'#e4efff')+text(x+185,462,desc2,18,'#e4efff')
    s+=btn(x+75,505,220,'انتخاب','play','blue')
save('14-rangnava-difficulty',s)

# Choices include both the same reference face and a short real-word label.
def emotion_options(y1=205,y2=390):
    out=''
    for x,y,em,label in [(420,y1,'happy','شادی'),(780,y1,'sad','غم'),(420,y2,'angry','عصبانیت'),(780,y2,'surprised','تعجب')]:
        content=guide(em,x+18,y+9,125,133)+text(x+218,y+88,label,23,'#fff','Vazirmatn',700)
        out+=choice_card(x,y,310,155,content,f'emotion-{em}',23)
    return out

def regular_base(person='01',emotion='happy',step='۱'):
    s=bg(opacity=.72)+top('احساس دوستمون','به چهره‌ها نگاه کن و یکی رو انتخاب کن')+actionbar()
    s+=panel(90,190,285,395)+resident(emotion,125,230,215,260,person)
    s+=chip(135,523,195,'دوست رنگ‌نوایی','star')+emotion_options()
    s+=chip(95,600,170,f'مرحله {step} از ۶','star')+iconbtn(330,20,'pause')
    return s

regular=regular_base()
save('15-rangnava-face-game',regular)
# A separate visual feedback screen, not interaction logic.
s=regular+rect(0,0,1280,720,'#080d27',0,extra='opacity=".72"')
s+=panel(360,195,560,350)+guide('happy',570,205,140,145)
s+=text(640,384,'اشکالی نداره!',34,'#fff2c4','Lalezar')+text(640,421,'دوباره امتحان کن.',20,'#e8f2ff')+btn(515,460,250,'دوباره','refresh','gold')
save('16-rangnava-retry',s)

# Hard mode: neutral resident tells a short excerpt of one GDD scenario.
s=bg(opacity=.72)+top('داستان دوستمون','به داستان گوش کن و احساسش رو پیدا کن')+actionbar()
s+=panel(90,190,285,395)+resident('neutral',125,240,215,260)+chip(132,523,200,'دوست رنگ‌نوایی','star')
s+=panel(420,182,670,112)+text(755,225,'امروز یک هدیه گرفتم؛',21,'#fff')+text(755,260,'همون تلسکوپی که دوست داشتم!',21,'#fff')
for x,y,em,label in [(420,312,'happy','شادی'),(780,312,'sad','غم'),(420,468,'angry','عصبانیت'),(780,468,'surprised','تعجب')]:
    content=guide(em,x+20,y+4,105,115)+text(x+218,y+73,label,22,'#fff','Vazirmatn',700)
    s+=choice_card(x,y,310,125,content,f'emotion-{em}',21)
s+=iconbtn(330,20,'pause')
save('17-rangnava-story-game',s)

# Six GDD hard-mode narratives: each SVG is a static review sample.
story_examples=json.loads((root/'story-assets/residents/story-examples.json').read_text(encoding='utf8'))['examples']
for index,example in enumerate(story_examples):
    s=bg(opacity=.72)+top('داستان دوستمون','به داستان نگاه کن و احساسش رو پیدا کن')+actionbar()
    s+=panel(90,190,285,395)+resident('neutral',125,240,215,260,example['resident'])+chip(132,523,200,'دوست رنگ‌نوایی','star')
    s+=panel(420,176,670,140)
    lines=example['lines']
    first_y=218 if len(lines)==3 else 207
    for j,line in enumerate(lines):
        s+=text(755,first_y+j*25,line,18,'#fff')
    for x,y,em,label in [(420,334,'happy','شادی'),(780,334,'sad','غم'),(420,482,'angry','عصبانیت'),(780,482,'surprised','تعجب')]:
        content=guide(em,x+20,y+4,105,115)+text(x+218,y+73,label,22,'#fff','Vazirmatn',700)
        s+=choice_card(x,y,310,125,content,f'emotion-{em}',21)
    s+=iconbtn(330,20,'pause')
    save(f'{37+index:02d}-rangnava-story-example-{index+1:02d}',s)

# Six normal-mode examples share the proposed emotion mapping with the stories.
# The mapping is a review aid, not a validated response key.
for index,example in enumerate(story_examples):
    step=str(index+1).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
    save(f'{43+index:02d}-rangnava-face-example-{index+1:02d}',
         regular_base(example['resident'],example['emotion'],step))

# Completion is an illustrated state, not an animated control.
s=bg('rangnava-restored-aligned.jpg',.48)+top('رنگ‌نوا روشن شد!','دوستامون با کمک تو دوباره لبخند می‌زنن')
s+=panel(325,190,630,370)+guide('happy',380,205,145,165)+resident('happy',755,205,145,165)
s+=text(640,382,'آفرین به تو!',38,'#fff2c4','Lalezar')+text(640,422,'چراغ‌های شهر دوباره روشن شدن.',20,'#fff')
s+=btn(670,475,225,'نقشه','map','gold')+btn(390,475,240,'دوباره','refresh','dark')+actionbar()
save('18-rangnava-complete',s)
print('Generated 20 Rangnava SVG screens; no PNG exports written.')
