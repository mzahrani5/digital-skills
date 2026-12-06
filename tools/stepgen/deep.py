import re, sys
sys.path.insert(0, '/home/claude/work')
from assemble import CSS, AR, slide
from w11 import *
from scenes import *
from lesson_kb import SV

def S(body): return SV(body)

def build(deck, goals, teacher='نفّذ الخطوة أمام الطلاب على الجهاز، ثم اطلب منهم تكرارها.', src=''):
    path = f'/home/claude/digital-skills/decks/{deck}.html'
    s = open(path).read()
    secs = re.findall(r'<section class="sl[^"]*">.*?</section>', s, re.S)
    keep_head = secs[:2]
    tail = [x for x in secs[2:] if not any(k in x for k in ['dstep', 'class="fig"', 'vzp', 'خطة تنفيذ الدرس'])]
    slides = []
    plan = '<section class="sl slide compact"><div class="kick">خطة تنفيذ الدرس</div><h2>أهداف <em>الدرس</em> وخطواته</h2><div class="stage"><div style="flex:1">'
    for gi, (g, steps) in enumerate(goals):
        plan += f'<div class="step"><b class="n">{str(gi+1).translate(AR)}</b><span>{g}<small class="dt">{str(len(steps)).translate(AR)} خطوات بالصور</small></span></div>'
        for i, st in enumerate(steps):
            title, text, detail, svg = st[:4]; tip = st[4] if len(st) > 4 else None
            slides.append(slide(dict(goal=f'الهدف {str(gi+1).translate(AR)}: {g}', n=i + 1, tot=len(steps), title=title, text=text, detail=detail, svg=S(svg), tip=tip, teacher=teacher + (f' المصدر: كتاب الطالب {src}.' if src else ''))))
    plan += '</div></div><div class="note">👨‍🏫 <b>للمعلم:</b> كل نقرة في شريحة مستقلة بصورة من واجهة البرنامج.</div></section>'
    head = s[:s.index(secs[0])]; end = s[s.index(secs[-1]) + len(secs[-1]):]
    if 'id="dstepcss"' not in head: head = head.replace('</head>', CSS + '</head>', 1)
    out = head + ''.join(keep_head) + plan + ''.join(slides) + ''.join(tail) + end
    open(path, 'w').write(out)
    return len(slides)

def applist(items, hl_i=None, title='كل التطبيقات', scroll=True):
    d, p = desktop()
    s = R(150, 60, 340, 280, '#f9f9fb', '#d9dde3', 1.5, 12) + T(470, 92, title, 15, 'start', w=800)
    for i, n in enumerate(items):
        y = 124 + i * 40
        s += R(432, y - 15, 24, 24, '#c9d6e3', rx=5) + T(420, y + 3, n, 14, 'start', w=700 if i == hl_i else 500)
    if scroll: s += R(478, 104, 7, 226, '#e3e3e3', rx=3) + R(478, 200, 7, 80, '#8a8a8a', rx=3)
    if hl_i is not None: s += hl(160, 124 + hl_i * 40 - 22, 330, 36) + click(400, 124 + hl_i * 40 - 4)
    return d + s

def appwin(title, body, color=None):
    return window(title, color) + R(11, 31, 618, 352, '#fff', rx=0) + body
