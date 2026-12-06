# مولّد رسوم واجهة سكراتش (عربي) من نص الخطوة
import re, sys
sys.path.insert(0, '/home/claude/work')
from w11 import R, T, hl, click, ptr, esc, HL, INK, MUTE

CATS = [('الحركة', '#4c97ff'), ('الهيئة', '#9966ff'), ('الصوت', '#cf63cf'), ('الأحداث', '#ffbf00'), ('التحكم', '#ffab19'),
        ('الاستشعار', '#5cb1d6'), ('العمليات', '#59c059'), ('المتغيرات', '#ff8c1a'), ('لبناتي', '#ff6680')]
CATCOL = dict(CATS); CATCOL['القلم'] = '#0fbd8c'
PALETTE = {
 'الحركة': ['تحرك ١٠ خطوات', 'استدر ١٥ درجة', 'اذهب إلى الموضع س: ٠ ص: ٠', 'اتجه نحو الاتجاه ٩٠', 'ارتد إذا كنت عند الحافة'],
 'الهيئة': ['قل مرحبًا! لمدة ٢ ثانية', 'قل مرحبًا!', 'بدّل المظهر إلى', 'التالي مظهر', 'أظهر'],
 'الصوت': ['شغّل الصوت حتى النهاية', 'ابدأ الصوت', 'أوقف كل الأصوات'],
 'الأحداث': ['عند نقر العلم الأخضر', 'عند ضغط مفتاح المسافة', 'عند نقر هذا الكائن', 'عند تلقي رسالة', 'بث رسالة'],
 'التحكم': ['انتظر ١ ثانية', 'كرر ١٠', 'كرر باستمرار', 'إذا ... ثم', 'كرر حتى'],
 'الاستشعار': ['ملامس لمؤشر الفأرة؟', 'ملامس للون؟', 'اسأل وانتظر', 'الإجابة', 'مفتاح المسافة مضغوط؟'],
 'العمليات': ['( ) + ( )', '( ) - ( )', '( ) > ( )', 'اربط تفاحة موز', 'عدد عشوائي'],
 'المتغيرات': ['اجعل متغيري مساويًا ٠', 'غيّر متغيري بمقدار ١', 'أنشئ متغيرًا'],
 'القلم': ['امسح الكل', 'أنزل القلم', 'ارفع القلم', 'اجعل لون القلم', 'اجعل حجم القلم مساويًا ١'],
}
VERB = [('عند', 'الأحداث'), ('بث', 'الأحداث'), ('أرسل', 'الأحداث'), ('قل', 'الهيئة'), ('فكر', 'الهيئة'), ('التالي مظهر', 'الهيئة'), ('بدّل', 'الهيئة'), ('بدل', 'الهيئة'), ('أظهر', 'الهيئة'), ('اختف', 'الهيئة'),
        ('تحرك', 'الحركة'), ('استدر', 'الحركة'), ('اذهب', 'الحركة'), ('اتجه', 'الحركة'), ('ارتد', 'الحركة'), ('غيّر الموضع', 'الحركة'), ('انزلق', 'الحركة'), ('اجعل نمط الدوران', 'الحركة'), ('غيّر س', 'الحركة'), ('غيّر ص', 'الحركة'), ('اجعل س', 'الحركة'), ('اجعل ص', 'الحركة'),
        ('شغّل الصوت', 'الصوت'), ('ابدأ الصوت', 'الصوت'), ('شغل', 'الصوت'),
        ('انتظر', 'التحكم'), ('كرر', 'التحكم'), ('إذا', 'التحكم'), ('أوقف', 'التحكم'),
        ('اسأل', 'الاستشعار'), ('ملامس', 'الاستشعار'), ('الإجابة', 'الاستشعار'), ('مفتاح', 'الاستشعار'),
        ('اربط', 'العمليات'), ('عدد عشوائي', 'العمليات'),
        ('أنزل القلم', 'القلم'), ('ارفع القلم', 'القلم'), ('امسح الكل', 'القلم'), ('اجعل لون القلم', 'القلم'), ('غيّر لون القلم', 'القلم'), ('اجعل حجم القلم', 'القلم'),
        ('اجعل', 'المتغيرات'), ('غيّر', 'المتغيرات')]

