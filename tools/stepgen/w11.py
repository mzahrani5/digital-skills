import re
# مكتبة رسوم ويندوز 11 العربية للخطوات
from xml.sax.saxutils import escape as _e
W, H = 640, 460
INK = '#1b1b1b'; MUTE = '#5f6b73'; LINE = '#d6dde2'; HL = '#e2574c'; SUN = '#f5b400'
APP = {'word': '#185abd', 'ppt': '#c43e1c', 'excel': '#107c41', 'edge': '#0f6cbd', 'sys': '#0f6cbd', 'photos': '#0f6cbd', 'rec': '#c42b1c'}

def esc(s): return _e(str(s))

def T(x, y, s, size=14, anchor='start', rtl=True, w=500, fill=INK, extra='', raw=False):
    """anchor: start=right edge (rtl) | middle | end"""
    d = 'rtl' if rtl else 'ltr'
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" direction="{d}" style="direction:{d};unicode-bidi:embed" {extra}>{(chr(0x2066) if not rtl else chr(0x2067)) + (s if raw else esc(s)) + chr(0x2069)}</text>'

def R(x, y, w, h, fill='#fff', stroke='none', sw=1, rx=6, extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'

def hl(x, y, w, h, rx=8):
    return (f'<rect x="{x-3:.1f}" y="{y-3:.1f}" width="{w+6:.1f}" height="{h+6:.1f}" rx="{rx}" fill="{SUN}" fill-opacity=".18" stroke="{HL}" stroke-width="3.5">'
            '<animate attributeName="stroke-opacity" values="1;.25;1" dur="1.3s" repeatCount="indefinite"/></rect>')

def ptr(x, y):
    "مؤشر الفأرة رأسه عند x,y"
    return (f'<g transform="translate({x:.1f},{y:.1f})"><path d="M0 0 L0 22 L6 17 L10 26 L14 24 L10 15 L18 15 Z" fill="#fff" stroke="#111" stroke-width="1.6" stroke-linejoin="round"/></g>')

def click(x, y):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="none" stroke="{HL}" stroke-width="2.5"><animate attributeName="r" values="4;16;4" dur="1.3s" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="1;0;1" dur="1.3s" repeatCount="indefinite"/></circle>' + ptr(x, y))

def key(x, y, label, w=None, on=True):
    w = w or max(44, 14 + 10 * len(label))
    f = '#fff1c2' if on else '#fff'; st = HL if on else '#8a8a8a'
    return (R(x, y, w, 36, f, st, 2.2, 7) + R(x + 3, y + 26, w - 6, 7, '#00000010', rx=3) +
            T(x + w / 2, y + 23, label, 15, 'middle', rtl=False, w=700)), w

def keys(x, y, labels, sep=None):
    "مجموعة مفاتيح بينها +، تبدأ من x يسارًا"
    out = []; cx = x
    if sep is None: sep = not all(l in '←→↑↓' for l in labels)
    for i, l in enumerate(labels):
        if i and sep: out.append(T(cx + 9, y + 24, '+', 18, 'middle', rtl=False, w=700, fill=MUTE)); cx += 18
        elif i: cx += 6
        s, w = key(cx, y, l); out.append(s); cx += w
    return ''.join(out)

def caption(n, text, color):
    d = '١٢٣٤٥٦'[n - 1]
    return (R(14, 394, 612, 56, '#fff8e6', '#f5b400', 2, 12) + f'<circle cx="598" cy="422" r="18" fill="{color}"/>' +
            T(598, 429, d, 20, 'middle', w=700, fill='#fff') + T(570, 429, text, 18, 'start', w=700))

def svg(body):
    return (f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI,Tajawal,sans-serif">'
            + R(2, 2, 636, 456, '#ffffff', '#d0d0d0', 2, 14) + body + '</svg>')

# ---------- نافذة ----------
def window(title, color=None, x=10, y=10, w=620, h=374, light=False):
    c = color or '#f3f3f3'
    tc = INK if (light or color is None) else '#fff'
    s = R(x, y, w, h, '#fff', '#c9c9c9', 1.5, 10)
    s += f'<path d="M{x} {y+10} a10 10 0 0 1 10 -10 h{w-20} a10 10 0 0 1 10 10 v20 h-{w}z" fill="{c}"/>'
    if color: s += T(x + w / 2, y + 20, title, 13, 'middle', w=600, fill=tc) + T(x + w - 20, y + 20, '💾', 11, 'middle', rtl=False) + T(x + w - 42, y + 20, '↶', 13, 'middle', rtl=False, fill=tc, w=700)
    else: s += T(x + w - 14, y + 20, title, 13, 'start', w=600, fill=tc)
    g = f'stroke="{tc}" stroke-width="1.5" fill="none"'
    s += f'<g {g}><path d="M{x+14} {y+15} h11"/><rect x="{x+40}" y="{y+10}" width="10" height="10" rx="1.5"/><path d="M{x+66} {y+10} l10 10 m0 -10 l-10 10"/></g>'
    return s

CLOSE = (26, 20, 20, 20)  # موضع زر الإغلاق داخل نافذة x=10,y=10

# ---------- الشريط (Ribbon) ----------
TABS = {'word': ['ملف', 'الشريط الرئيسي', 'إدراج', 'تصميم', 'تخطيط', 'مراجعة', 'عرض'],
        'ppt': ['ملف', 'الشريط الرئيسي', 'إدراج', 'تصميم', 'انتقالات', 'حركات', 'عرض الشرائح', 'عرض'],
        'excel': ['ملف', 'الشريط الرئيسي', 'إدراج', 'تخطيط الصفحة', 'صيغ', 'بيانات', 'عرض']}

def tabs(app, active, y=40, marks=None, reserve=0, ctx=None):
    "يعيد (svg, مواضع التبويبات)"
    out = [R(10, y, 620, 30, '#f3f3f3', rx=0)]
    pos = {}; x = 616
    raw = [16 + 8.6 * len(t) for t in TABS[app]]
    avail = 600 - reserve - 4 * len(raw)
    k = min(1, avail / sum(raw))
    for t, rw in zip(TABS[app], raw):
        w = rw * k
        pos[t] = (x - w, y + 3, w, 24)
        on = t == active
        out.append(T(x - w / 2, y + 20, t, 13, 'middle', w=700 if on else 500, fill=APP[app] if on else '#444'))
        if on: out.append(R(x - w + 8, y + 26, w - 16, 3, APP[app], rx=1.5))
        x -= w + 4
    if ctx:
        cw = 16 + 8 * len(ctx); pos[ctx] = (x - cw, y + 3, cw, 24)
        out.append(T(x - cw / 2, y + 20, ctx, 13, 'middle', w=700, fill=APP[app]) + R(x - cw + 8, y + 26, cw - 16, 3, APP[app], rx=1.5))
    return ''.join(out), pos

def btnrow(items, y=74, h=52):
    """items: قائمة (اسم, عرض, رسم) من اليمين. الرسم: نص أو دالة(x,y,w,h)->svg.
    يعيد (svg, مواضع)"""
    out = [R(14, y, 612, h + 18, '#fff', '#e3e3e3', 1, 8)]
    pos = {}; x = 618
    for it in items:
        if it == '|':
            out.append(f'<line x1="{x-3}" y1="{y+6}" x2="{x-3}" y2="{y+h+12}" stroke="#e0e0e0"/>'); x -= 8; continue
        name, w, draw = it
        bx = x - w
        pos[name] = (bx, y + 6, w, h)
        if callable(draw): out.append(draw(bx, y + 6, w, h))
        else:
            out.append(R(bx + 2, y + 8, w - 4, h - 4, '#f7f7f7', '#e6e6e6', 1, 6))
            out.append(T(bx + w / 2, y + 6 + h / 2 + 5, draw, 12, 'middle', w=600, fill='#333'))
        x -= w + 4
    return ''.join(out), pos

def ico(label, size=18, w=800, rtl=False, color='#333', extra='', sub=None):
    def d(x, y, wd, h):
        s = R(x + 2, y + 2, wd - 4, h - 4, '#f7f7f7', '#e6e6e6', 1, 6)
        s += T(x + wd / 2, y + h / 2 + (2 if sub else 7), label, size, 'middle', rtl=rtl, w=w, fill=color, extra=extra)
        if sub: s += T(x + wd / 2, y + h - 6, sub, 10, 'middle', w=600, fill=MUTE)
        return s
    return d

def align_icon(kind):
    def d(x, y, w, h):
        s = R(x + 2, y + 2, w - 4, h - 4, '#f7f7f7', '#e6e6e6', 1, 6)
        cx = x + w / 2; ls = [18, 12, 18, 10]
        for i, L in enumerate(ls):
            yy = y + 14 + i * 7
            if kind == 'R': x1 = cx + 9 - L
            elif kind == 'L': x1 = cx - 9
            elif kind == 'C': x1 = cx - L / 2
            else: x1 = cx - 9; L = 18
            s += f'<line x1="{x1:.1f}" y1="{yy}" x2="{x1+L:.1f}" y2="{yy}" stroke="#333" stroke-width="2"/>'
        return s
    return d

def bullets_icon(num=False):
    def d(x, y, w, h):
        s = R(x + 2, y + 2, w - 4, h - 4, '#f7f7f7', '#e6e6e6', 1, 6)
        for i in range(3):
            yy = y + 16 + i * 9
            s += f'<line x1="{x+5}" y1="{yy}" x2="{x+w-15}" y2="{yy}" stroke="#333" stroke-width="2"/>'
            if num: s += T(x + w - 9, yy + 4, str(i + 1), 9, 'middle', rtl=False, w=700)
            else: s += f'<circle cx="{x+w-9}" cy="{yy}" r="2.4" fill="#333"/>'
        return s
    return d

def dropdown(text, rtl=False):
    def d(x, y, w, h):
        s = R(x + 2, y + 10, w - 4, 26, '#fff', '#bbb', 1, 4)
        if rtl: s += T(x + w - 10, y + 28, text, 12, 'start', w=500) + f'<path d="M{x+10} {y+20} l4 5 l4 -5" fill="none" stroke="#555" stroke-width="1.5"/>'
        else: s += T(x + 10, y + 28, text, 12, 'start', rtl=False, w=500) + f'<path d="M{x+w-18} {y+20} l4 5 l4 -5" fill="none" stroke="#555" stroke-width="1.5"/>'
        return s
    return d

def color_A(c='#e2574c'):
    def d(x, y, w, h):
        return (R(x + 2, y + 2, w - 4, h - 4, '#f7f7f7', '#e6e6e6', 1, 6) + T(x + w / 2, y + h / 2 + 3, 'A', 19, 'middle', rtl=False, w=800) +
                R(x + 9, y + h - 15, w - 18, 6, c, rx=2))
    return d

def hilite_icon():
    def d(x, y, w, h):
        return (R(x + 2, y + 2, w - 4, h - 4, '#f7f7f7', '#e6e6e6', 1, 6) + T(x + w / 2, y + h / 2 + 3, 'ab', 15, 'middle', rtl=False, w=700) +
                R(x + 9, y + h - 15, w - 18, 6, '#ffe600', rx=2))
    return d

# Word: مجموعات الشريط الرئيسي
def word_home():
    return [('خط', 78, dropdown('Arial')), ('حجم', 40, dropdown('16')),
            ('B', 29, ico('B', 17)), ('I', 29, ico('I', 17, extra='font-style="italic" font-family="Georgia,serif"')),
            ('U', 29, ico('U', 17, extra='text-decoration="underline"')), ('تظليل', 31, hilite_icon()), ('لون', 31, color_A()), '|',
            ('تعداد', 31, bullets_icon()), ('ترقيم', 31, bullets_icon(True)),
            ('يمين', 27, align_icon('R')), ('وسط', 27, align_icon('C')), ('يسار', 27, align_icon('L')), ('ضبط', 27, align_icon('J')),
            ('حدود', 30, ico('⊞', 18, w=400)), ('تظليل الفقرة', 30, ico('◧', 18, w=400))]

def word_insert():
    return [('صفحة غلاف', 58, 'صفحة غلاف'), ('جدول', 50, ico('▦', 20, w=400, sub='جدول')), ('صور', 50, ico('🖼', 18, sub='صور')),
            ('أشكال', 52, ico('△', 20, w=400, sub='أشكال')), '|', ('رأس', 62, 'رأس وتذييل'), ('مربع نص', 58, 'مربع نص'), '|',
            ('معادلة', 54, ico('π', 20, w=400, sub='معادلة')), ('رمز', 54, ico('Ω', 20, w=500, sub='رمز'))]

def doc_page(lines, x=150, y=150, w=340, h=228, sel=None, caret=None, extra=''):
    """lines: قائمة نصوص (أو dict: t,b,i,u,c,size,align,bg,bullet). sel=(i, part) فهرس السطر لتحديده كاملًا."""
    s = R(x, y, w, h, '#fff', '#c6d0d6', 1.5, 4)
    yy = y + 32
    out = []
    for i, L in enumerate(lines):
        if isinstance(L, str): L = {'t': L}
        size = L.get('size', 15); al = L.get('align', 'R')
        if L.get('bg'): out.append(R(x + 16, yy - size - 2, w - 32, size + 12, L['bg'], L.get('border', 'none'), 1.5, 2))
        elif L.get('border'): out.append(R(x + 16, yy - size - 2, w - 32, size + 12, 'none', L['border'], 1.5, 2))
        if L.get('sel'):
            sw_ = min(w - 40, len(re.sub('<[^>]+>', '', L.get('t', ''))) * size * .5 + 10)
            sx_ = {'R': x + w - 20 - sw_, 'C': x + w / 2 - sw_ / 2, 'L': x + 20}[al]
            out.append(R(sx_, yy - size, sw_, size + 8, '#b4d5fe', rx=1))
        ax = {'R': x + w - 24, 'C': x + w / 2, 'L': x + 24}[al]
        anchor = {'R': 'start', 'C': 'middle', 'L': 'end'}[al]
        if L.get('bullet'):
            out.append(f'<circle cx="{x+w-26}" cy="{yy-5}" r="3" fill="{INK}"/>'); ax -= 14
        ex = ''
        if L.get('i'): ex += ' font-style="italic"'
        if L.get('u'): ex += ' text-decoration="underline"'
        if L.get('font'): ex += f' font-family="{L["font"]}"'
        out.append(T(ax, yy, L.get('t', ''), size, anchor, rtl=L.get('rtl', True), w=800 if L.get('b') else 500, fill=L.get('c', INK), extra=ex, raw=L.get('raw', False)))
        yy += size + 16
    s += ''.join(out)
    if caret:
        cx, cy = caret
        s += f'<line x1="{cx}" y1="{cy-16}" x2="{cx}" y2="{cy+3}" stroke="{INK}" stroke-width="2"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></line>'
    return s + extra

def word(active='الشريط الرئيسي', ribbon=None, body=''):
    s = window('Word · مستند ١', APP['word'])
    t, tp = tabs('word', active)
    items = ribbon if ribbon is not None else (word_home() if active == 'الشريط الرئيسي' else word_insert() if active == 'إدراج' else [])
    b, bp = btnrow(items)
    s += t + b + R(10, 146, 620, 238, '#eef1f4', rx=0)
    tp.update(bp)
    return s, tp

# ---------- سطح المكتب ----------
def desktop(icons=True, start_open=False, taskbar_hl=None):
    s = '<defs><linearGradient id="wp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#cfe6ff"/><stop offset=".55" stop-color="#7fb2ee"/><stop offset="1" stop-color="#2f6fd0"/></linearGradient></defs>'
    s += R(4, 4, 632, 382, 'url(#wp)', rx=12)
    s += '<path d="M320 120 C380 160 420 260 330 340 C270 260 250 180 320 120Z" fill="#ffffff" opacity=".25"/>'
    pos = {}
    if icons:
        for i, (g, n) in enumerate([('💻', 'هذا الحاسب'), ('🗑️', 'سلة المحذوفات'), ('📁', 'المستندات')]):
            y = 22 + i * 74
            s += T(596, y + 34, g, 30, 'middle', rtl=False) + T(596, y + 58, n, 11, 'middle', w=600, fill='#fff', extra='paint-order="stroke" stroke="#00000055" stroke-width="2"')
            pos[n] = (566, y, 60, 66)
    # شريط المهام
    s += R(4, 346, 632, 40, '#f3f6fb', rx=0) + f'<line x1="4" y1="346" x2="636" y2="346" stroke="#d5dbe3"/>'
    apps = [('بدء', 'start'), ('بحث', 'search'), ('المستكشف', '📁'), ('المتصفح', 'edge'), ('Word', 'W'), ('الإعدادات', '⚙️')]
    x0 = 376
    for i, (n, g) in enumerate(apps):
        x = x0 - i * 40
        pos[n] = (x - 16, 350, 32, 32)
        if g == 'start':
            s += ''.join(R(x - 9 + dx, 357 + dy, 8.5, 8.5, '#1a73e8', rx=1.2) for dx in (0, 9.5) for dy in (0, 9.5))
        elif g == 'search': s += f'<circle cx="{x+1}" cy="{364}" r="6" fill="none" stroke="#333" stroke-width="2"/><line x1="{x-3}" y1="368" x2="{x-8}" y2="373" stroke="#333" stroke-width="2.2"/>'
        elif g == 'edge': s += edge_logo(x, 366, 10)
        elif g == 'W': s += app_tile(x - 11, 355, 22, 'word')
        else: s += T(x, 373, g, 18, 'middle', rtl=False)
    s += T(40, 362, '٢:٠٤ م', 11, 'middle', w=600) + T(40, 377, '١٤٤٨/٦/٢٦', 10, 'middle', w=500, fill=MUTE)
    pos['الوقت'] = (12, 350, 58, 32)
    s += T(100, 371, 'ع', 13, 'middle', w=700) ; pos['اللغة'] = (88, 352, 24, 28)
    return s, pos

def edge_logo(cx, cy, r):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0f6cbd"/><path d="M{cx-r*.7} {cy+r*.2} a{r*.75} {r*.6} 0 1 1 {r*1.4} 0 q-{r*.6} {r*.2} -{r*1.4} 0z" fill="#3ccf6b"/>')

def app_tile(x, y, s, app):
    letter = {'word': 'W', 'excel': 'X', 'ppt': 'P'}[app]
    return R(x, y, s, s, APP[app], rx=4) + T(x + s / 2, y + s * .72, letter, s * .62, 'middle', rtl=False, w=800, fill='#fff')

def start_menu(hl_item=None, search=None):
    s = R(150, 70, 340, 270, '#f9f9fb', '#d9dde3', 1.5, 12)
    s += R(170, 84, 300, 30, '#fff', '#c9ced6', 1, 15) + T(452, 104, search or 'ابحث عن التطبيقات والإعدادات', 12, 'start', w=500, fill=INK if search else MUTE)
    if search: s += f'<line x1="{452-8*len(search)-6}" y1="92" x2="{452-8*len(search)-6}" y2="108" stroke="{INK}" stroke-width="1.6"/>'
    s += T(470, 136, 'مثبّتة', 13, 'start', w=700)
    apps = [('Word', 'word'), ('Excel', 'excel'), ('PowerPoint', 'ppt'), ('المتصفح', 'edge'), ('الإعدادات', '⚙️'), ('الصور', '🖼️'),
            ('مسجل الصوت', '🎙️'), ('المستكشف', '📁'), ('التقويم', '📅'), ('المساعدة', '❔')]
    pos = {}
    for i, (n, g) in enumerate(apps):
        c = i % 5; r = i // 5
        cx = 440 - c * 60; cy = 170 + r * 70
        if g in APP and g != 'edge': s += app_tile(cx - 15, cy - 15, 30, g)
        elif g == 'edge': s += edge_logo(cx, cy, 15)
        else: s += T(cx, cy + 10, g, 26, 'middle', rtl=False)
        s += T(cx, cy + 32, n, 10.5, 'middle', w=600)
        pos[n] = (cx - 28, cy - 22, 56, 62)
    s += f'<line x1="150" y1="310" x2="490" y2="310" stroke="#e1e4e8"/>' + T(456, 330, '👤 الطالب', 12, 'start', w=600)
    if hl_item: s += hl(*pos[hl_item])
    return s, pos

def menu(x, y, items, w=150, hl_item=None, sub=None):
    "قائمة منبثقة؛ يعيد (svg, مواضع)"
    h = 30 * len(items) + 8
    s = R(x + 3, y + 3, w, h, '#00000018', rx=8) + R(x, y, w, h, '#fbfbfb', '#d5d9de', 1.2, 8)
    pos = {}
    for i, it in enumerate(items):
        yy = y + 4 + i * 30
        if it == '-': s += f'<line x1="{x+8}" y1="{yy+15}" x2="{x+w-8}" y2="{yy+15}" stroke="#e1e4e8"/>'; continue
        pos[it] = (x + 4, yy, w - 8, 28)
        s += T(x + w - 14, yy + 19, it, 13, 'start', w=500)
        if it.endswith('›') or it in (sub or []): pass
    if hl_item: s += hl(*pos[hl_item])
    return s, pos

def explorer(title='المستندات', items=None, x=40, y=30, w=520, h=300, sel=None, rename=None):
    s = window(title, None, x, y, w, h, light=True)
    s += R(x + 1, y + 30, w - 2, 34, '#f7f7f7', rx=0)
    s += T(x + w - 16, y + 52, '‹  ›   ' + 'هذا الحاسب › ' + title, 12, 'start', w=500, fill='#333')
    side = ['🏠 الرئيسية', '🖥️ سطح المكتب', '📄 المستندات', '🖼️ الصور', '💻 هذا الحاسب']
    s += R(x + w - 130, y + 64, 129, h - 65, '#f3f3f3', rx=0)
    for i, n in enumerate(side): s += T(x + w - 14, y + 88 + i * 28, n, 12, 'start', w=600 if title in n else 500)
    pos = {}
    items = items if items is not None else [('📁', 'العلوم'), ('📁', 'الرياضيات'), ('📄', 'واجبي'), ('🖼️', 'رحلة')]
    for i, (g, n) in enumerate(items):
        c = i % 4; r = i // 4
        cx = x + w - 175 - c * 90; cy = y + 105 + r * 92
        if sel == n: s += R(cx - 38, cy - 30, 76, 82, '#cce4ff', '#99c8ff', 1, 6)
        s += T(cx, cy + 10, g, 34, 'middle', rtl=False)
        if rename == n: s += R(cx - 38, cy + 22, 76, 22, '#fff', '#0f6cbd', 1.5, 2) + T(cx, cy + 38, n, 11, 'middle', w=600) + f'<line x1="{cx-22}" y1="{cy+26}" x2="{cx-22}" y2="{cy+41}" stroke="{INK}" stroke-width="1.5"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></line>'
        else: s += T(cx, cy + 38, n, 11, 'middle', w=600, rtl='.' not in n)
        pos[n] = (cx - 38, cy - 30, 76, 82)
    return s, pos

def settings(page='الرئيسية', content=''):
    s = window('الإعدادات', None, light=True)
    s += R(11, 31, 618, 352, '#f3f3f3', rx=0)
    s += T(612, 62, '👤 الطالب', 13, 'start', w=700)
    items = ['🏠 الرئيسية', '🖥️ النظام', '🎨 التخصيص', '📱 التطبيقات', '👤 الحسابات', '🕒 الوقت واللغة', '♿ إمكانية الوصول']
    pos = {}
    for i, n in enumerate(items):
        y = 84 + i * 36
        name = n.split(' ', 1)[1]
        if name == page: s += R(474, y - 18, 146, 30, '#e6e9ee', rx=6) + R(616, y - 10, 3, 14, '#0f6cbd', rx=1.5)
        s += T(608, y + 2, n, 13, 'start', w=700 if name == page else 500)
        pos[name] = (474, y - 18, 146, 30)
    s += content
    return s, pos

def settings_row(y, title, value='', icon='', x=24, w=440, sub=None):
    s = R(x, y, w, 46, '#fff', '#e5e5e5', 1, 6) + T(x + w - 14, y + (20 if sub else 28), (icon + ' ' if icon else '') + title, 13, 'start', w=600)
    if sub: s += T(x + w - 14, y + 37, sub, 10.5, 'start', fill=MUTE)
    if value: s += R(x + 12, y + 10, 140, 26, '#fbfbfb', '#c9c9c9', 1, 5) + (T(x + 140, y + 28, value, 12, 'end', rtl=False, w=500) if not any('\u0600' <= c <= '\u06ff' for c in value) else T(x + 140, y + 28, value, 12, 'start', w=500)) + f'<path d="M{x+22} {y+20} l4 5 l4 -5" fill="none" stroke="#555" stroke-width="1.5"/>'
    else: s += T(x + 20, y + 29, '›', 18, 'middle', rtl=False, fill=MUTE)
    return s, (x, y, w, 46)

# ---------- PowerPoint ----------
def ppt_home():
    return [('لصق', 46, ico('📋', 18, sub='لصق')), '|', ('شريحة جديدة', 66, ico('▭⁺', 16, w=700, sub='شريحة جديدة')), ('تخطيط', 56, ico('▤', 18, w=400, sub='تخطيط')), '|',
            ('خط', 80, dropdown('Arial')), ('حجم', 42, dropdown('32')), ('B', 30, ico('B', 16)), ('I', 30, ico('I', 16, extra='font-style="italic"')), ('لون', 32, color_A()), '|',
            ('تعداد', 34, bullets_icon()), ('يمين', 28, align_icon('R')), ('وسط', 28, align_icon('C')), ('يسار', 28, align_icon('L'))]

def ppt_insert():
    return [('شريحة جديدة', 62, ico('▭⁺', 16, w=700, sub='شريحة جديدة')), '|', ('صور', 54, ico('🖼', 18, sub='صور')), ('أشكال', 52, ico('△', 18, w=400, sub='أشكال')),
            '|', ('مربع نص', 58, ico('A▭', 15, w=700, sub='مربع نص')), ('WordArt', 60, ico('A', 22, w=900, color='#c43e1c', sub='WordArt')), '|',
            ('فيديو', 54, ico('🎬', 18, sub='فيديو')), ('صوت', 50, ico('🔊', 18, sub='صوت'))]

def ppt_design():
    th = []
    for i, (a, b) in enumerate([('#ffffff', '#c43e1c'), ('#1f3b57', '#f5b400'), ('#e8f4ea', '#2e9c5f'), ('#fde8e4', '#7a5bd1')]):
        def d(x, y, w, h, a=a, b=b):
            return R(x + 3, y + 6, w - 6, h - 10, a, '#bbb', 1, 3) + R(x + 8, y + 14, w - 16, 5, b, rx=2) + R(x + 8, y + 24, w - 30, 3, '#999', rx=1)
        th.append((f'سمة{i+1}', 64, d))
    return th + ['|', ('المتغيرات', 70, ico('🎨', 16, sub='المتغيرات')), '|', ('حجم الشريحة', 64, 'حجم الشريحة'), ('أنماط الخلفية', 72, 'أنماط الخلفية')]

def ppt_trans():
    out = [('معاينة', 52, ico('▶', 16, sub='معاينة')), '|']
    for n, g in [('بلا', '▭'), ('تلاشي', '◐'), ('دفع', '⇦'), ('مسح', '▤'), ('انقسام', '◫')]:
        out.append((n, 50, ico(g, 17, w=400, sub=n)))
    out += ['|', ('المدة', 84, dropdown('01.00')), ('تطبيق على الكل', 70, 'تطبيق على الكل')]
    return out

def ppt_anim():
    out = [('معاينة', 52, ico('▶', 16, sub='معاينة')), '|']
    for n, g, c in [('ظهور', '★', '#2e9c5f'), ('تلاشي', '★', '#2e9c5f'), ('طيران', '★', '#2e9c5f'), ('تكبير', '★', '#e8a400'), ('خروج', '★', '#e2574c')]:
        out.append((n, 50, ico(g, 17, w=400, color=c, sub=n)))
    out += ['|', ('جزء الحركات', 66, 'جزء الحركات'), ('البدء', 84, dropdown('عند النقر', rtl=True))]
    return out

def ppt_picfmt():
    out = []
    for i in range(5):
        def d(x, y, w, h, i=i):
            s = R(x + 2, y + 2, w - 4, h - 4, '#f7f7f7', '#e6e6e6', 1, 6)
            fr = [('#fff', '#888', 0), ('#fff', '#333', 4), ('#fff', '#999', 14), ('#fff', '#c43e1c', 0), ('#fff', '#555', 26)][i]
            s += R(x + 9, y + 9, w - 18, h - 18, '#8fc3ea', fr[1], 2 + (i == 1) * 2, fr[2])
            return s
        out.append((f'نمط{i+1}', 46, d))
    return [('تدوير', 50, ico('⟳', 18, w=400, sub='تدوير')), ('قص', 46, ico('⌗', 18, w=400, sub='قص')), '|'] + out + ['|', ('حد الصورة', 58, 'حد الصورة')]

def ppt_view():
    return [('عادي', 50, ico('▭', 18, w=400, sub='عادي')), ('فارز الشرائح', 64, ico('▦', 18, w=400, sub='فارز الشرائح')), ('صفحة الملاحظات', 70, 'صفحة الملاحظات'), '|', ('مسطرة', 56, '☐ مسطرة')]

def ppt_slideshow():
    return [('من البداية', 64, ico('▶', 18, sub='من البداية')), ('من الشريحة الحالية', 80, ico('▷', 18, sub='من الحالية')), '|', ('تمرين', 52, 'تمرين')]

def ppt(active='الشريط الرئيسي', ribbon=None, nslides=3, cur=0, slide=None, thumbs=None, notes=None, ctx=None):
    s = window('PowerPoint · عرض ١', APP['ppt'])
    t, tp = tabs('ppt', active, reserve=110 if ctx else 0, ctx=ctx)
    items = ribbon if ribbon is not None else {'الشريط الرئيسي': ppt_home, 'إدراج': ppt_insert, 'تصميم': ppt_design, 'انتقالات': ppt_trans,
                                              'حركات': ppt_anim, 'عرض': ppt_view, 'عرض الشرائح': ppt_slideshow}.get(active, lambda: [])()
    b, bp = btnrow(items)
    tp.update(bp)
    s += t + b + R(10, 146, 620, 238, '#e9ecef', rx=0)
    # لوحة المصغرات يمينًا
    s += R(536, 146, 94, 238, '#f3f3f3', rx=0)
    for i in range(nslides):
        y = 154 + i * (58 if nslides <= 4 else 46)
        on = i == cur
        s += T(622, y + 14, str(i + 1), 10, 'middle', rtl=False, fill=MUTE)
        s += R(548, y, 70, 44, '#fff', APP['ppt'] if on else '#c9c9c9', 2.5 if on else 1, 3)
        if thumbs and i < len(thumbs) and thumbs[i]: s += thumbs[i](548, y, 70, 44)
        else: s += R(556, y + 10, 54, 6, '#bbb', rx=2) + R(562, y + 22, 42, 3, '#ddd', rx=1) + R(562, y + 28, 36, 3, '#ddd', rx=1)
        tp[f'th{i}'] = (548, y, 70, 44)
    # الشريحة
    sh = 220 if notes is None else 180
    sx, sy, sw = 40, 154, 480
    s += R(sx, sy, sw, sh - 8, '#fff', '#c9c9c9', 1, 2)
    tp['slide'] = (sx, sy, sw, sh - 8)
    if notes is not None:
        s += R(sx, sy + sh - 2, sw, 34, '#fff', '#d0d0d0', 1, 2) + T(sx + sw - 10, sy + sh + 20, notes or 'انقر لإضافة ملاحظات', 12, 'start', fill=INK if notes else MUTE)
        tp['notes'] = (sx, sy + sh - 2, sw, 34)
    if slide: s += slide(sx, sy, sw, sh - 8)
    return s, tp

def ph(x, y, w, h, text, size=20, filled=False, b=True, col=INK):
    s = R(x, y, w, h, 'none', '#9aa5ad', 1.2, 2, 'stroke-dasharray="5 4"')
    s += T(x + w / 2, y + h / 2 + size / 3, text, size, 'middle', w=700 if b else 500, fill=col if filled else '#8a959c')
    return s

def title_slide(t1='انقر لإضافة عنوان', t2='انقر لإضافة عنوان فرعي', f1=False, f2=False):
    return lambda x, y, w, h: ph(x + 40, y + 40, w - 80, 70, t1, 26, f1) + ph(x + 80, y + 124, w - 160, 44, t2, 16, f2, b=False)

def content_slide(title='انقر لإضافة عنوان', lines=None, ft=False):
    def d(x, y, w, h):
        s = ph(x + 24, y + 14, w - 48, 44, title, 20, ft)
        s += R(x + 24, y + 68, w - 48, h - 82, 'none', '#9aa5ad', 1.2, 2, 'stroke-dasharray="5 4"')
        if lines:
            for i, L in enumerate(lines):
                s += f'<circle cx="{x+w-42}" cy="{y+92+i*28}" r="3.5" fill="{INK}"/>' + T(x + w - 54, y + 98 + i * 28, L, 16, 'start', w=600)
        else: s += T(x + w / 2, y + 68 + (h - 82) / 2 + 5, 'انقر لإضافة نص', 15, 'middle', fill='#8a959c')
        return s
    return d

def pic(x, y, w, h, rot=0, frame=None):
    "صورة بسيطة: سماء وجبال وشمس"
    cx, cy = x + w / 2, y + h / 2
    g = f'<g transform="rotate({rot} {cx} {cy})">'
    if frame: g += frame(x, y, w, h)
    g += R(x, y, w, h, '#8fd0f5', rx=2) + f'<circle cx="{x+w*.78}" cy="{y+h*.28}" r="{h*.12}" fill="#ffd34d"/>'
    g += f'<path d="M{x} {y+h} L{x+w*.32} {y+h*.42} L{x+w*.55} {y+h*.75} L{x+w*.72} {y+h*.5} L{x+w} {y+h} Z" fill="#3f8f5a"/>'
    g += f'<path d="M{x} {y+h} L{x+w*.32} {y+h*.42} L{x+w*.45} {y+h*.6} L{x+w*.2} {y+h} Z" fill="#2f7346"/>'
    return g + '</g>'

def handles(x, y, w, h, rot=0):
    cx, cy = x + w / 2, y + h / 2
    s = f'<g transform="rotate({rot} {cx} {cy})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#5b8def" stroke-width="1.5"/>'
    for hx in (x, x + w / 2, x + w):
        for hy in (y, y + h / 2, y + h):
            if hx == x + w / 2 and hy == y + h / 2: continue
            s += f'<circle cx="{hx}" cy="{hy}" r="4.5" fill="#fff" stroke="#5b8def" stroke-width="1.5"/>'
    s += f'<line x1="{cx}" y1="{y}" x2="{cx}" y2="{y-20}" stroke="#5b8def" stroke-width="1.5"/><circle cx="{cx}" cy="{y-24}" r="6" fill="#fff" stroke="#5b8def" stroke-width="1.8"/>'
    s += f'<path d="M{cx-3} {y-27} a4 4 0 1 1 -1 5" fill="none" stroke="#5b8def" stroke-width="1.4"/></g>'
    return s

def dialog(x, y, w, h, title, body='', buttons=('إدراج', 'إلغاء')):
    s = R(x + 4, y + 4, w, h, '#00000022', rx=10) + R(x, y, w, h, '#fff', '#c9c9c9', 1.2, 10)
    s += T(x + w - 16, y + 26, title, 14, 'start', w=700) + T(x + 18, y + 26, '✕', 13, 'middle', rtl=False, fill=MUTE)
    pos = {}
    bx = x + 16
    for b in buttons:
        bw = 20 + 10 * len(b)
        prim = b == buttons[0]
        s += R(bx, y + h - 42, bw, 30, '#0f6cbd' if prim else '#fbfbfb', 'none' if prim else '#c9c9c9', 1, 5) + T(bx + bw / 2, y + h - 22, b, 13, 'middle', w=600, fill='#fff' if prim else INK)
        pos[b] = (bx, y + h - 42, bw, 30); bx += bw + 10
    return s + body, pos

# ---------- Excel ----------
COLS = 'ABCDEF'
def excel(active='الشريط الرئيسي', ribbon=None, cells=None, sel=None, rtl=False, namebox=None, fx='', cw=None, hlcol=None, hlrow=None, styles=None):
    s = window('Excel · مصنف ١', APP['excel'])
    t, tp = tabs('excel', active)
    if ribbon is None:
        if active == 'الشريط الرئيسي':
            ribbon = [('لصق', 46, ico('📋', 18, sub='لصق')), '|', ('خط', 80, dropdown('Calibri')), ('حجم', 42, dropdown('11')), ('B', 30, ico('B', 16)),
                      ('تعبئة', 34, hilite_icon()), ('لون', 34, color_A()), '|', ('يمين', 28, align_icon('R')), ('وسط', 28, align_icon('C')), ('يسار', 28, align_icon('L')), '|',
                      ('أنماط الخلية', 70, ico('▦', 16, w=400, color='#107c41', sub='أنماط الخلية')), ('جمع', 46, ico('Σ', 18, sub='جمع'))]
        elif active == 'تخطيط الصفحة':
            ribbon = [('سمات', 50, ico('Aa', 16, sub='سمات')), '|', ('هوامش', 50, ico('▭', 18, w=400, sub='هوامش')), ('اتجاه', 50, ico('▯', 18, w=400, sub='اتجاه')), ('حجم', 46, ico('▢', 18, w=400, sub='حجم')),
                      '|', ('من اليمين إلى اليسار', 92, ico('⇐ ¶', 16, sub='من اليمين لليسار'))]
        else: ribbon = []
    b, bp = btnrow(ribbon); tp.update(bp)
    s += t + b
    # شريط الصيغة
    y0 = 148
    s += R(14, y0, 612, 24, '#fff', '#d0d0d0', 1, 3)
    nb = namebox if namebox is not None else (sel or '')
    if rtl:
        s += R(552, y0 + 2, 70, 20, '#fff', '#bbb', 1, 2) + T(587, y0 + 16, nb, 12, 'middle', rtl=False, w=600) + T(536, y0 + 16, 'fx', 12, 'middle', rtl=False, fill=MUTE, extra='font-style="italic"')
        s += T(520, y0 + 16, fx, 12, 'end', rtl=False, w=600)
        tp['namebox'] = (552, y0 + 2, 70, 20)
    else:
        s += R(18, y0 + 2, 70, 20, '#fff', '#bbb', 1, 2) + T(53, y0 + 16, nb, 12, 'middle', rtl=False, w=600) + T(104, y0 + 16, 'fx', 12, 'middle', rtl=False, fill=MUTE, extra='font-style="italic"')
        s += T(120, y0 + 16, fx, 12, 'start', rtl=False, w=600)
        tp['namebox'] = (18, y0 + 2, 70, 20)
    # الشبكة
    gy = 178; rh = 26; hw = 30
    cw = cw or [92] * 6
    s += R(14, gy, 612, 22 + rh * 7, '#fff', '#d0d0d0', 1, 0)
    xs = []
    if rtl:
        x = 626 - hw
        for c in range(6): xs.append((x - cw[c], cw[c])); x -= cw[c]
        hx = 626 - hw
    else:
        x = 14 + hw
        for c in range(6): xs.append((x, cw[c])); x += cw[c]
        hx = 14
    s += R(hx, gy, hw, 22, '#f0f0f0', rx=0)
    for c, (cx, w) in enumerate(xs):
        on = hlcol == COLS[c] or (sel and sel[0] == COLS[c])
        s += R(cx, gy, w, 22, '#d3ecdc' if on else '#f0f0f0', '#d0d0d0', .8, 0) + T(cx + w / 2, gy + 16, COLS[c], 12, 'middle', rtl=False, w=700 if on else 500, fill='#107c41' if on else '#444')
        tp['col' + COLS[c]] = (cx, gy, w, 22)
    for r in range(7):
        y = gy + 22 + r * rh
        on = hlrow == r + 1 or (sel and sel[1:] == str(r + 1))
        s += R(hx, y, hw, rh, '#d3ecdc' if on else '#f0f0f0', '#d0d0d0', .8, 0) + T(hx + hw / 2, y + 17, str(r + 1), 12, 'middle', rtl=False, w=700 if on else 500, fill='#107c41' if on else '#444')
        tp['row' + str(r + 1)] = (hx, y, hw, rh)
        for c, (cx, w) in enumerate(xs):
            s += f'<rect x="{cx}" y="{y}" width="{w}" height="{rh}" fill="none" stroke="#e1e1e1" stroke-width=".8"/>'
            tp[COLS[c] + str(r + 1)] = (cx, y, w, rh)
    if styles:
        for ref, st in styles.items():
            x, y, w, h = tp[ref]
            if st.get('bg'): s += R(x + .5, y + .5, w - 1, h - 1, st['bg'], rx=0)
    if cells:
        for ref, v in cells.items():
            x, y, w, h = tp[ref]
            st = (styles or {}).get(ref, {})
            num = isinstance(v, (int, float)) or (isinstance(v, str) and v.replace('.', '').isdigit())
            vv = str(v)
            if num:  # الأرقام يمين الخلية
                s += T(x + w - 6, y + 18, vv, st.get('size', 13), 'end', rtl=False, w=800 if st.get('b') else 500, fill=st.get('c', INK))
            else:
                ar = any('؀' <= ch <= 'ۿ' for ch in vv)
                if ar: s += T(x + w - 6, y + 18, vv, st.get('size', 12), 'start', w=800 if st.get('b') else 500, fill=st.get('c', INK))
                elif rtl: s += T(x + w - 6, y + 18, vv, st.get('size', 13), 'end', rtl=False, w=800 if st.get('b') else 500, fill=st.get('c', INK))
                else: s += T(x + 6, y + 18, vv, st.get('size', 13), 'start', rtl=False, w=800 if st.get('b') else 500, fill=st.get('c', INK))
    if sel and sel in tp:
        x, y, w, h = tp[sel]
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#107c41" stroke-width="2.5"/>' + R(x + w - 4 if not rtl else x - 2, y + h - 4, 6, 6, '#107c41', rx=0)
    return s, tp

# ---------- المتصفح ----------
def browser(url='https://www.moe.gov.sa', page=None, tabs_=None, active_tab=0):
    s = window('', None, light=True)
    s = R(10, 10, 620, 374, '#fff', '#c9c9c9', 1.5, 10)
    s += f'<path d="M10 20 a10 10 0 0 1 10 -10 h600 a10 10 0 0 1 10 10 v22 h-620z" fill="#e8eaed"/>'
    pos = {}
    tabs_ = tabs_ or ['وزارة التعليم']
    x = 610
    for i, t in enumerate(tabs_):
        w = 150
        on = i == active_tab
        if on: s += f'<path d="M{x-w} 42 v-20 a8 8 0 0 1 8 -8 h{w-16} a8 8 0 0 1 8 8 v20z" fill="#fff"/>'
        s += T(x - 12, 33, t, 12, 'start', w=600 if on else 500) + T(x - w + 14, 33, '✕', 10, 'middle', rtl=False, fill=MUTE)
        pos['tab' + str(i)] = (x - w, 14, w, 28); x -= w + 4
    s += T(x - 12, 33, '+', 18, 'middle', rtl=False, fill='#444'); pos['newtab'] = (x - 24, 16, 24, 24)
    # أزرار التنقل في RTL: رجوع (→) يمينًا ثم تقدم ثم تحديث
    s += T(608, 67, '→', 18, 'middle', rtl=False, fill='#333', w=700) ; pos['رجوع'] = (594, 48, 28, 28)
    s += T(578, 67, '←', 18, 'middle', rtl=False, fill='#aaa', w=700) ; pos['تقدم'] = (564, 48, 28, 28)
    s += T(548, 68, '⟳', 19, 'middle', rtl=False, fill='#333') ; pos['تحديث'] = (534, 48, 28, 28)
    s += R(60, 50, 466, 26, '#f1f3f4', rx=13) + T(510, 68, '🔒', 11, 'middle', rtl=False) + T(496, 68, url, 13, 'end', rtl=False, w=500)
    pos['العنوان'] = (60, 50, 466, 26)
    s += T(34, 68, '⋯', 16, 'middle', rtl=False, fill='#444')
    s += f'<line x1="10" y1="84" x2="630" y2="84" stroke="#e0e0e0"/>'
    if page: s += page
    return s, pos

def site_page(scroll=0, link_hl=False):
    "صفحة موقع تعليمي داخل المتصفح"
    s = f'<clipPath id="pg"><rect x="11" y="85" width="604" height="298"/></clipPath><g clip-path="url(#pg)"><g transform="translate(0,{-scroll})">'
    s += R(11, 85, 604, 46, '#0f7a5a', rx=0) + T(596, 114, 'وزارة التعليم', 16, 'start', w=800, fill='#fff')
    for i, n in enumerate(['الرئيسية', 'الطلاب', 'المعلمون', 'الأخبار']): s += T(420 - i * 80, 114, n, 13, 'middle', w=600, fill='#fff')
    s += R(30, 146, 570, 110, '#e6f3ee', rx=10) + T(580, 186, 'مرحبًا بكم في منصة التعلّم', 20, 'start', w=800, fill='#0f5a43') + T(580, 214, 'دروس وأنشطة لطلاب المرحلة الابتدائية', 13, 'start', fill='#2f4a5c')
    s += T(580, 286, 'روابط مهمة', 15, 'start', w=800)
    for i, n in enumerate(['جدول الحصص', 'الكتب الدراسية', 'الاختبارات', 'المسابقات']):
        y = 314 + i * 30
        s += T(580, y, n, 14, 'start', w=600, fill='#1a5fd0', extra='text-decoration="underline"')
    s += R(30, 440, 570, 80, '#f3f3f3', rx=8) + T(580, 470, 'آخر الأخبار', 14, 'start', w=700)
    s += '</g></g>'
    # شريط التمرير
    s += R(618, 88, 8, 292, '#f1f1f1', rx=4) + R(619, 92 + scroll * .6, 6, 120, '#b0b0b0', rx=3)
    return s

def search_page(q='', results=False, hl_res=None):
    s = ''
    if not results:
        s += T(320, 170, 'محرك البحث', 30, 'middle', w=800, fill='#1a5fd0')
        s += R(140, 196, 360, 40, '#fff', '#c6c6c6', 1.5, 20) + T(484, 222, q or 'اكتب كلمة البحث', 15, 'start', fill=INK if q else MUTE)
        if q: s += f'<line x1="{484-9*len(q)}" y1="206" x2="{484-9*len(q)}" y2="228" stroke="{INK}" stroke-width="1.6"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></line>'
        s += f'<circle cx="166" cy="214" r="7" fill="none" stroke="#1a5fd0" stroke-width="2.2"/><line x1="161" y1="219" x2="155" y2="225" stroke="#1a5fd0" stroke-width="2.4"/>'
        s += R(262, 254, 116, 32, '#f3f3f3', '#dcdcdc', 1, 6) + T(320, 275, 'بحث', 14, 'middle', w=600)
    else:
        s += R(200, 96, 300, 30, '#fff', '#c6c6c6', 1.2, 15) + T(486, 116, q, 13, 'start', w=600)
        res = [('الكواكب - موسوعة العلوم للأطفال', 'www.science-kids.edu.sa', 'تعرّف على كواكب المجموعة الشمسية الثمانية...'),
               ('المجموعة الشمسية | وزارة التعليم', 'www.moe.gov.sa', 'درس مبسط عن الشمس والكواكب مع صور وأنشطة.'),
               ('كواكب ونجوم - مدونة شخصية', 'blog-example.com', 'معلومات متنوعة كتبها أحد الهواة...')]
        for i, (t, u, d) in enumerate(res):
            y = 150 + i * 72
            if hl_res == i: s += hl(30, y - 18, 570, 62)
            s += f'<text x="590" y="{y}" font-size="11" fill="#2a7a3b" text-anchor="end" direction="ltr">{u}</text>'
            s += T(590, y + 20, t, 16, 'start', w=600, fill='#1a0dab', extra='text-decoration="underline"' if hl_res == i else '')
            s += T(590, y + 39, d, 12, 'start', fill='#4d5156')
    return s

# ---------- تطبيقات أخرى ----------
def recorder(state='idle', list_=False, sel=None):
    s = window('مسجل الصوت', None, light=True)
    s += R(11, 31, 618, 352, '#f7f7f9', rx=0)
    pos = {}
    if list_:
        s += R(420, 31, 209, 352, '#efeff2', rx=0) + T(612, 58, 'التسجيلات', 13, 'start', w=700)
        for i, (n, d) in enumerate([('تعريف بنفسي', '0:12'), ('تسجيل (2)', '0:31'), ('تسجيل (1)', '0:08')]):
            y = 72 + i * 50
            if sel == i: s += R(428, y, 194, 44, '#dfe6f3', rx=6)
            s += T(612, y + 20, '🎵 ' + n, 13, 'start', w=600) + T(612, y + 37, d, 11, 'start', fill=MUTE)
            pos['rec' + str(i)] = (428, y, 194, 44)
        cx = 215
    else: cx = 320
    # موجة
    import math
    if state in ('rec', 'play'):
        for i in range(40):
            hgt = 8 + 30 * abs(math.sin(i * .7)) * (0.4 + 0.6 * abs(math.cos(i * .23)))
            s += R(cx - 160 + i * 8, 170 - hgt / 2, 4, hgt, '#c42b1c' if state == 'rec' else '#0f6cbd', rx=2)
        s += T(cx, 122, '00:07' if state == 'rec' else '00:04 / 00:12', 26, 'middle', rtl=False, w=600)
    else:
        s += T(cx, 150, '00:00', 34, 'middle', rtl=False, w=300, fill='#666')
    if state == 'rec':
        s += f'<circle cx="{cx}" cy="270" r="34" fill="#fff" stroke="#c9c9c9" stroke-width="1.5"/>' + R(cx - 12, 258, 24, 24, '#c42b1c', rx=4)
        s += T(cx, 330, 'إيقاف', 13, 'middle', w=600); pos['إيقاف'] = (cx - 36, 234, 72, 72)
    elif state == 'play':
        s += f'<circle cx="{cx}" cy="270" r="30" fill="#0f6cbd"/>' + R(cx - 9, 257, 6, 26, '#fff', rx=1) + R(cx + 3, 257, 6, 26, '#fff', rx=1)
        s += T(cx + 120, 276, '⇪ مشاركة', 14, 'middle', w=600); pos['مشاركة'] = (cx + 80, 254, 80, 34)
        s += T(cx - 120, 276, '✎ إعادة تسمية', 13, 'middle', w=600); pos['إعادة تسمية'] = (cx - 172, 254, 104, 34)
    else:
        s += f'<circle cx="{cx}" cy="270" r="36" fill="#c42b1c"/><circle cx="{cx}" cy="270" r="13" fill="#fff"/>'
        s += T(cx, 330, 'بدء التسجيل', 13, 'middle', w=600); pos['تسجيل'] = (cx - 38, 232, 76, 76)
    return s, pos

def photos_viewer(rot=0, editing=False, tool=None, crop=False, filt=None, bright=0, video=False):
    s = window('الصور', None, light=True)
    s += R(11, 31, 618, 352, '#202124', rx=0)
    pos = {}
    if editing:
        # شريط أدوات التحرير
        s += R(11, 31, 618, 40, '#2b2c30', rx=0)
        for i, (n, g) in enumerate([('اقتصاص', '⌗'), ('تدوير', '⟳'), ('تعديل', '☼'), ('مرشح', '◐')]):
            x = 520 - i * 90
            on = tool == n
            s += R(x - 40, 36, 80, 30, '#3c4a5c' if on else '#2b2c30', rx=6) + T(x, 57, g + ' ' + n, 13, 'middle', w=600, fill='#fff')
            pos[n] = (x - 40, 36, 80, 30)
        s += R(30, 37, 100, 28, '#0f6cbd', rx=6) + T(80, 56, 'حفظ نسخة', 12, 'middle', w=700, fill='#fff'); pos['حفظ نسخة'] = (30, 37, 100, 28)
        iy = 84
    else:
        s += T(600, 56, '✎ تحرير', 13, 'start', w=600, fill='#fff'); pos['تحرير'] = (540, 40, 76, 26)
        iy = 70
    px, pw, phh = 170, 300, 200
    if not video:
        flt = ''
        if filt == 'bw': flt = ' style="filter:grayscale(1)"'
        elif filt == 'warm': flt = ' style="filter:sepia(.25) saturate(1.35)"'
        elif bright: flt = f' style="filter:brightness({1+bright*.6}) contrast(1.08)"'
        s += f'<g{flt}>' + pic(px, iy + 20, pw, phh, rot) + '</g>'
        if crop:
            s += f'<rect x="{px+30}" y="{iy+40}" width="{pw-70}" height="{phh-50}" fill="none" stroke="#fff" stroke-width="2.5"/>'
            s += f'<path d="M{px} {iy+20} h{pw} v{phh} h-{pw}z M{px+30} {iy+40} v{phh-50} h{pw-70} v-{phh-50}z" fill="#000" fill-opacity=".55" fill-rule="evenodd"/>'
            for (a, b) in [(px + 30, iy + 40), (px + pw - 40, iy + 40), (px + 30, iy + phh - 10), (px + pw - 40, iy + phh - 10)]:
                s += R(a - 5, b - 5, 10, 10, '#fff', rx=1)
    else:
        s += R(px, iy + 20, pw, phh, '#000', rx=4) + pic(px + 40, iy + 40, pw - 80, phh - 60)
    if not editing:
        s += T(40, iy + 125, '‹', 34, 'middle', rtl=False, fill='#fff'); pos['يسار'] = (26, iy + 95, 30, 40)
        s += T(600, iy + 125, '›', 34, 'middle', rtl=False, fill='#fff'); pos['يمين'] = (586, iy + 95, 30, 40)
    pos['img'] = (px, iy + 20, pw, phh)
    if video:
        y = iy + 238
        s += R(40, y, 560, 6, '#555', rx=3) + R(340, y, 260, 6, '#0f6cbd', rx=3) + f'<circle cx="340" cy="{y+3}" r="7" fill="#fff"/>'
        s += T(320, y + 42, '⏸', 24, 'middle', rtl=False, fill='#fff') + T(370, y + 40, '⏭', 18, 'middle', rtl=False, fill='#fff') + T(270, y + 40, '⏮', 18, 'middle', rtl=False, fill='#fff')
        s += T(120, y + 40, '🔊 ▬▬▬', 15, 'middle', rtl=False, fill='#fff') + T(560, y + 40, '0:18 / 0:45', 12, 'middle', rtl=False, fill='#ddd')
        pos['controls'] = (90, y + 18, 380, 34)
    return s, pos

def filmstrip(y=300, active=None):
    s = R(11, y, 618, 82, '#2b2c30', rx=0); pos = {}
    for i, (n, f) in enumerate([('أصلي', ''), ('أبيض وأسود', 'grayscale(1)'), ('دافئ', 'sepia(.5) saturate(1.5)'), ('بارد', 'hue-rotate(25deg) saturate(1.3)'), ('ساطع', 'brightness(1.3)')]):
        x = 520 - i * 100
        s += f'<g style="filter:{f}">' + pic(x - 34, y + 8, 68, 46) + '</g>' + T(x, y + 72, n, 11, 'middle', w=600, fill='#fff')
        pos[n] = (x - 36, y + 6, 72, 52)
        if active == n: s += f'<rect x="{x-37}" y="{y+5}" width="74" height="52" fill="none" stroke="#4aa3ff" stroke-width="3"/>'
    return s, pos

def sliders(y, items, hl_i=None):
    s = R(478, y, 146, 30 + 46 * len(items), '#2b2c30', rx=8); pos = {}
    for i, (n, v) in enumerate(items):
        yy = y + 26 + i * 46
        s += T(612, yy, n, 12, 'start', w=600, fill='#fff') + R(488, yy + 10, 126, 4, '#555', rx=2) + R(551, yy + 10, max(1, 63 * v), 4, '#4aa3ff', rx=2) + f'<circle cx="{551+63*v}" cy="{yy+12}" r="7" fill="#fff"/>'
        pos[n] = (484, yy - 14, 134, 36)
    return s, pos
