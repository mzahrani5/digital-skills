# واجهة أوبن روبرتا لاب ومحاكاة EV3 + مشاهد الروبوت والذكاء الاصطناعي
import re, sys, math
sys.path.insert(0, '/home/claude/work')
from w11 import R, T, hl, click, ptr, HL, INK, MUTE, browser, desktop, window, word, doc_page, keys
CATS = [('Action', '#f29400'), ('Sensors', '#ffcc00'), ('Control', '#33b8ca'), ('Logic', '#3a7fd8'), ('Math', '#6c6cd8'), ('Text', '#9a6ad0'), ('Colours', '#d84a4a'), ('Variables', '#7ab42c')]
BCAT = {'drive': 'Action', 'steer': 'Action', 'turn': 'Action', 'stop': 'Action', 'show text': 'Action', 'clear display': 'Action', 'play frequency': 'Action', 'colour': 'Action',
        'repeat indefinitely': 'Control', 'repeat': 'Control', 'wait until': 'Control', 'wait ms': 'Control', 'if do else': 'Control', 'if do': 'Control',
        'distance cm ultrasonic': 'Sensors', 'colour sensor': 'Sensors', 'comparison': 'Logic'}
LABEL = {'drive': 'drive forward speed % 30 distance cm 20', 'steer': 'steer forward speed left 50 right 50 distance cm 80', 'turn': 'turn right speed % 30 degree 90',
         'stop': 'stop', 'show text': 'show text "Hallo" col 0 row 0', 'clear display': 'clear display', 'play frequency': 'play frequency Hz 300 duration ms 100',
         'colour': 'turn LED on colour green', 'repeat indefinitely': 'repeat indefinitely', 'repeat': 'repeat 3 times', 'wait until': 'wait until', 'wait ms': 'wait ms 2000',
         'if do else': 'if  do  else', 'if do': 'if  do', 'distance cm ultrasonic': 'get distance cm ultrasonic sensor', 'colour sensor': 'get colour colour sensor', 'comparison': '( ) = ( )'}
COL = dict(CATS)

def blk(x, y, text, cat, w=230):
    return R(x, y, w, 26, COL[cat], '#00000040', 1, 4) + T(x + 8, y + 18, text, 11.5, 'start', rtl=False, w=700, fill='#fff')

def find_blocks(t):
    tl = t.lower(); out = []
    for k in sorted(BCAT, key=len, reverse=True):
        if k in tl and not any(k in o for o in out): out.append(k)
    if 'المسافة' in t and 'مستشعر' in t and 'distance cm ultrasonic' not in out: out.append('distance cm ultrasonic')
    if 'مستشعر الألوان' in t and 'colour sensor' not in out: out.append('colour sensor')
    return [o for o in out if o != 'colour' or 'led' in tl or 'ضوء' in t]

def program(blocks, x=196, y=78, hl_last=False):
    s = R(x, y, 250, 30, '#c9c9c9', rx=6) + T(x + 10, y + 20, 'Program START', 12, 'start', rtl=False, w=800, fill='#333')
    yy = y + 34; inner = False
    for i, b in enumerate(blocks):
        c = BCAT.get(b, 'Action'); lab = LABEL.get(b, b)
        ix = x + (18 if inner else 0)
        s += blk(ix, yy, lab, c, 250 - (18 if inner else 0))
        if hl_last and i == len(blocks) - 1: s += hl(ix, yy, 250 - (18 if inner else 0), 26, 5)
        if b in ('repeat', 'repeat indefinitely', 'if do', 'if do else', 'wait until'): inner = b != 'wait until'
        yy += 30
    return s

def lab_editor(blocks=(), cat=None, hl_last=False, extra='', sim_btn=False, menu=None):
    s = R(4, 4, 632, 384, '#fff', '#c9c9c9', 1.5, 12) + R(4, 4, 632, 36, '#2c4e63', rx=12) + R(4, 26, 632, 14, '#2c4e63', rx=0)
    s += T(20, 27, 'Open Roberta Lab · EV3', 13, 'start', rtl=False, w=800, fill='#fff')
    for i, n in enumerate(['edit', 'robot', 'help', '👤']): s += T(420 + i * 52, 27, n, 12, 'start', rtl=False, w=700, fill='#fff')
    pos = {'edit': (414, 10, 44, 24), 'user': (570, 10, 30, 24)}
    s += R(4, 40, 180, 348, '#f2f2f2', rx=0)
    for i, (n, c) in enumerate(CATS):
        y = 56 + i * 34
        on = n == cat
        s += R(12, y, 164, 28, c if on else '#fff', c, 1.5, 5) + T(24, y + 19, n, 13, 'start', rtl=False, w=800, fill='#fff' if on else c)
        pos['cat:' + n] = (12, y, 164, 28)
    s += R(184, 40, 452, 348, '#fbfbfb', rx=0) + program(list(blocks), hl_last=hl_last)
    s += R(586, 330, 42, 42, '#2c4e63', rx=21) + T(607, 357, 'SIM', 11, 'middle', rtl=False, w=800, fill='#fff')
    s += R(586, 282, 42, 42, '#4caf50', rx=21) + T(607, 309, '▶', 16, 'middle', rtl=False, fill='#fff')
    pos['SIM'] = (586, 330, 42, 42); pos['run'] = (586, 282, 42, 42)
    if menu: s += menu
    return s + extra, pos