def blockcat(t):
    for v, c in VERB:
        if t.startswith(v): return c
    return None

def is_block(t):
    return blockcat(t) is not None and len(t) < 40

def block(x, y, text, cat, w=None, hat=False, cap=False):
    col = CATCOL.get(cat, '#4c97ff')
    w = w or max(120, 26 + len(text) * 7.2)
    h = 30
    if hat:
        s = f'<path d="M{x} {y+14} q{w*.12} -22 {w*.28} 0 h{w*.72-6} a6 6 0 0 1 6 6 v{h-6} h-{w} z" fill="{col}" stroke="#00000033"/>'
        yy = y + h + 6
    else:
        s = R(x, y, w, h, col, '#00000033', 1, 5)
        yy = y + h / 2 + 6
    s += T(x + w - 10, yy if hat else y + 21, text, 13, 'start', w=700, fill='#fff')
    return s, w

def c_block(x, y, text, w, inner_h):
    col = CATCOL['التحكم']
    s = R(x, y, w, 30, col, '#00000033', 1, 5) + R(x + w - 18, y + 28, 18, inner_h + 4, col, rx=0) + R(x, y + 30 + inner_h, w, 18, col, '#00000033', 1, 5)
    s += T(x + w - 10, y + 21, text, 13, 'start', w=700, fill='#fff')
    return s

def script_svg(x, y, blocks, hl_last=False):
    """blocks: list of texts. C-blocks (كرر/إذا) wrap following blocks."""
    s = ''; yy = y; w = 210
    i = 0; inner = []; cblock = None
    items = []
    for b in blocks:
        cat = blockcat(b) or 'الحركة'
        items.append((b, cat))
    # بسيط: أول كرر/إذا يحتضن ما بعده
    idx = next((k for k, (b, c) in enumerate(items) if c == 'التحكم' and (b.startswith('كرر') or b.startswith('إذا'))), None)
    for k, (b, cat) in enumerate(items):
        hat = b.startswith('عند')
        if idx is not None and k == idx:
            n_in = len(items) - k - 1
            ih = max(1, n_in) * 32
            s += c_block(x, yy, b, w, ih)
            ystart = yy + 32
            for j, (b2, c2) in enumerate(items[k + 1:]):
                bs, _ = block(x, ystart + j * 32, b2, c2, w - 18)
                s += bs
            if hl_last and n_in: s += hl(x, ystart + (n_in - 1) * 32, w - 18, 30, 6)
            elif hl_last: s += hl(x, yy, w, 30, 6)
            return s
        bs, _ = block(x, yy, b, cat, w, hat=hat)
        s += bs
        if hl_last and k == len(items) - 1: s += hl(x, yy + (14 if hat else 0), w, 30, 6)
        yy += 46 if hat else 32
    return s

def sprite(cx, cy, scale=1, rot=0, costume=0):
    # كائن أصلي: روبوت صغير
    c = ['#2a86c9', '#2e9c5f', '#7a5bd1'][costume % 3]
    return (f'<g transform="translate({cx},{cy}) rotate({rot}) scale({scale})">'
            f'<line x1="0" y1="-34" x2="0" y2="-24" stroke="#333" stroke-width="2.5"/><circle cx="0" cy="-36" r="4" fill="#f5b400"/>'
            f'<rect x="-24" y="-24" width="48" height="38" rx="10" fill="{c}" stroke="#123" stroke-width="2"/>'
            f'<rect x="-17" y="-17" width="34" height="22" rx="7" fill="#12343f"/><circle cx="-8" cy="-6" r="4" fill="#7ff0c0"/><circle cx="8" cy="-6" r="4" fill="#7ff0c0"/>'
            f'<rect x="-14" y="16" width="28" height="14" rx="4" fill="{c}" stroke="#123" stroke-width="2"/></g>')

