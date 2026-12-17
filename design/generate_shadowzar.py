"""Generate static Shadowzar screens; never rewrite existing PNG exports."""
from pathlib import Path
import base64
import json
import runpy
root=Path(__file__).resolve().parent
lib=runpy.run_path(str(root/'generate.py'))
rect,text,ico,panel,btn,iconbtn,nav,chip,choice_card=[lib[n] for n in ('rect','text','ico','panel','btn','iconbtn','nav','chip','choice_card')]
font_specs=[('Lalezar','Lalezar-Regular.woff2',400),('Vazirmatn','Vazirmatn-Regular.woff2',400),('Vazirmatn','Vazirmatn-Bold.woff2',700)]
fonts=''.join(f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,{base64.b64encode((root/'fonts'/'woff2'/filename).read_bytes()).decode()}) format('woff2');font-weight:{weight}}}" for family,filename,weight in font_specs)

def bg(opacity=.58,scene='shadowzar-observatory.png'):
    shade=rect(0,0,1280,720,'#0b1235',0,extra=f'opacity="{opacity}"')
    return f'<g id="background"><image href="../story-assets/scenes/{scene}" width="1280" height="720" preserveAspectRatio="xMidYMid slice"/>{shade}</g>'

def top(title,subtitle=''):
    out=f'<g id="header">{iconbtn(60,20,"back")}{chip(145,28,160,"سیاره سایه‌زار","star")}{text(1040,53,"کهکشان ذهن من",26,"#fff1bf","Lalezar")}{ico("spark",1190,25,32,"#ffdc6a")}</g>'
    if title:out+=text(640,115,title,37,'#fff3c8','Lalezar')
    if subtitle:out+=text(640,149,subtitle,18,'#edf5ff')
    return out

def sprite(href,x,y,w,h,view='0 0 512 512'):
    sw,sh=('1408','768') if view!='0 0 512 512' else ('512','512')
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{view}" preserveAspectRatio="xMidYMid meet" overflow="hidden"><image href="{href}" width="{sw}" height="{sh}"/></svg>'

def guide(x,y,w,h):
    return f'<image href="../story-assets/guide/normalized/happy.png" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/>'

def device(name,x,y,w,h):
    return f'<image href="../story-assets/objects/normalized/{name}-machine.png" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/>'

def asset(name,x,y,w,h,view='0 0 512 512'):
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{view}" preserveAspectRatio="xMidYMid meet" overflow="hidden"><image href="../story-assets/stimuli/{name}.png" width="512" height="512"/></svg>'

def save(name,body):
    defs=f'''<defs><style>{fonts}</style><linearGradient id="panel" x2=".7" y2="1"><stop stop-color="#2c477e"/><stop offset="1" stop-color="#18234d"/></linearGradient><linearGradient id="gold" x2="0" y2="1"><stop stop-color="#fff1a8"/><stop offset="1" stop-color="#ffb83f"/></linearGradient><linearGradient id="blue" x2="0" y2="1"><stop stop-color="#38baf1"/><stop offset="1" stop-color="#3553c9"/></linearGradient><linearGradient id="purple" x2="0" y2="1"><stop stop-color="#aa80ff"/><stop offset="1" stop-color="#6338ce"/></linearGradient></defs>'''
    svg=f'<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" lang="fa"><title>{name}</title>{defs}<g id="{name}">{body}</g></svg>'
    (root/'pages'/f'{name}.svg').write_text(svg,encoding='utf8')

# Four non-interactive narrative frames following the GDD introduction.
def story_page(index,line1,line2,exterior=False,show_devices=False,final=False):
    scene='shadowzar-exterior.jpg' if exterior else 'shadowzar-observatory.png'
    s=bg(.38,scene)+top('داستان سایه‌زار',f'تصویر {index} از ۴')+guide(125,184,200,230)
    if show_devices:
        for x,name in [(535,'shadow'),(730,'shape'),(925,'rotation')]:
            s+=device(name,x,190,135,140)
    s+=panel(200,425,880,180)+chip(886,443,160,'راهنما','spark')
    s+=text(640,510,line1,22,'#fff')+text(640,550,line2,22,'#fff')
    s+=btn(790,628,230,'شروع' if final else 'ادامه','play','gold')+btn(260,628,230,'بازگشت','back','dark')
    return s

