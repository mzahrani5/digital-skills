import re, sys, glob
sys.path.insert(0, '/home/claude/work')
import build
from assemble import CSS, AR
from build import M, strip
from lesson_kb import SV

EXTRA = {}  # (deck, h2) -> (color, [fns]) للمفاهيم

def step_slide(goal, n, tot, text, detail, svg, teacher):
    nn = str(n).translate(AR); tt = str(tot).translate(AR)
    return (f'<section class="sl slide "><div class="kick">{goal} · الخطوة {nn} من {tt}</div><h2>{text}</h2>'
            f'<div class="stage dstep"><div class="dtx"><div class="step"><b class="n">{nn}</b><span>{text}<small class="dt">{detail}</small></span></div></div>'
            f'<div class="dfig">{svg}</div></div><div class="note">👨‍🏫 <b>للمعلم:</b> {teacher}</div></section>')

def nosvg_caption(svg):
    # احذف شريط التعليق السفلي وقص الارتفاع
    i = svg.find('<rect x="14.0" y="394.0"')
    if i > 0: svg = svg[:i] + '</svg>'
    return svg.replace('viewBox="0 0 640 460"', 'viewBox="0 0 640 392"').replace('height="456.0"', 'height="388.0"')

def convert(path):
    deck = path.split('/')[-1][:-5]
    s = open(path).read()
    secs = re.findall(r'<section class="sl[^"]*">.*?</section>', s, re.S)
    out = []; done = 0; left = []
    for sec in secs:
        h = re.search(r'<h2>(.*?)</h2>', sec)
        hh = strip(h.group(1)) if h else ''
        key = (deck, hh)
        spec = M.get(key) or EXTRA.get(key)
        if spec and ('class="fig"' in sec or 'vzp' in sec):
            color, fns = spec
            items = re.findall(r'<b class="n">.</b><span>(.*?)</span></div>', sec)
            texts = [re.sub(r'\s+', ' ', strip(re.sub(r'<small.*?</small>', '', x))).strip() for x in items]
            dets = [strip(m.group(1)) if (m := re.search(r'<small class="dt">(.*?)</small>', x)) else '' for x in items]
            assert len(texts) == len(fns), (key, len(texts), len(fns))
            goal = re.sub(r'^الخطوة [٠-٩]+: ', '', hh)
            note = re.search(r'<div class="note">.*?<b>للمعلم:</b>(.*?)</div>', sec)
            teacher = note.group(1).strip() if note else 'نفّذ الخطوة أمام الطلاب ثم اطلب منهم تكرارها.'
            for i, (t, d, fn) in enumerate(zip(texts, dets, fns)):
                svg = nosvg_caption(build.frame(color, i + 1, t, fn()))
                out.append(step_slide(goal, i + 1, len(fns), t, d, svg, teacher))
            done += 1
        else:
            if 'class="fig"' in sec or 'vzp' in sec: left.append(hh)
            out.append(sec)
    head = s[:s.index(secs[0])]
    tail = s[s.index(secs[-1]) + len(secs[-1]):]
    if 'id="dstepcss"' not in head: head = head.replace('</head>', CSS + '</head>', 1)
    open(path, 'w').write(head + ''.join(out) + tail)
    return done, left

def convert_auto(path, autofn, newctx):
    from lesson_kb import SV
    deck = path.split('/')[-1][:-5]
    s = open(path).read()
    secs = re.findall(r'<section class="sl[^"]*">.*?</section>', s, re.S)
    out = []; n = 0; ctx = newctx()
    for sec in secs:
        h = re.search(r'<h2>(.*?)</h2>', sec)
        hh = strip(h.group(1)) if h else ''
        if 'class="fig"' in sec:
            items = re.findall(r'<b class="n">.</b><span>(.*?)</span></div>', sec)
            texts = [re.sub(r'\s+', ' ', strip(re.sub(r'<small.*?</small>', '', x))).strip() for x in items]
            dets = [strip(m.group(1)) if (m := re.search(r'<small class="dt">(.*?)</small>', x)) else '' for x in items]
            if not texts: out.append(sec); continue
            if any(k in hh for k in ['ماذا', 'تدريب', 'مشروع']): ctx = newctx()
            goal = re.sub(r'^الخطوة [٠-٩]+: ', '', hh)
            note = re.search(r'<div class="note">.*?<b>للمعلم:</b>(.*?)</div>', sec)
            teacher = note.group(1).strip() if note else 'نفّذ الخطوة أمام الطلاب ثم اطلب منهم تكرارها.'
            for i, (t, d) in enumerate(zip(texts, dets)):
                out.append(step_slide(goal, i + 1, len(texts), t, d, SV(autofn(t, d, ctx)), teacher))
            n += 1
        else: out.append(sec)
    head = s[:s.index(secs[0])]; tail = s[s.index(secs[-1]) + len(secs[-1]):]
    if 'id="dstepcss"' not in head: head = head.replace('</head>', CSS + '</head>', 1)
    open(path, 'w').write(head + ''.join(out) + tail)
    return n