EMO = {'ديناصور': '🦖', 'ديك': '🐓', 'سمكة': '🐟', 'كرة': '⚽', 'نجمة': '⭐', 'صقر': '🦅', 'مركبة': '🚀', 'دجاجة': '🐔'}

def stage(x, y, w, h, bubble=None, sx=None, backdrop='plain', pen=None, rot=0, costume=0):
    s = R(x, y, w, h, '#fff', '#c9c9c9', 1.2, 4)
    if backdrop == 'beach': s += R(x, y, w, h * .6, '#bfe6ff', rx=4) + R(x, y + h * .6, w, h * .4, '#f3d99b', rx=0)
    elif backdrop == 'space': s += R(x, y, w, h, '#1b1f4b', rx=4) + ''.join(f'<circle cx="{x+((i*53)%w)}" cy="{y+((i*37)%h)}" r="1.5" fill="#fff"/>' for i in range(20))
    elif backdrop == 'court': s += R(x, y, w, h, '#e6a56b', rx=4) + f'<circle cx="{x+w/2}" cy="{y+h/2}" r="{h*.22}" fill="none" stroke="#fff" stroke-width="3"/>' + f'<line x1="{x+w/2}" y1="{y}" x2="{x+w/2}" y2="{y+h}" stroke="#fff" stroke-width="3"/>'
    if pen: s += pen
    cx = sx if sx is not None else x + w / 2; cy = y + h / 2 + 10
    s += sprite(cx, cy, .9, rot, costume)
    if bubble:
        bw = max(70, len(bubble) * 8 + 20)
        s += R(cx + 20, cy - 70, bw, 32, '#fff', '#999', 1.5, 14) + T(cx + 20 + bw - 10, cy - 49, bubble, 12, 'start', w=700)
    return s