save('19-shadowzar-intro',story_page('۱','به سایه‌زار خوش اومدی!','اینجا برای شناختن دنیا باید خوب نگاه کنیم.',exterior=True))
save('28-shadowzar-story-problem',story_page('۲','گرد و غبار کیهانی وارد رصدخونه شده.','سه دستگاه مهم از کار افتادن!'))
save('29-shadowzar-story-missions',story_page('۳','باید سایه‌ها، شکل‌ها و چرخش‌ها رو بشناسیم.','با سه مأموریت، دستگاه‌ها دوباره روشن می‌شن.',show_devices=True))
save('30-shadowzar-story-start',story_page('۴','هر دستگاهی که روشن کنیم، یک قدم جلو می‌ریم.','آماده‌ای سفرمون رو شروع کنیم؟',show_devices=True,final=True))

# All three devices remain peers in a flat menu.
s=bg(.69)+top('رصدخانه سایه‌زار','یک دستگاه رو انتخاب کن')+nav('نقشه')
for x,title,desc,name in [(90,'شکارچی سایه‌ها','سایهٔ درست رو پیدا کن','shadow'),(480,'معمار شکل‌ها','شکل ناقص رو کامل کن','shape'),(870,'چرخش‌بان کیهانی','شکل چرخیده رو پیدا کن','rotation')]:
    s+=panel(x,190,320,400)+device(name,x+85,205,150,155)
    s+=text(x+160,395,title,24,'#fff2c4','Lalezar')+text(x+160,433,desc,17,'#e4efff')+btn(x+55,505,210,'انتخاب','play','blue')
save('20-shadowzar-missions',s)

# One shared choice state, shown for shadow matching.
s=bg(.7)+top('انتخاب مرحله','برای شکارچی سایه‌ها')+nav('نقشه')
for x,title,description in [(210,'آسان','شکل‌های متفاوت'),(700,'دشوار','شکل‌های شبیه')]:
    s+=panel(x,190,370,400)+device('shadow',x+110,210,150,155)
    s+=text(x+185,395,title,29,'#fff2c4','Lalezar')+text(x+185,438,description,18,'#e4efff')+btn(x+75,505,220,'انتخاب','play','blue')
save('21-shadowzar-difficulty',s)

def task(title,subtitle,target,choices,target_label='به این نگاه کن'):
    s=bg(.74)+top(title,subtitle)+nav('نقشه')+iconbtn(330,20,'pause')
    s+=panel(85,185,300,405)+text(235,228,target_label,19,'#e7f4ff',weight=700)
    s+=rect(115,251,240,250,'#abc4d8',22,'#d1e4ef',2)+asset(target,125,257,220,235)
    s+=chip(147,529,175,'بدون زمان','star')
    for i,n in enumerate(choices):
        x=420+i*245
        content=asset(n,x+9,292,197,190,'160 160 192 192' if '-piece' in n else '0 0 512 512')
        s+=choice_card(x,277,215,240,content,f'choice-{i+1}',24)
    return s