def sim(trail=None, robot=(150, 300, 0), obstacles=(), areas=(), lines=(), toolbar_hl=None, ev3=None):
    s = R(4, 4, 632, 384, '#fff', '#c9c9c9', 1.5, 12) + R(4, 4, 632, 36, '#2c4e63', rx=12) + R(4, 26, 632, 14, '#2c4e63', rx=0) + T(20, 27, 'Simulation · EV3', 13, 'start', rtl=False, w=800, fill='#fff')
    s += R(14, 48, 470, 330, '#f7f7f2', '#ccc', 1, 4)
    for a in areas: s += a
    for o in obstacles: s += o
    for l in lines: s += l
    if trail: s += f'<path d="{trail}" fill="none" stroke="#e2574c" stroke-width="3"/>'
    x, y, r = robot
    s += f'<g transform="translate({x},{y}) rotate({r})"><rect x="-18" y="-14" width="36" height="28" rx="5" fill="#ddd" stroke="#333" stroke-width="2"/><rect x="-22" y="-16" width="8" height="32" rx="2" fill="#333"/><rect x="14" y="-16" width="8" height="32" rx="2" fill="#333"/><path d="M0 -14 l6 -8 h-12 z" fill="#e2574c"/></g>'
    tools = [('start', '▶'), ('stop', '■'), ('reset', '⟲'), ('scene', '🖼'), ('trail', '✎'), ('obstacle', '▲'), ('area', '▦'), ('color', '🎨'), ('delete', '🗑'), ('debug', '🐞')]
    pos = {}
    for i, (n, g) in enumerate(tools):
        y = 52 + (i % 5) * 64; x = 506 + (i // 5) * 62
        s += R(x, y, 52, 52, '#2c4e63' if n == 'start' else '#eef2f4', '#9aa', 1, 8) + T(x + 26, y + 32, g, 16, 'middle', rtl=False, fill='#fff' if n == 'start' else '#333', w=700) + T(x + 26, y + 62, n, 8, 'middle', rtl=False, fill=MUTE)
        pos[n] = (x, y, 52, 52)
    if ev3: s += R(30, 60, 160, 90, '#cfd8c8', '#333', 2, 6) + T(110, 100, ev3, 12, 'middle', rtl=False, w=800) + T(110, 120, '(EV3)', 10, 'middle', rtl=False, fill=MUTE)
    if toolbar_hl:
        for n in toolbar_hl: s += hl(*pos[n], 8)
    return s, pos

def poly(n, side=90, cx=250, cy=230, start=0):
    pts = []; x, y = cx - side / 2, cy + side / 2; a = start
    for i in range(n + 1):
        pts.append((x, y)); x += side * math.cos(math.radians(a)); y -= side * math.sin(math.radians(a)); a += 360 / n
    return 'M' + ' L'.join(f'{px:.0f} {py:.0f}' for px, py in pts)

def robot_pic(label=''):
    s = R(4, 4, 632, 384, '#f3f8fc', rx=12)
    s += '<g transform="translate(320,190)"><rect x="-70" y="-60" width="140" height="100" rx="18" fill="#2a86c9" stroke="#123" stroke-width="3"/><rect x="-50" y="-44" width="100" height="56" rx="12" fill="#12343f"/><circle cx="-22" cy="-16" r="10" fill="#7ff0c0"/><circle cx="22" cy="-16" r="10" fill="#7ff0c0"/><line x1="0" y1="-60" x2="0" y2="-84" stroke="#333" stroke-width="4"/><circle cx="0" cy="-90" r="9" fill="#f5b400"/><rect x="-90" y="-30" width="20" height="50" rx="8" fill="#f5b400"/><rect x="70" y="-30" width="20" height="50" rx="8" fill="#f5b400"/><rect x="-60" y="44" width="120" height="30" rx="8" fill="#555"/><circle cx="-40" cy="80" r="16" fill="#333"/><circle cx="40" cy="80" r="16" fill="#333"/></g>'
    return s + (T(320, 360, label, 18, 'middle', w=800) if label else '')

def card_grid(items):
    s = R(4, 4, 632, 384, '#f3f8fc', rx=12)
    n = len(items)
    for i, (g, t) in enumerate(items):
        c = i % 3; r = i // 3
        x = 430 - c * 200; y = 40 + r * 170
        s += R(x, y, 180, 150, '#fff', '#2a86c9', 2, 14) + T(x + 90, y + 72, g, 44, 'middle', rtl=False) + T(x + 90, y + 122, t, 14, 'middle', w=800)
    return s

def auto(text, detail, ctx):
    t = text + ' ' + detail; tl = t.lower()
    bs = find_blocks(t)
    for b in bs:
        if b not in ctx['prog']: ctx['prog'].append(b)
    prog = ctx['prog'][-9:]
    # مفاهيم
    if any(k in t for k in ['آلة صنعها', 'آلة تجمع', 'أشكاله متنوعة', 'تعتمد في حركتها']) and not bs: return robot_pic()
    if 'وحدة التحكم' in t or 'محركان' in t or 'مستشعرات:' in t: return card_grid([('🧠', 'وحدة التحكم'), ('⚙️', 'المحركات'), ('📡', 'الموجات فوق الصوتية'), ('🎨', 'مستشعر الألوان'), ('🧭', 'الجيروسكوب'), ('👆', 'مستشعر اللمس')])
    if 'المصانع' in t or 'المستشفيات' in t or 'البناء' in t: return card_grid([('🏭', 'المصانع'), ('🏥', 'المستشفيات'), ('🏗️', 'البناء')])
    if 'إيجابيات' in t: return card_grid([('🎯', 'دقيقة'), ('⚡', 'سريعة'), ('💪', 'لا تتعب')])
    if 'سلبيات' in t: return card_grid([('🔋', 'تحتاج طاقة'), ('💰', 'تكلفة عالية'), ('🔧', 'الإصلاح يطول')])
    if 'الأبواب الأوتوماتيكية' in t: return card_grid([('🚪', 'الأبواب الأوتوماتيكية'), ('🥤', 'آلات البيع'), ('🛗', 'المصاعد')])
    if 'يستشعر البيئة' in t: return card_grid([('📡', 'يستشعر'), ('🧠', 'يعالج'), ('🦾', 'ينفذ')])
    if 'إبداعي' in t: return card_grid([('🎨', 'الفن'), ('💡', 'الابتكار'), ('🤝', 'التعاون')])
    if 'ذاتية القيادة' in t: return card_grid([('🚗', 'سيارة ذاتية القيادة'), ('📡', 'مستشعرات'), ('🛑', 'قرار آمن')])
    # تسجيل الدخول والحفظ
    if 'login' in tl or 'register' in tl or 'حساب جديد' in t or ('new' in tl and 'حساب' in t) or 'كلمة المرور' in t:
        s, p = lab_editor(prog)
        d = R(170, 90, 300, 220, '#fff', '#2c4e63', 2, 10) + T(320, 120, 'Login / Register', 15, 'middle', rtl=False, w=800)
        for i, f in enumerate(['user name', 'password', 'repeat password']): d += R(200, 140 + i * 44, 240, 30, '#fff', '#999', 1, 4) + T(210, 160 + i * 44, f, 12, 'start', rtl=False, fill=MUTE)
        d += R(250, 274, 140, 28, '#2c4e63', rx=6) + T(320, 293, 'Register now', 12, 'middle', rtl=False, w=800, fill='#fff')
        return s + hl(*p['user'], 6) + d + (hl(250, 274, 140, 28, 6) if 'register' in tl else '')
    if 'save' in tl or 'my programs' in tl or 'احفظ' in t and 'مقطع' in t:
        items = ['new', 'save', 'save as', 'my programs', 'share']
        m = R(400, 36, 150, 34 * len(items) + 6, '#fff', '#2c4e63', 1.5, 6) + ''.join(T(414, 60 + i * 34, n, 13, 'start', rtl=False, w=700) for i, n in enumerate(items))
        tgt = 'save as' if 'save as' in tl else 'my programs' if 'my programs' in tl else 'save'
        s, p = lab_editor(prog, menu=m)
        return s + hl(*p['edit'], 6) + hl(404, 40 + items.index(tgt) * 34, 142, 30, 5)
    # المحاكاة
    simmode = any(k in tl for k in ['sim', 'trail', 'reset', 'start']) or any(k in t for k in ['المحاكاة', 'المشهد', 'عائق', 'مساحة', 'الخريطة', 'المسار', 'يرسم', 'شاشة ev3', 'نقطة البداية', 'شغّل البرنامج', 'المربع الأخضر', 'مستطيلات', 'الخطوط الحمراء', 'التقاطع'])
    if simmode and not ('اسحب' in t or 'أضف لبنة' in t or 'اضبط' in t):
        tb = []
        for k, n in [('بدء المحاكاة', 'start'), ('start', 'start'), ('reset', 'reset'), ('استعد', 'reset'), ('trail', 'trail'), ('المشهد', 'scene'), ('المظهر', 'scene'), ('عائق', 'obstacle'), ('مساحة', 'area'), ('منتقي', 'color'), ('لون', 'color'), ('سلة', 'delete'), ('حذف', 'delete'), ('debug', 'debug'), ('step', 'debug')]:
            if k in tl and n not in tb: tb.append(n)
        trail = None
        if 'مثلث' in t: trail = poly(3)
        elif 'مستطيل' in t and 'رمادي' not in t: trail = 'M150 300 L370 300 L370 190 L150 190 Z'
        elif 'سداسي' in t or 'مكعب' in t: trail = poly(6, 70)
        elif 'معين' in t: trail = 'M200 280 L290 280 L335 200 L245 200 Z'
        elif 'مربع' in t: trail = poly(4)
        elif 'دائرة' in t: trail = 'M250 300 a70 70 0 1 1 0.1 0'
        elif 'خط' in t or 'start' in tl or 'بدء' in t: trail = 'M150 300 L380 300'
        areas = []; obst = []; lines = []
        if any(k in t for k in ['طرق', 'رمادي', 'خريطة', 'الخريطة', 'الطريق']):
            areas += [R(20, 150, 458, 40, '#9e9e9e', rx=0), R(20, 270, 458, 40, '#9e9e9e', rx=0), R(140, 54, 40, 318, '#9e9e9e', rx=0), R(320, 54, 40, 318, '#9e9e9e', rx=0)]
        if 'أخضر' in t or 'الوقوف' in t: areas.append(R(30, 320, 50, 50, '#4caf50', rx=0))
        if 'أحمر' in t or 'الحمراء' in t: lines += [R(180, 150, 8, 40, '#e53935', rx=0), R(320, 196, 40, 8, '#e53935', rx=0)]
        if 'عائق' in t or 'منزل' in t or 'الجدار' in t: obst += [R(400, 200, 60, 60, '#ff9800' if 'برتقالي' in t else '#2a86c9', '#333', 1.5, 2), '<path d="M395 200 L430 165 L465 200 Z" fill="#c0392b"/>' if 'منزل' in t else '']
        if 'الأزرق والأصفر' in t: areas += [R(220, 280, 40, 40, '#2196f3', rx=0), R(270, 280, 40, 40, '#ffeb3b', rx=0), R(320, 280, 40, 40, '#4caf50', rx=0), R(370, 280, 40, 40, '#e53935', rx=0)]
        ev3 = 'Hallo' if 'رسالة' in t or 'شاشة' in t or 'show text' in tl else None
        s, p = sim(trail, obstacles=obst, areas=areas, lines=lines, toolbar_hl=tb or ['start'], ev3=ev3)
        return s
    cat = None
    for n, _ in CATS:
        if n.lower() in tl: cat = n
    if not cat and bs: cat = BCAT.get(bs[0])
    s, p = lab_editor(prog, cat=cat, hl_last=bool(bs))
    if cat: s += hl(*p['cat:' + cat], 6)
    if 'sim' in tl: s += hl(*p['SIM'], 21) + click(607, 351)
    return s

# ---- الذكاء الاصطناعي
def ai_auto(text, detail, ctx):
    t = text + ' ' + detail; tl = t.lower()
    if 'قصاصة' in t or 'صورة لما نراه' in t or 'المقص' in t:
        d, p = desktop()
        return d + R(120, 80, 300, 180, '#00000044', rx=0) + f'<rect x="120" y="80" width="300" height="180" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="6 4"/>' + R(220, 14, 200, 40, '#fff', '#999', 1, 8) + T(320, 40, '✂️ أداة القصاصة', 14, 'middle', w=800) + hl(220, 14, 200, 40, 8)
    if 'تستخرج النص' in t or 'تتعرف الأداة' in t or 'قديمًا' in t:
        d, p = desktop()
        img = R(60, 60, 260, 160, '#fff', '#999', 1, 6) + T(300, 110, 'الذكاء الاصطناعي', 18, 'start', w=800) + T(300, 140, 'تقنية تجعل الآلات ذكية', 14, 'start')
        return d + img + R(340, 60, 200, 40, '#0f6cbd', rx=8) + T(440, 86, '📝 نسخ كل النص', 14, 'middle', w=800, fill='#fff') + hl(340, 60, 200, 40, 8)
    if 'وورد' in t or 'word' in tl:
        s, p = word(); return s + doc_page(['الذكاء الاصطناعي', 'تقنية تجعل الآلات ذكية']) + keys(60, 330, ['Ctrl', 'V'])
    if 'clipchamp' in tl or 'كليبشامب' in t or 'فيديو' in t or 'نسبة العرض' in t or 'تصدير' in t or 'نمط الفيديو' in t or 'مسار الخلفية' in t:
        pg = R(11, 85, 618, 298, '#fff', rx=0) + T(600, 120, 'إنشاء فيديو بواسطة الذكاء الاصطناعي', 18, 'start', w=800)
        steps = ['العنوان والوسائط', 'النمط', 'الأبعاد', 'الطول', 'الموسيقى والخطوط', 'تصدير']
        for i, n in enumerate(steps): pg += R(470 - (i % 3) * 170, 150 + (i // 3) * 100, 150, 80, '#f3f0ff', '#7a5bd1', 1.5, 10) + T(545 - (i % 3) * 170, 196 + (i // 3) * 100, n, 14, 'middle', w=700)
        b, bp = browser('app.clipchamp.com', page=pg, tabs_=['Clipchamp'])
        k = next((i for i, n in enumerate(['عنوان', 'نمط', 'نسبة', 'الطول', 'مسار', 'تصدير']) if n in t), 0)
        return b + hl(470 - (k % 3) * 170, 150 + (k // 3) * 100, 150, 80, 10)
    if 'bing' in tl or 'create' in tl or 'وصفًا للصورة' in t:
        pg = R(11, 85, 618, 298, '#fff', rx=0) + R(60, 130, 420, 40, '#fff', '#999', 1.5, 20) + T(460, 156, 'صقر يطير فوق كثبان رملية عند الغروب', 14, 'start') + R(490, 130, 100, 40, '#0f6cbd', rx=20) + T(540, 156, 'Create', 14, 'middle', rtl=False, w=800, fill='#fff')
        pg += R(60, 200, 160, 160, '#f6c177', rx=8) + R(240, 200, 160, 160, '#e8a15c', rx=8) + T(140, 290, '🦅', 50, 'middle', rtl=False) + T(320, 290, '🏜️', 50, 'middle', rtl=False)
        b, bp = browser('bing.com/images/create', page=pg, tabs_=['Image Creator'])
        return b + (hl(490, 130, 100, 40, 20) if 'create' in tl else hl(60, 130, 420, 40, 20))
    if 'الواقع المعزز' in t or 'غرفتك' in t or 'مولدة حاسوبيًا' in t: return card_grid([('📱', 'كاميرا الهاتف'), ('🐪', 'جمل افتراضي في الغرفة'), ('😊', 'يتفاعل مع مشاعرك')])
    if 'نظارات' in t or 'عالم آخر' in t or 'يولّده الحاسب' in t: return card_grid([('🥽', 'نظارة الواقع الافتراضي'), ('🌌', 'عالم من صنع الحاسب')])
    if 'خاطئة' in t or 'تحقق' in t or 'التزييف' in t or 'ليس مثاليًا' in t: return card_grid([('⚠️', 'قد يخطئ'), ('📚', 'تحقق من الكتب'), ('👨‍🏫', 'اسأل المعلم')])
    if 'الخصوصية' in t: return card_grid([('🔒', 'معلوماتي سرية'), ('✅', 'منصة آمنة'), ('👨‍👩‍👦', 'بإذن والديّ')])
    if 'الأطباء' in t or 'مهنة' in t or 'وظائف' in t: return card_grid([('🩺', 'الطب'), ('🔬', 'العلوم'), ('🎨', 'الفن'), ('👨‍🏫', 'التعليم')])
    return card_grid([('🧠', 'يتعلم'), ('🧩', 'يحل المشكلات'), ('💬', 'يحاور'), ('👁️', 'رؤية الحاسب'), ('🗣️', 'معالجة اللغة'), ('🤖', 'الروبوتات')])