def editor(cat=None, palette_hl=None, script=None, tab='المقاطع', stage_kw=None, hl_ui=None, menu=None, extra='', hl_last=False, ext=False):
    """واجهة سكراتش RTL: الفئات يمين، اللبنات، منطقة البرمجة، المنصة يسار."""
    s = R(4, 4, 632, 384, '#e9f1fc', rx=12)
    # شريط علوي
    s += R(4, 4, 632, 34, '#855cd6', rx=12) + R(4, 24, 632, 14, '#855cd6', rx=0)
    s += T(610, 26, 'ملف', 13, 'start', w=700, fill='#fff') + T(565, 26, 'تحرير', 13, 'start', w=700, fill='#fff') + R(380, 11, 130, 20, '#fff', rx=4) + T(500, 26, 'مشروعي', 12, 'start', w=600)
    s += R(320, 11, 52, 20, '#ff8c1a', rx=10) + T(346, 26, 'مشاركة', 11, 'middle', w=700, fill='#fff')
    pos = {'ملف': (596, 8, 36, 26), 'تحرير': (548, 8, 40, 26)}
    # تبويبات
    for i, t in enumerate(['المقاطع', 'المظاهر', 'الأصوات']):
        x = 560 - i * 78
        on = t == tab
        s += R(x - 34, 42, 72, 24, '#fff' if on else '#d9e3f2', rx=6) + T(x + 2, 59, t, 12, 'middle', w=800 if on else 600, fill='#855cd6' if on else '#575e75')
        pos[t] = (x - 34, 42, 72, 24)
    # الفئات
    s += R(590, 68, 46, 316, '#fff', '#d9d9d9', 1, 0)
    for i, (n, c) in enumerate(CATS + ([('القلم', '#0fbd8c')] if ext else [])):
        y = 80 + i * 28
        on = n == cat
        s += f'<circle cx="613" cy="{y}" r="9" fill="{c}" stroke="{"#333" if on else "#fff"}" stroke-width="{2 if on else 1}"/>' + T(613, y + 20, n, 8, 'middle', w=800 if on else 500, fill='#575e75')
        pos['cat:' + n] = (591, y - 12, 44, 30)
    # زر إضافة ملحق
    s += R(590, 350, 46, 34, '#855cd6', rx=0) + T(613, 373, '⊞', 18, 'middle', rtl=False, fill='#fff', w=800); pos['ملحق'] = (590, 350, 46, 34)
    # لوحة اللبنات
    s += R(430, 68, 160, 316, '#f9f9f9', '#e0e0e0', 1, 0)
    if tab == 'المقاطع' and cat in PALETTE:
        s += T(580, 90, cat, 13, 'start', w=800)
        for i, b in enumerate(PALETTE[cat]):
            y = 102 + i * 40
            bs, w = block(436, y, b, cat, 148, hat=b.startswith('عند'))
            s += bs; pos['pal:' + b] = (436, y, 148, 34)
    elif tab == 'المظاهر':
        for i in range(3):
            y = 80 + i * 90
            s += R(450, y, 120, 80, '#fff', '#855cd6' if i == 0 else '#ccc', 2 if i == 0 else 1, 8) + sprite(510, y + 36, .7, 0, i) + T(510, y + 76, f'مظهر {"١٢٣"[i]}', 10, 'middle', w=600)
    elif tab == 'الأصوات':
        for i, n in enumerate(['مواء', 'عصفور', 'طبل']):
            y = 80 + i * 70
            s += R(450, y, 120, 60, '#fff', '#855cd6' if i == 1 else '#ccc', 2 if i == 1 else 1, 8) + T(510, y + 30, '🔊', 18, 'middle', rtl=False) + T(510, y + 52, n, 11, 'middle', w=600)
    # منطقة البرمجة
    s += R(196, 68, 232, 316, '#fff', '#e0e0e0', 1, 0)
    if script: s += script_svg(206, 84, script, hl_last)
    # المنصة
    s += R(8, 42, 184, 22, '#e9f1fc', rx=0)
    s += f'<path d="M168 47 l0 14 M168 47 l12 5 l-12 5" stroke="#4cbf56" stroke-width="2.5" fill="#4cbf56"/>' + R(146, 47, 12, 12, '#ec5959', rx=2)
    pos['علم'] = (160, 44, 26, 20); pos['قف'] = (142, 44, 20, 20)
    sk = stage_kw or {}
    s += stage(8, 66, 184, 138, **sk)
    pos['منصة'] = (8, 66, 184, 138)
    # الكائنات
    s += R(8, 210, 184, 174, '#fff', '#e0e0e0', 1, 6) + T(184, 230, 'الكائن: كائن١', 11, 'start', w=600)
    s += R(120, 244, 64, 64, '#e9f1fc', '#855cd6', 2, 8) + sprite(152, 278, .55) + T(152, 322, 'كائن١', 10, 'middle', w=600)
    pos['كائن'] = (120, 244, 64, 64)
    s += f'<circle cx="160" cy="360" r="16" fill="#855cd6"/>' + T(160, 366, '+', 18, 'middle', rtl=False, fill='#fff', w=800); pos['اختيار كائن'] = (142, 342, 36, 36)
    s += f'<circle cx="40" cy="360" r="16" fill="#855cd6"/>' + T(40, 366, '🖼', 13, 'middle', rtl=False); pos['اختيار خلفية'] = (22, 342, 36, 36)
    if menu: s += menu
    s += extra
    return s, pos

def lib_dialog(title, items, sel=None):
    s = R(30, 50, 580, 320, '#fff', '#855cd6', 2, 12) + R(30, 50, 580, 40, '#855cd6', rx=12) + R(30, 76, 580, 14, '#855cd6', rx=0) + T(320, 77, title, 16, 'middle', w=800, fill='#fff')
    for i, n in enumerate(items):
        c = i % 4; r = i // 4
        x = 470 - c * 140; y = 110 + r * 120
        s += R(x, y, 120, 100, '#fff', HL if sel == i else '#ccc', 3 if sel == i else 1, 10) + T(x + 60, y + 90, n, 12, 'middle', w=700)
        s += T(x + 60, y + 62, EMO.get(n, '🙂'), 40, 'middle', rtl=False) if 'كائن' in title else T(x + 60, y + 58, {'القلم': '✏️', 'الموسيقى': '🎵', 'الفيديو': '🎥', 'الترجمة': '🌐'}[n], 36, 'middle', rtl=False) if 'ملحق' in title else R(x + 12, y + 10, 96, 60, ['#bfe6ff', '#1b1f4b', '#e6a56b', '#f3d99b', '#a6e3b8', '#fde8e4', '#ddd', '#cdb4f5'][i % 8], rx=6)
        if sel == i: s += click(x + 60, y + 45)
    return s