save('22-shadowzar-shadow-easy',task('شکارچی سایه‌ها','سایه به کدوم شکل می‌خوره؟','rocket-silhouette',['telescope','rocket','satellite'],'سایه رو نگاه کن'))
save('23-shadowzar-shadow-hard',task('شکارچی سایه‌ها','با دقت سایهٔ درست رو پیدا کن','rocket-silhouette',['rocket-variant-wide','rocket','rocket-variant-round'],'سایه رو نگاه کن'))
save('24-shadowzar-assembly',task('معمار شکل‌ها','کدوم قطعه جاش خالیه؟','rocket-incomplete',['telescope-piece','rocket-piece','satellite-piece'],'شکل ناقص'))
save('33-shadowzar-assembly-hard',task('معمار شکل‌ها','قطعه‌های شبیه رو با دقت بررسی کن','rocket-incomplete',['rocket-piece-rotated-90','rocket-piece','rocket-piece-rotated-180'],'شکل ناقص'))
save('25-shadowzar-rotation-easy',task('چرخش‌بان کیهانی','همین شکل رو در جهت دیگه پیدا کن','shuttle',['rocket','shuttle-rotated-90','satellite'],'شکل رو نگاه کن'))
save('26-shadowzar-rotation-hard',task('چرخش‌بان کیهانی','سایه و جهت شکل رو بررسی کن','shuttle-silhouette',['rocket-rotated-45','shuttle-rotated-90','satellite-rotated-45'],'سایه رو نگاه کن'))

# Extra easy shadow examples; the manifest keeps target, order and key together.
manifest=json.loads((root/'story-assets/stimuli/examples.json').read_text(encoding='utf8'))
for example in manifest['examples']:
    if not example.get('page'):
        continue
    target=Path(example['target']).stem
    choices=[Path(name).stem for name in example['choices']]
    save(example['page'],task('شکارچی سایه‌ها','سایه به کدوم شکل می‌خوره؟',target,choices,'سایه رو نگاه کن'))

# Difficulty examples for the two remaining devices.
for page,title,subject,device_name in [('31-shadowzar-assembly-difficulty','معمار شکل‌ها','شکل‌های متفاوت','shape'),('32-shadowzar-rotation-difficulty','چرخش‌بان کیهانی','جهت‌های متفاوت','rotation')]:
    scene=bg(.7)+top('انتخاب مرحله',f'برای {title}')+nav('نقشه')
    for x,level,description in [(210,'آسان',subject),(700,'دشوار','با دقت بیشتر')]:
        scene+=panel(x,190,370,400)+device(device_name,x+110,210,150,155)
        scene+=text(x+185,395,level,29,'#fff2c4','Lalezar')+text(x+185,438,description,18,'#e4efff')+btn(x+75,505,220,'انتخاب','play','blue')
    save(page,scene)

# Separate static feedback states; no real interaction is implemented.
base=task('شکارچی سایه‌ها','سایه به کدوم شکل می‌خوره؟','rocket-silhouette',['telescope','rocket','satellite'],'سایه رو نگاه کن')
for page,title,message,label,ic in [('34-shadowzar-retry','اشکالی نداره!','یه بار دیگه امتحان کن.','دوباره','refresh'),('35-shadowzar-success','آفرین به تو!','دستگاه یک قدم روشن‌تر شد.','ادامه','play')]:
    state=base+rect(0,0,1280,720,'#080d27',0,extra='opacity=".72"')
    state+=panel(360,195,560,350)+guide(570,205,140,145)
    state+=text(640,384,title,34,'#fff2c4','Lalezar')+text(640,421,message,20,'#e8f2ff')+btn(515,460,250,label,ic,'gold')
    save(page,state)

# Optional ending: device checkmarks indicate restored progress, not new art.
s=bg(.55)+top('رصدخونه روشن شد!','هر سه دستگاه دوباره آماده‌اند')+nav('نقشه')+panel(270,185,740,405)
for i,(name,label) in enumerate([('shadow','سایه‌نما'),('shape','شکل‌ساز'),('rotation','چرخش‌نما')]):
    x=335+i*205
    s+=device(name,x,205,125,120)+ico('check',x+92,217,25,'#a6f4c7')+text(x+62,360,label,17,'#fff',weight=700)
s+=text(640,412,'آفرین کاوشگر دقیق!',32,'#fff2c4','Lalezar')+btn(670,472,235,'نقشه','map','gold')+btn(385,472,235,'دوباره','refresh','dark')
save('27-shadowzar-complete',s)
print('Generated 19 Shadowzar SVG screens; no PNG exports written.')
