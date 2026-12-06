import re, sys
sys.path.insert(0, '/home/claude/work')
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
CSS = ('<style id="dstepcss">.dstep{align-items:center!important;gap:24px}.dtx{flex:0 0 33%;display:flex;flex-direction:column;gap:14px}'
       '.dfig{flex:1;min-width:0;display:flex;justify-content:center}.dfig svg{width:100%;height:auto;max-height:calc(100vh - 320px);display:block;filter:drop-shadow(0 10px 22px rgba(15,60,80,.18))}'
       '.dtx .step span{font-size:clamp(20px,2.2vw,30px)!important}.tip{background:#fff8e6;border:2px solid #f5b400;border-radius:14px;padding:10px 16px;font-weight:700;color:#173440;font-size:clamp(16px,1.6vw,22px)}'
       '.gpill{display:inline-block;margin-inline-start:8px;background:#0f7fa6;color:#fff;border-radius:99px;padding:0 .7em;font-size:.85em}'
       '@media(max-width:700px){.dstep{flex-direction:column!important}.dtx{flex:0 0 auto}}</style>')

def slide(d):
    tip = f'<div class="tip">💡 {d["tip"]}</div>' if d.get('tip') else ''
    teacher = d.get('teacher') or 'نفّذ الخطوة أمام الطلاب على الجهاز، ثم اطلب منهم تكرارها.'
    n = str(d['n']).translate(AR); tot = str(d['tot']).translate(AR)
    return (f'<section class="sl slide "><div class="kick">{d["goal"]} · الخطوة {n} من {tot}</div><h2>{d["title"]}</h2>'
            f'<div class="stage dstep"><div class="dtx"><div class="step"><b class="n">{n}</b><span>{d["text"]}<small class="dt">{d["detail"]}</small></span></div>{tip}</div>'
            f'<div class="dfig">{d["svg"]}</div></div><div class="note">👨‍🏫 <b>للمعلم:</b> {teacher}</div></section>')

def build(src, dst, slides, goals, keep_head=2, replace_from=2, replace_to=8):
    s = open(src).read()
    secs = re.findall(r'<section class="sl[^"]*">.*?</section>', s, re.S)
    # خطة الدرس
    counts = {}
    for d in slides: counts[d['goal']] = d['tot']
    plan = '<section class="sl slide compact"><div class="kick">خطة تنفيذ الدرس</div><h2>أهداف <em>الدرس</em> وخطواته</h2><div class="stage"><div style="flex:1">'
    for i, (g, c) in enumerate(counts.items()):
        plan += f'<div class="step"><b class="n">{str(i+1).translate(AR)}</b><span>{g.split(": ",1)[1]}<small class="dt">{str(c).translate(AR)} خطوات بالصور</small></span></div>'
    plan += '</div></div><div class="note">👨‍🏫 <b>للمعلم:</b> كل خطوة في شريحة مستقلة بصورة من واجهة ويندوز.</div></section>'
    new = ''.join(slide(d) for d in slides)
    head = s[:s.index(secs[0])]
    tail_start = s.index(secs[-1]) + len(secs[-1])
    body = ''.join(secs[:replace_from]) + plan + new + ''.join(secs[replace_to:])
    out = head.replace('</head>', CSS + '</head>', 1) + body + s[tail_start:]
    open(dst, 'w').write(out)
    return len(re.findall(r'<section class="sl', out))