def file_menu(hl_items=()):
    items = ['جديد', 'تحميل من حاسوبك', 'حفظ إلى حاسوبك', 'حفظ الآن', 'حفظ نسخة']
    s = R(470, 34, 160, 34 * len(items) + 8, '#855cd6', rx=6)
    for i, n in enumerate(items):
        y = 40 + i * 34
        s += T(616, y + 22, n, 13, 'start', w=700, fill='#fff')
        if n in hl_items: s += hl(474, y, 152, 30, 4)
    return s

# ---------- مولّد تلقائي من النص
QUOTE = re.compile(r'«([^»]+)»')

def auto(text, detail, ctx):
    """ctx: حالة الدرس (script, backdrop, pen, ext). يعيد svg body."""
    t = text + ' ' + detail
    quotes = [q.strip() for q in QUOTE.findall(t)]
    blocks = [q for q in quotes if is_block(q)]
    cat = None
    for n, _ in CATS + [('القلم', '')]:
        if n in t: cat = n; break
    if blocks and not cat: cat = blockcat(blocks[0])
    for b in blocks:
        if b not in ctx['script']: ctx['script'].append(b)
    if 'القلم' in t or 'ملحق' in t: ctx['ext'] = True
    if 'خلفية' in t and ('اختر' in t or 'اختيار' in t): ctx['backdrop'] = 'beach'
    ctx['script'] = [b for b in ctx['script'] if b.startswith('عند')][:1] + [b for b in ctx['script'] if not b.startswith('عند')]
    scr = ctx['script'][:1] + ctx['script'][1:][-6:]
    bubble = None
    for b in ctx['script']:
        m = re.match(r'(?:قل|فكر) (.+?)(?: لمدة.*)?$', b)
        if m: bubble = m.group(1)[:16]
    pen = None
    if ctx.get('ext') and any(b.startswith('أنزل') for b in ctx['script']) or 'المربع' in t or 'مربع' in t:
        pen = '<rect x="60" y="90" width="80" height="80" fill="none" stroke="#2a86c9" stroke-width="3"/>'
    if 'مثلث' in t: pen = '<path d="M100 85 L145 170 L55 170 Z" fill="none" stroke="#e2574c" stroke-width="3"/>'
    if 'دائرة' in t: pen = '<circle cx="100" cy="135" r="45" fill="none" stroke="#2e9c5f" stroke-width="3"/>'
    run = any(k in t for k in ['اضغط العلم', 'شغّل', 'شغل', 'جرّب', 'جرب', 'العلم الأخضر لبدء', 'نفّذ', 'تابع'])
    sk = dict(bubble=bubble if run or 'فقاعة' in t else None, backdrop=ctx['backdrop'], pen=pen if (run or pen and 'ارسم' in t or 'نرسم' in t) else None)
    if 'استدر' in t or 'تدور' in t: sk['rot'] = 20
    tab = 'الأصوات' if ('الأصوات' in t or 'صوت' in t and 'تبويب' in t) else 'المظاهر' if 'المظاهر' in t or 'مظهر' in t and 'تبويب' in t else 'المقاطع'
    menu = None; extra = ''
    if 'ملف' in t and ('حفظ' in t or 'قائمة' in t or 'جديد' in t): menu = file_menu([n for n in ['حفظ الآن', 'حفظ نسخة', 'جديد', 'حفظ إلى حاسوبك'] if n in t] or ['حفظ الآن'])
    s, p = editor(cat, script=scr, tab=tab, stage_kw=sk, menu=menu, hl_last=bool(blocks), ext=ctx.get('ext'))
    if cat and ('cat:' + cat) in p and not menu: extra += hl(*p['cat:' + cat], 6)
    for b in blocks:
        if 'pal:' + b in p: extra += hl(*p['pal:' + b], 6)
    if run: extra += hl(*p['علم'], 5) + click(172, 54)
    if 'إيقاف' in t or 'قف' in t.split(): extra += hl(*p['قف'], 4)
    if tab != 'المقاطع': extra += hl(*p[tab], 6)
    if 'اختيار خلفية' in t or 'مكتبة الخلفيات' in t:
        if 'مكتبة' in t: return s + lib_dialog('اختر خلفية', ['شاطئ', 'فضاء', 'ملعب', 'صحراء', 'حديقة', 'غرفة', 'مدرسة', 'جبال'], sel=0)
        extra += hl(*p['اختيار خلفية'], 18) + click(40, 360)
    if 'اختيار كائن' in t or 'مكتبة الكائنات' in t:
        if 'مكتبة' in t: return s + lib_dialog('اختر كائنًا', ['ديناصور', 'ديك', 'سمكة', 'كرة', 'نجمة', 'صقر', 'مركبة', 'دجاجة'], sel=0)
        extra += hl(*p['اختيار كائن'], 18) + click(160, 360)
    if 'إضافة ملحق' in t: extra += hl(*p['ملحق'], 4) + click(613, 367)
    if '«القلم»' in t and 'اختر' in t:
        return s + lib_dialog('اختر ملحقًا', ['القلم', 'الموسيقى', 'الفيديو', 'الترجمة'], sel=0)
    if ('حذف' in t or 'مضاعفة' in t) and 'كائن' in t:
        x, y, w, h = p['كائن']
        m = R(x - 110, y + 20, 110, 104, '#fff', '#ccc', 1, 6) + ''.join(T(x - 12, y + 44 + i * 30, n, 13, 'start', w=600) for i, n in enumerate(['مضاعفة', 'تصدير', 'حذف']))
        target = 'مضاعفة' if 'مضاعفة' in t else 'حذف'
        i = ['مضاعفة', 'تصدير', 'حذف'].index(target)
        extra += hl(*p['كائن'], 8) + m + hl(x - 106, y + 24 + i * 30, 102, 28, 4)
    if 'منطقة البرمجة' in t and not blocks: extra += hl(196, 68, 232, 316, 4)
    if 'المنصة' in t or 'المسرح' in t: extra += hl(*p['منصة'], 4)
    if 'لوحة اللبنات' in t: extra += hl(430, 68, 160, 316, 4)
    if 'شريط الأدوات' in t: extra += hl(4, 4, 632, 34, 8)
    if 'scratch.mit.edu' in t or 'إنشاء حساب' in t or 'تسجيل الدخول' in t:
        from w11 import browser
        pg = R(11, 85, 618, 298, '#fff', rx=0) + R(11, 85, 618, 44, '#855cd6', rx=0) + T(600, 114, 'سكراتش', 18, 'start', w=800, fill='#fff')
        pg += R(470, 94, 70, 26, '#fff', rx=6) + T(505, 112, 'إنشاء حساب', 11, 'middle', w=800, fill='#855cd6') + T(440, 112, 'تسجيل الدخول', 11, 'middle', w=700, fill='#fff')
        pg += T(320, 220, 'أنشئ قصصًا وألعابًا ورسومًا متحركة', 20, 'middle', w=800, fill='#855cd6') + R(250, 250, 140, 40, '#ff8c1a', rx=20) + T(320, 276, 'ابدأ الإنشاء', 15, 'middle', w=800, fill='#fff')
        b, bp = browser('scratch.mit.edu', page=pg, tabs_=['سكراتش'])
        x = hl(*bp['العنوان'], 13) if 'scratch.mit.edu' in t else hl(468, 92, 74, 30, 6) + click(505, 107)
        return b + x
    return s + extra
