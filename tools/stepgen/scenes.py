from w11 import *

def C(p, k): x, y, w, h = p[k]; return x + w / 2, y + h / 2
def H(p, k, rx=8): return hl(*p[k], rx=rx)
def ck(p, k, dx=0, dy=0): x, y = C(p, k); return click(x + dx, y + dy)

DOC = ['مدينتي الرياض', 'الرياض عاصمة المملكة العربية السعودية،', 'وفيها حدائق جميلة ومتاحف كثيرة.']

# ======================= سطح المكتب =======================
def d_word_icon():
    s, p = desktop(); m, mp = start_menu('Word'); return s + m + H(p, 'بدء') + ck(mp, 'Word')

def d_file_save():
    s, p = word('ملف', ribbon=[]);
    back = R(10, 40, 160, 344, '#185abd', rx=0)
    items = ['الصفحة الرئيسية', 'جديد', 'فتح', 'حفظ', 'حفظ باسم', 'طباعة']
    for i, n in enumerate(items): back += T(156, 80 + i * 40, n, 14, 'start', w=700 if n == 'حفظ' else 500, fill='#fff')
    back += hl(18, 80 + 3 * 40 - 22, 146, 32)
    return s + back + R(170, 40, 460, 344, '#fff', rx=0) + T(600, 84, 'حفظ', 22, 'start', w=700)

def d_save_dialog():
    s, p = word()
    s += doc_page(['واجبي'], caret=None)
    body = R(170, 158, 300, 28, '#fff', '#bbb', 1, 4) + T(460, 177, 'واجبي', 13, 'start', w=600) + T(520, 177, 'اسم الملف:', 12, 'middle', w=600)
    body += T(520, 214, 'الموقع:', 12, 'middle', w=600) + T(460, 214, '📁 المستندات', 13, 'start')
    d, dp = dialog(130, 120, 440, 170, 'حفظ باسم', body, ('حفظ', 'إلغاء'))
    return s + d + H(dp, 'حفظ') + ck(dp, 'حفظ')

def d_dblclick():
    s, p = desktop(); e, ep = explorer(sel='واجبي'); return s + e + ck(ep, 'واجبي') + T(ep['واجبي'][0] + 38, ep['واجبي'][1] - 8, 'نقرتان', 12, 'middle', w=700, fill=HL)

def d_delete():
    s, p = desktop(); e, ep = explorer(sel='رحلة'); x, y, w, h = ep['رحلة']
    m, mp = menu(x + 50, y + 20, ['فتح', 'نسخ', 'قص', '-', 'إعادة تسمية', 'حذف', 'خصائص'], 130, 'حذف')
    return s + e + m + ptr(*C(mp, 'حذف'))

def d_folder_concept():
    s, p = desktop()
    e, ep = explorer('العلوم', items=[('📄', 'تجربة الماء'), ('🖼️', 'النبات'), ('📊', 'العرض')])
    return s + e + hl(70, 100, 360, 110)

def d_new_folder():
    s, p = desktop(); e, ep = explorer(items=[('📁', 'العلوم'), ('📄', 'واجبي')])
    m, mp = menu(150, 120, ['عرض', 'فرز حسب', '-', 'لصق', 'جديد ›', '-', 'خصائص'], 120, 'جديد ›')
    m2, mp2 = menu(30, 120 + 4 * 30, ['مجلد', 'اختصار', 'مستند نصي'], 110, 'مجلد')
    return s + e + m + m2 + ptr(*C(mp2, 'مجلد'))

def d_rename():
    s, p = desktop(); e, ep = explorer(items=[('📁', 'العلوم'), ('📄', 'واجبي'), ('📁', 'الرياضيات')], rename='الرياضيات')
    return s + e + H(ep, 'الرياضيات')

def d_select_cut():
    s, p = desktop(); e, ep = explorer(sel='العلوم'); return s + e + ck(ep, 'العلوم', 0, -6) + keys(40, 300, ['Ctrl', 'X'])

def d_paste():
    s, p = desktop(); e, ep = explorer('سطح المكتب', items=[('📁', 'مواد الفصل'), ('📁', 'العلوم')], sel='العلوم')
    return s + e + keys(40, 300, ['Ctrl', 'V'])

def d_start_app():
    s, p = desktop(); m, mp = start_menu('PowerPoint'); return s + m + H(p, 'بدء')

def d_help():
    s, p = desktop(); m, mp = start_menu(search='كيف أغيّر الخلفية؟')
    return s + m + hl(168, 82, 304, 34, 16) + H(p, 'بدء')

def d_close():
    s = window('Word · مستند ١', APP['word'])
    t, tp = tabs('word', 'الشريط الرئيسي'); b, bp = btnrow(word_home())
    s += t + b + R(10, 146, 620, 238, '#eef1f4', rx=0) + doc_page(DOC)
    s += R(70, 10, 26, 20, '#c42b1c', rx=0) + f'<path d="M76 15 l10 10 m0 -10 l-10 10" stroke="#fff" stroke-width="1.6"/>'
    return s + hl(68, 8, 30, 24, 4) + click(82, 22)

def d_clock():
    s, p = desktop(); return s + H(p, 'الوقت') + ck(p, 'الوقت')

def d_clock_menu():
    s, p = desktop(); m, mp = menu(20, 248, ['ضبط التاريخ والوقت', 'إعدادات الإشعارات'], 170, 'ضبط التاريخ والوقت')
    return s + m + ptr(*C(mp, 'ضبط التاريخ والوقت'))

def d_calendar():
    s, p = desktop()
    cal = R(14, 100, 236, 238, '#f9f9fb', '#d5d9de', 1.2, 10) + T(236, 128, 'جمادى الآخرة ١٤٤٨', 13, 'start', w=700)
    days = ['ح', 'ن', 'ث', 'ر', 'خ', 'ج', 'س']
    for i, d in enumerate(days): cal += T(224 - i * 31, 154, d, 11, 'middle', w=700, fill=MUTE)
    for n in range(1, 31):
        i = (n + 2) % 7; r = (n + 2) // 7
        x = 224 - i * 31; y = 180 + r * 30
        if n == 26: cal += f'<circle cx="{x}" cy="{y-4}" r="12" fill="#0f6cbd"/>'
        cal += T(x, y, str(n), 12, 'middle', rtl=False, w=600, fill='#fff' if n == 26 else INK)
    return s + cal + hl(206, 160 + 4 * 30 + 0, 36, 28) if False else s + cal + H(p, 'الوقت')

def s_display_nav():
    s, p = settings('النظام', T(450, 70, 'النظام', 22, 'start', w=700))
    rows = ''; y = 92
    for t, ic in [('العرض', '🖥️'), ('الصوت', '🔊'), ('الإشعارات', '🔔'), ('الطاقة', '🔋')]:
        r, rp = settings_row(y, t, icon=ic)
        rows += r
        if t == 'العرض': rp_disp = rp
        y += 54
    return s + rows + H(p, 'النظام') + hl(*rp_disp) + click(rp_disp[0] + 300, rp_disp[1] + 24)

def s_resolution(open_=False):
    s, p = settings('النظام', T(450, 70, 'النظام › العرض', 20, 'start', w=700))
    s += R(140, 88, 200, 110, '#dbe7f6', '#9ab', 1, 6) + R(150, 98, 180, 90, '#5d9de0', rx=3) + T(240, 150, '1', 30, 'middle', rtl=False, w=700, fill='#fff')
    r, rp = settings_row(214, 'دقة الشاشة', '1920 × 1080 (موصى بها)' if False else '1920 × 1080', sub='تقاس بالبكسل')
    s += r
    if not open_:
        s += hl(*rp)
        # تكبير البكسلات
        s += '<g>' + ''.join(R(372 + i * 9, 106 + j * 9, 8, 8, ['#5d9de0', '#7fb2ee', '#3f7fcf'][(i + j) % 3], rx=0) for i in range(8) for j in range(8)) + '</g>'
        s += T(408, 196, 'بكسل = نقطة صغيرة', 11, 'middle', w=700, fill=HL)
        return s
    m = R(36, 250, 200, 128, '#fbfbfb', '#d5d9de', 1.2, 8)
    for i, v in enumerate(['1920 × 1080', '1680 × 1050', '1280 × 720', '800 × 600']):
        m += T(50, 274 + i * 30, v, 13, 'start', rtl=False, w=700 if i == 0 else 500)
        if i == 0: m += T(222, 274, 'موصى بها', 11, 'start', w=700, fill='#0f6cbd')
    return s + m + hl(40, 256, 192, 26) + ptr(120, 270)

def s_personal(which):
    if which == 'nav':
        s, p = settings('التخصيص', T(450, 70, 'التخصيص', 22, 'start', w=700))
        rows = ''; y = 92
        for t, ic in [('الخلفية', '🖼️'), ('السمات', '🎨'), ('الألوان', '🌈'), ('شاشة القفل', '🔒')]:
            r, rp = settings_row(y, t, icon=ic); rows += r; y += 54
        return s + rows + H(p, 'التخصيص') + ck(p, 'التخصيص')
    if which == 'bg':
        s, p = settings('التخصيص', T(450, 70, 'التخصيص › الخلفية', 20, 'start', w=700))
        cols = [('#7fb2ee', '#2f6fd0'), ('#f6c177', '#d9603b'), ('#a6e3b8', '#2e9c5f'), ('#cdb4f5', '#7a5bd1')]
        g = ''
        for i, (a, b) in enumerate(cols):
            x = 380 - i * 100
            g += f'<defs><linearGradient id="bg{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>' + R(x, 110, 86, 60, f'url(#bg{i})', rx=6)
        s += g + hl(180, 110, 86, 60) + click(223, 140)
        s += R(140, 200, 330, 90, '#fff', '#e5e5e5', 1, 6) + T(450, 226, 'السمات', 13, 'start', w=700)
        for i, c in enumerate(['#1f3b57', '#f3f3f3', '#2e9c5f']): s += R(380 - i * 70, 240, 56, 38, c, '#bbb', 1, 5)
        return s
    s, p = settings('النظام', T(450, 70, 'النظام › الصوت', 20, 'start', w=700))
    r, rp = settings_row(96, 'مستوى الصوت', icon='🔊'); s += r
    s += R(40, 156, 380, 6, '#ddd', rx=3) + R(190, 156, 230, 6, '#0f6cbd', rx=3) + f'<circle cx="190" cy="159" r="10" fill="#fff" stroke="#0f6cbd" stroke-width="3"/>'
    s += T(30, 164, '65', 13, 'middle', rtl=False, w=700) + hl(30, 140, 400, 38) + click(190, 159)
    r, rp = settings_row(200, 'الأصوات', icon='🎵', sub='أصوات النظام والتنبيهات'); s += r
    return s

# ======================= Word =======================
def w_blank():
    s = window('Word', APP['word']) + R(10, 30, 120, 354, '#185abd', rx=0)
    for i, n in enumerate(['الرئيسية', 'جديد', 'فتح']): s = s.replace('', '', 0)
    s = window('Word', APP['word']) + R(510, 30, 120, 354, '#185abd', rx=0)
    for i, n in enumerate(['🏠 الرئيسية', '📄 جديد', '📂 فتح']): s += T(616, 70 + i * 40, n, 14, 'start', w=600, fill='#fff')
    s += T(490, 70, 'صباح الخير', 22, 'start', w=700)
    for i, n in enumerate(['مستند فارغ', 'رسالة', 'سيرة ذاتية']):
        x = 420 - i * 140
        s += R(x, 96, 100, 128, '#fff', '#c9c9c9', 1.2, 4)
        if i: s += R(x + 14, 116, 72, 6, '#bbb', rx=2) + R(x + 14, 132, 60, 4, '#ddd', rx=2) + R(x + 14, 142, 66, 4, '#ddd', rx=2)
        s += T(x + 50, 244, n, 13, 'middle', w=600)
    return s + hl(420, 96, 100, 156) + click(470, 160)

def w_caret():
    s, p = word(); return s + doc_page([''], caret=(466, 182)) + T(320, 250, '← مكان الكتابة', 14, 'middle', w=700, fill=HL) if False else s + doc_page([''], caret=(466, 182)) + hl(452, 160, 28, 30) + T(330, 180, 'المؤشر الوامض ←', 14, 'middle', w=800, fill=HL)

def kb_mini(y=232, on=(), arabic=True, nl=False):
    "لوحة مفاتيح مصغرة أسفل الشاشة"
    s = R(40, y, 560, 150, '#3a4a56', rx=12)
    rows = [list('`1234567890-=') + ['Backspace'], ['Tab'] + list('QWERTYUIOP[]') , ['Caps'] + list("ASDFGHJKL;'") + ['Enter'], ['Shift'] + list('ZXCVBNM,./') + ['Shift'], ['Ctrl', 'Alt', 'Space', 'Alt', 'Ctrl']]
    ws = {'Backspace': 2, 'Tab': 1.5, 'Caps': 1.75, 'Enter': 2.25, 'Shift': 2.4, 'Ctrl': 1.4, 'Alt': 1.4, 'Space': 6.5}
    ar = dict(zip("QWERTYUIOP[]ASDFGHJKL;'ZXCVBNM,./", list('ضصثقفغعهخحجدشسيبلاتنمكطئءؤر') + ['لا'] + list('ىةوزظ')))
    u = 27.5
    for r, row in enumerate(rows):
        x = 50
        for k in row:
            w = ws.get(k, 1) * u
            if r == 4 and k == 'Ctrl' and x > 300: pass
            hot = k in on
            s += R(x + 1.5, y + 8 + r * 28, w - 3, 25, '#fff1c2' if hot else '#e9eef1', HL if hot else '#b7c3ca', 2 if hot else 1, 4)
            lab = ar.get(k, k) if arabic and len(k) == 1 and k in ar else k
            s += T(x + w / 2, y + 26 + r * 28, lab, 11 if len(lab) > 2 else 13, 'middle', rtl=False, w=700)
            x += w
    if nl is not None:
        # لوحة الأرقام
        s += R(470, y + 8, 120, 136, '#465864', rx=6)
        for i, k in enumerate(['Num', '/', '*', '7', '8', '9', '4', '5', '6', '1', '2', '3']):
            c = i % 3; r = i // 3
            hot = k in on
            s += R(476 + c * 37, y + 14 + r * 32, 33, 28, '#fff1c2' if hot else '#e9eef1', HL if hot else '#b7c3ca', 2 if hot else 1, 4) + T(492.5 + c * 37, y + 33 + r * 32, k, 11 if len(k) > 1 else 13, 'middle', rtl=False, w=700)
        if nl: s += f'<circle cx="485" cy="{y+18}" r="3.5" fill="#3ee07a"/>'
    return s

def w_numbers(stage):
    s, p = word()
    if stage == 1:
        return s + doc_page(['1234567890'], caret=(400, 182)) if False else s + R(10, 146, 620, 238, '#eef1f4', rx=0) + R(150, 152, 340, 70, '#fff', '#c6d0d6', 1.5, 4) + T(470, 190, '٠١٢٣٤٥٦٧٨٩', 18, 'start', w=600) + kb_mini(on=tuple('1234567890'), nl=False)
    if stage == 2:
        return s + R(10, 146, 620, 238, '#eef1f4', rx=0) + R(150, 152, 340, 70, '#fff', '#c6d0d6', 1.5, 4) + T(470, 190, '٧٨٩', 18, 'start', w=600) + kb_mini(on=('Num',), nl=True) + hl(474, 244, 38, 30) + T(430, 228, 'ضوء Num Lock', 12, 'middle', w=800, fill=HL)
    return s + R(10, 146, 620, 238, '#eef1f4', rx=0) + R(150, 152, 340, 76, '#fff', '#c6d0d6', 1.5, 4) + T(470, 178, '١٢٣', 16, 'start', w=600) + T(470, 206, '٤٥٦', 16, 'start', w=600) + T(380, 206, '← سطر جديد', 12, 'start', w=800, fill=HL) + kb_mini(on=('Enter',))

def langsw(a, b):
    return (R(60, 166, 34, 30, '#fff', '#999', 1.2, 5) + T(77, 187, a, 15, 'middle', rtl=False, w=800) + T(108, 188, '→', 18, 'middle', rtl=False, w=800, fill=HL)
            + R(122, 166, 34, 30, '#fff1c2', HL, 2, 5) + T(139, 187, b, 15, 'middle', rtl=False, w=800))

def w_lang(stage):
    s, p = word()
    if stage == 'ar':
        d, dp = desktop()
        bar = R(10, 346, 620, 38, '#f3f6fb', rx=0) + T(560, 371, 'ع', 15, 'middle', w=800) + T(510, 371, 'عربي', 12, 'middle', w=600)
        return s + doc_page(['مدرستي'], caret=(410, 182)) + bar + hl(540, 350, 92, 30) + T(320, 371, 'لغة الكتابة الحالية', 13, 'middle', w=700, fill=HL)
    if stage == 'type':
        return s + R(10, 146, 620, 238, '#eef1f4', rx=0) + R(150, 152, 340, 70, '#fff', '#c6d0d6', 1.5, 4) + T(470, 190, 'مدرستي جميلة', 18, 'start', w=600) + kb_mini(on=('L', ']', 'V', 'S', 'J', 'D'))
    if stage == 'enter':
        return s + R(10, 146, 620, 238, '#eef1f4', rx=0) + R(150, 152, 340, 76, '#fff', '#c6d0d6', 1.5, 4) + T(470, 178, 'مدرستي جميلة', 16, 'start', w=600) + T(470, 206, 'أحب مدرستي', 16, 'start', w=600) + kb_mini(on=('Enter', 'Space'))
    if stage == 'alt':
        return s + R(10, 146, 620, 238, '#eef1f4', rx=0) + R(150, 152, 340, 70, '#fff', '#c6d0d6', 1.5, 4) + T(470, 190, 'مدرستي', 18, 'start', w=600) + kb_mini(on=('Alt', 'Shift'), arabic=False) + langsw('ع', 'EN')
    if stage == 'en':
        return s + R(10, 146, 620, 238, '#eef1f4', rx=0) + R(150, 152, 340, 70, '#fff', '#c6d0d6', 1.5, 4) + T(170, 190, 'My school', 18, 'start', rtl=False, w=600) + kb_mini(on=tuple('MYSCHOOL'), arabic=False) + R(80, 166, 40, 30, '#fff1c2', HL, 2, 5) + T(100, 187, 'EN', 15, 'middle', rtl=False, w=800)
    return s + R(10, 146, 620, 238, '#eef1f4', rx=0) + R(150, 152, 340, 70, '#fff', '#c6d0d6', 1.5, 4) + T(470, 190, 'مدرستي', 18, 'start', w=600) + kb_mini(on=('Alt', 'Shift')) + langsw('EN', 'ع')

def w_edit_concept():
    s, p = word(); return s + doc_page(['مدينتي الرياض', 'الرياض عاصمة المملكه', 'وفيها حدائق جميلة.']) + hl(300, 204, 70, 24) + T(250, 222, 'خطأ نصلحه', 12, 'middle', w=800, fill=HL)

def w_nav_concept():
    s, p = word(); return s + doc_page(DOC, caret=(330, 222)) + keys(40, 300, ['→', '←', '↑', '↓']) + ptr(380, 260)

def w_backspace():
    s, p = word(); return s + doc_page(['مدينتي الرياضض'], caret=(358, 182)) + keys(60, 300, ['Backspace']) + T(330, 214, 'يُحذف الحرف قبل المؤشر', 13, 'middle', w=800, fill=HL)

def w_caret_place():
    s, p = word(); return s + doc_page(['مدينتي الرياض', 'الرياض عاصمة المملكه'], caret=(318, 222)) + click(322, 214)

def w_space():
    s, p = word(); return s + doc_page(['مدينتي الرياض', 'عاصمة المملكة'], caret=(380, 222)) + kb_mini(y=232, on=('Space',))

def w_arrows():
    s, p = word(); return s + doc_page(DOC, caret=(340, 222)) + keys(200, 316, ['→', '←', '↑', '↓'])

def w_mouse_place():
    s, p = word(); return s + doc_page(DOC, caret=(260, 262)) + click(262, 256)

def w_select(kind):
    s, p = word()
    if kind == 'drag':
        lines = [{'t': 'مدينتي الرياض', 'sel': True, 'b': True}, DOC[1], DOC[2]]
        return s + doc_page(lines) + ptr(342, 176) + T(300, 150 + 120, '', 1)
    if kind == 'shift':
        lines = [DOC[0], {'t': DOC[1], 'sel': True}, DOC[2]]
        return s + doc_page(lines) + keys(160, 316, ['Shift', '←'])
    lines = [{'t': L, 'sel': True} for L in DOC]
    return s + doc_page(lines) + keys(200, 316, ['Ctrl', 'A'])

def w_replace(stage):
    s, p = word()
    if stage == 1: return s + doc_page([DOC[0], {'t': 'الرياض مدينة كبيرة جدًا', 'sel': True}, DOC[2]]) + keys(60, 316, ['Delete']) + keys(200, 316, ['Backspace'])
    return s + doc_page([DOC[0], {'t': f'الرياض مدينة <tspan fill="{HL}" font-weight="800">رائعة</tspan>', 'raw': True}, DOC[2]]) + T(250, 222, '← نص جديد', 13, 'middle', w=800, fill=HL)

def w_caps(stage):
    s, p = word()
    if stage == 'shift': return s + doc_page([{'t': 'Riyadh', 'rtl': False, 'align': 'L'}]) + kb_mini(y=232, on=('Shift', 'R'), arabic=False)
    if stage == 'caps': return s + doc_page([{'t': 'RIYADH', 'rtl': False, 'align': 'L'}]) + kb_mini(y=232, on=('Caps',), arabic=False)
    P = lambda c: f'<tspan fill="{HL}" font-weight="900" font-size="20">{c}</tspan>'
    lines = [{'t': f'مدينتي الرياض{P("،")} وهي جميلة{P(".")}', 'raw': True}, {'t': f'أحب مدرستي{P("،")} وأحب معلمي{P(".")}', 'raw': True}]
    return s + doc_page(lines) + keys(60, 316, ['،']) + keys(140, 316, ['.'])

def w_fmt_select():
    s, p = word(); return s + doc_page([{'t': 'مدينتي الرياض', 'sel': True, 'size': 18}, DOC[1], DOC[2]]) + ptr(330, 178)

def w_fontgroup():
    s, p = word(); x0 = p['خط'][0]; x1 = p['لون'][0]
    return s + doc_page([{'t': 'مدينتي الرياض', 'sel': True, 'size': 18}, DOC[1], DOC[2]]) + H(p, 'الشريط الرئيسي') + hl(x1, 80, p['خط'][0] + p['خط'][2] - x1, 52) + T((x1 + x0 + 92) / 2, 142, 'مجموعة الخط', 12, 'middle', w=800, fill=HL)

def w_biu(stage):
    s, p = word()
    if stage == 1:
        lines = [{'t': 'مدينتي الرياض', 'b': True, 'size': 18}, {'t': 'عاصمة المملكة', 'i': True}, {'t': 'حدائق جميلة', 'u': True}]
        return s + doc_page(lines) + H(p, 'B') + H(p, 'I') + H(p, 'U')
    lines = [{'t': 'مدينتي الرياض', 'sel': True, 'size': 18}, DOC[1], DOC[2]]
    return s + doc_page(lines) + H(p, 'B') + ck(p, 'B') + T(p['B'][0] + 16, 142, 'مرة ثانية = إلغاء', 11, 'middle', w=800, fill=HL)

def w_font(stage):
    s, p = word()
    if stage == 1:
        x, y, w, h = p['خط']
        m, mp = menu(x + w - 160, y + 46, ['Arial', 'Tahoma', 'Times New Roman', 'Traditional Arabic'], 160, 'Tahoma')
        return s + doc_page([{'t': 'مدينتي الرياض', 'sel': True, 'size': 18, 'font': 'Tahoma'}, DOC[1], DOC[2]]) + m + ptr(*C(mp, 'Tahoma'))
    if stage == 2:
        x, y, w, h = p['لون']
        pal = R(x - 100, y + 52, 136, 66, '#fbfbfb', '#d5d9de', 1, 6)
        cols = ['#000', '#e2574c', '#f5b400', '#2e9c5f', '#0f6cbd', '#7a5bd1', '#c43e1c', '#555']
        for i, c in enumerate(cols): pal += R(x - 92 + (i % 4) * 30, y + 60 + (i // 4) * 28, 24, 22, c, rx=3)
        return s + doc_page([{'t': 'مدينتي الرياض', 'sel': True, 'size': 18, 'c': '#e2574c'}, DOC[1], DOC[2]]) + pal + H(p, 'لون') + ptr(x - 92 + 30 + 12, y + 72)
    lines = [{'t': 'مدينتي الرياض', 'b': True, 'size': 18, 'c': '#185abd'}, DOC[1], DOC[2]]
    return s + doc_page(lines) + T(560, 260, '✓', 30, 'middle', rtl=False, w=800, fill='#2e9c5f') + T(560, 290, 'لون أو لونان', 12, 'middle', w=700, fill='#2e9c5f')

def w_shortcut(k):
    s, p = word()
    if k == 'F':
        pane = R(10, 146, 140, 238, '#fff', '#d0d0d0', 1, 0) + T(140, 170, 'التنقل', 14, 'start', w=700) + R(18, 182, 124, 26, '#fff', '#0f6cbd', 1.5, 4) + T(134, 200, 'حدائق', 12, 'start', w=600) + T(140, 230, 'نتيجة واحدة', 11, 'start', fill=MUTE)
        found = {'t': 'وفيها <tspan fill="#000" style="paint-order:stroke" stroke="#ffe600" stroke-width="9" stroke-linejoin="round">حدائق</tspan> جميلة ومتاحف كثيرة.', 'raw': True}
        return s + doc_page([DOC[0], DOC[1], found]) + pane + keys(170, 330, ['Ctrl', 'F'])
    if k == 'Z':
        return s + doc_page(DOC) + keys(240, 330, ['Ctrl', 'Z']) + hl(578, 13, 20, 18, 3) + T(560, 200, '↶ تراجع', 15, 'middle', w=800, fill=HL)
    return s + doc_page(DOC) + keys(240, 330, ['Ctrl', 'S']) + hl(600, 13, 20, 18, 3)

def w_para(kind):
    s, p = word()
    if kind == 'concept':
        lines = ['مدينتي الرياض ¶', 'الرياض عاصمة المملكة ¶', 'وفيها حدائق جميلة. ¶']
        x1 = p['ضبط'][0]; x0 = p['تعداد'][0] + p['تعداد'][2]
        return s + doc_page(lines) + hl(x1, 80, x0 - x1, 52) + T((x1 + x0) / 2, 142, 'مجموعة الفقرة', 12, 'middle', w=800, fill=HL)
    if kind == 'caret': return s + doc_page(DOC, caret=(330, 222)) + click(334, 216)
    if kind == 'align':
        lines = [{'t': 'مدينتي الرياض', 'align': 'C', 'size': 18, 'b': True}, DOC[1], DOC[2]]
        return s + doc_page(lines) + H(p, 'يمين') + H(p, 'وسط') + H(p, 'يسار') + H(p, 'ضبط') + ck(p, 'وسط')
    if kind == 'border':
        lines = [DOC[0], {'t': DOC[1], 'border': '#333'}, DOC[2]]
        return s + doc_page(lines) + H(p, 'حدود') + ck(p, 'حدود')
    if kind == 'shade':
        lines = [DOC[0], {'t': DOC[1], 'bg': '#fde68a'}, DOC[2]]
        return s + doc_page(lines) + H(p, 'تظليل الفقرة') + ck(p, 'تظليل الفقرة')
    if kind == 'bullets':
        lines = [{'t': 'أماكن في مدينتي:', 'b': True}, {'t': 'الحدائق', 'bullet': True}, {'t': 'المتاحف', 'bullet': True}, {'t': 'المكتبات', 'bullet': True}]
        return s + doc_page(lines) + H(p, 'تعداد') + ck(p, 'تعداد')
    lines = [{'t': 'أماكن في مدينتي:', 'b': True}, {'t': 'الحدائق', 'bullet': True}, {'t': 'المتاحف', 'bullet': True}, {'t': 'نهاية القائمة', 'c': '#2e9c5f'}]
    return s + doc_page(lines) + keys(60, 330, ['Enter']) + T(150, 354, '× ٢', 18, 'middle', rtl=False, w=800, fill=HL)

def w_symbol(stage):
    s, p = word('إدراج')
    if stage == 1:
        x, y, w, h = p['رمز']
        m = R(x - 110, y + 54, 160, 96, '#fbfbfb', '#d5d9de', 1, 6)
        for i, g in enumerate('©®™±÷×√∞€£¥§'): m += T(x - 96 + (i % 6) * 26, y + 80 + (i // 6) * 30, g, 16, 'middle', rtl=False)
        return s + H(p, 'إدراج') + H(p, 'رمز') + m + doc_page(DOC) if False else s + doc_page(DOC) + H(p, 'إدراج') + H(p, 'رمز') + m
    body = ''
    for i, g in enumerate('©®™±÷×√∞€£¥§☺♥★☎✉✈'):
        x = 466 - (i % 9) * 34; y = 200 + (i // 9) * 36
        body += R(x - 15, y - 22, 30, 30, '#cce4ff' if g == '★' else '#fff', '#ccc', 1, 2) + T(x, y, g, 17, 'middle', rtl=False)
    d, dp = dialog(150, 140, 340, 210, 'رمز', body, ('إدراج', 'إلغاء'))
    return s + doc_page(DOC) + d + H(dp, 'إدراج') + ck(dp, 'إدراج')

# ======================= المتصفح =======================
def b_icon():
    s, p = desktop(); return s + H(p, 'المتصفح') + ck(p, 'المتصفح')

def b_type_url():
    s, p = browser('www.moe.gov.sa', page=R(11, 85, 618, 298, '#fff', rx=0) + T(320, 230, 'صفحة جديدة', 18, 'middle', fill=MUTE))
    return s + H(p, 'العنوان', 13) + keys(60, 320, ['Enter'])

def b_home(): s, p = browser(page=site_page()); return s + hl(18, 88, 604, 50)

def b_scroll(): s, p = browser(page=site_page(60)); return s + hl(614, 86, 16, 296, 6)

def b_link(): s, p = browser(page=site_page(60)); return s + hl(450, 236, 140, 26) + ptr(500, 252)

def b_back(): s, p = browser(page=site_page()); return s + H(p, 'رجوع') + H(p, 'تحديث')

def b_tools(which):
    s, p = browser(page=site_page(), tabs_=['وزارة التعليم', 'محرك البحث'])
    if which == 1: return s + H(p, 'رجوع') + H(p, 'تقدم') + H(p, 'تحديث')
    return s + H(p, 'العنوان', 13) + H(p, 'tab0') + H(p, 'tab1') + H(p, 'newtab')

def b_search(stage):
    if stage == 1:
        s, p = browser('www.google.com', page=R(11, 85, 618, 298, '#fff', rx=0) + search_page(), tabs_=['محرك البحث'])
        return s + H(p, 'العنوان', 13)
    if stage == 2:
        s, p = browser('www.google.com', page=R(11, 85, 618, 298, '#fff', rx=0) + search_page('الكواكب'), tabs_=['محرك البحث'])
        return s + hl(140, 196, 360, 40, 20)
    s, p = browser('www.google.com', page=R(11, 85, 618, 298, '#fff', rx=0) + search_page('الكواكب'), tabs_=['محرك البحث'])
    return s + hl(262, 254, 116, 32) + click(300, 270) + keys(60, 320, ['Enter'])

def b_results(stage):
    s, p = browser('www.google.com/search?q=الكواكب', page=R(11, 85, 618, 298, '#fff', rx=0) + search_page('الكواكب', True, hl_res=0 if stage == 1 else None), tabs_=['الكواكب - بحث'])
    if stage == 2: return s + hl(30, 204, 570, 62) + ptr(470, 240)
    if stage == 3: return s + H(p, 'رجوع') + ck(p, 'رجوع')
    return s

def b_source(stage):
    if stage == 1:
        s, p = browser('https://www.moe.gov.sa/ar/planets', page=site_page())
        return s + H(p, 'العنوان', 13) + R(170, 300, 300, 40, '#e6f3ee', '#2e9c5f', 1.5, 8) + T(320, 326, 'gov.sa = موقع حكومي', 15, 'middle', w=800, fill='#0f5a43')
    if stage == 2:
        s, p = browser('https://www.science-kids.edu.sa', page=R(11, 85, 618, 298, '#fff', rx=0), tabs_=['موسوعة العلوم', 'وزارة التعليم'])
        a = R(330, 110, 280, 150, '#e6f3ee', '#2e9c5f', 1.5, 8) + T(596, 140, 'موسوعة العلوم', 14, 'start', w=700) + T(596, 170, 'عدد الكواكب: ٨', 16, 'start', w=800, fill='#0f5a43')
        b = R(30, 110, 280, 150, '#e6f3ee', '#2e9c5f', 1.5, 8) + T(296, 140, 'وزارة التعليم', 14, 'start', w=700) + T(296, 170, 'عدد الكواكب: ٨', 16, 'start', w=800, fill='#0f5a43')
        return s + a + b + T(320, 300, '✓ المعلومة متطابقة في موقعين', 15, 'middle', w=800, fill='#2e9c5f') + H(p, 'tab0') + H(p, 'tab1')
    s, p = browser('https://www.science-kids.edu.sa', page=site_page())
    bub = R(160, 150, 320, 120, '#fff', '#0f6cbd', 2, 14) + T(320, 200, '👨‍🏫', 34, 'middle', rtl=False) + T(320, 244, 'هل هذا الموقع موثوق؟', 16, 'middle', w=800)
    return s + R(11, 85, 618, 298, '#00000055', rx=0) + bub

def b_copy(stage):
    if stage == 1:
        pg = R(11, 85, 618, 298, '#fff', rx=0) + T(590, 120, 'الكواكب', 20, 'start', w=800)
        pg += R(150, 138, 450, 26, '#b4d5fe', rx=0) + T(590, 157, 'في المجموعة الشمسية ثمانية كواكب تدور حول الشمس.', 14, 'start')
        pg += T(590, 190, 'أقربها إلى الشمس عطارد، وأكبرها المشتري.', 14, 'start')
        s, p = browser('https://www.moe.gov.sa/ar/planets', page=pg)
        return s + ptr(160, 154) + keys(60, 320, ['Ctrl', 'C'])
    s, p = word()
    lines = ['في المجموعة الشمسية ثمانية كواكب تدور حول الشمس.']
    if stage == 2: return s + doc_page(lines) + keys(60, 320, ['Ctrl', 'V'])
    lines += [{'t': 'المصدر: موقع وزارة التعليم', 'c': '#0f6cbd', 'b': True}]
    return s + doc_page(lines) + hl(166, 202, 308, 28)

# ======================= PowerPoint =======================
def p_title(stage):
    if stage == 1:
        s, p = ppt(nslides=1, slide=title_slide('مكان إجازتي', 'انقر لإضافة عنوان فرعي', True))
        return s + hl(80, 194, 400, 70)
    if stage == 2:
        s, p = ppt(nslides=1, slide=title_slide('مكان إجازتي', 'إعداد: الطالب أحمد', True, True))
        return s + hl(120, 278, 320, 44) + ck(p, 'slide', 0, 60)
    bad = lambda x, y, w, h: ph(x + 24, y + 12, w - 48, 34, 'مكان إجازتي', 18, True) + ''.join(R(x + 40, y + 60 + i * 13, w - 80 - (i % 3) * 30, 6, '#bbb', rx=2) for i in range(10))
    s, p = ppt(nslides=2, cur=1, slide=bad)
    return s + T(130, 360, '✗ كلام كثير', 14, 'middle', w=800, fill=HL)

def p_newslide(stage):
    ts = title_slide('مكان إجازتي', 'إعداد: الطالب أحمد', True, True)
    if stage == 1: s, p = ppt(nslides=1, slide=ts); return s + H(p, 'الشريط الرئيسي')
    if stage == 2: s, p = ppt(nslides=1, slide=ts); return s + H(p, 'شريحة جديدة') + ck(p, 'شريحة جديدة')
    s, p = ppt(nslides=2, cur=1, slide=content_slide()); return s + H(p, 'th1')

def p_layout(stage):
    if stage == 1:
        s, p = ppt(nslides=2, cur=1, slide=content_slide())
        return s + hl(64, 166, 432, 46) + hl(64, 220, 432, 140)
    s, p = ppt(nslides=2, cur=1, slide=content_slide())
    x, y, w, h = p['تخطيط']
    g = R(x - 170, y + 50, 230, 150, '#fbfbfb', '#d5d9de', 1, 8)
    for i, n in enumerate(['شريحة عنوان', 'عنوان ومحتوى', 'عنوان فقط', 'فارغة']):
        cx = x - 108 + (i % 2) * 108; cy = y + 62 + (i // 2) * 70
        g += R(cx - 46, cy, 92, 46, '#fff', '#bbb', 1, 3)
        if i in (0, 1, 2): g += R(cx - 36, cy + 6, 72, 8, '#bbb', rx=2)
        if i == 1: g += R(cx - 36, cy + 18, 72, 22, '#e5e5e5', rx=2)
        g += T(cx, cy + 60, n, 10, 'middle', w=600)
        if i == 1: g += hl(cx - 46, cy, 92, 46)
    out = s + H(p, 'تخطيط') + g
    if stage == 3: out += T(200, 360, 'نغيّره متى شئنا', 13, 'middle', w=800, fill=HL)
    return out

def theme_slide(a, b):
    return lambda x, y, w, h: R(x, y, w, h, a, rx=2) + R(x, y, 12, h, b, rx=0) + T(x + w - 30, y + 70, 'مكان إجازتي', 26, 'start', w=800, fill=b) + T(x + w - 30, y + 110, 'إعداد: الطالب أحمد', 14, 'start', fill='#555')

def p_design(stage):
    if stage == 1: s, p = ppt('تصميم', nslides=2, slide=theme_slide('#1f3b57', '#f5b400')); return s + H(p, 'تصميم') + H(p, 'سمة2')
    if stage == 2:
        s, p = ppt('تصميم', nslides=2, slide=theme_slide('#e8f4ea', '#2e9c5f')); x, y, w, h = p['المتغيرات']
        g = R(x - 140, y + 50, 190, 60, '#fbfbfb', '#d5d9de', 1, 8)
        for i, cs in enumerate([['#2e9c5f', '#a6e3b8', '#1d6b40'], ['#0f6cbd', '#9ac7f0', '#08457a'], ['#c43e1c', '#f6b6a6', '#7a2610']]):
            for j, c in enumerate(cs): g += R(x - 128 + i * 60 + j * 16, y + 66, 14, 28, c, rx=2)
        return s + H(p, 'المتغيرات') + g
    s, p = ppt('تصميم', nslides=2, slide=theme_slide('#fde8e4', '#7a5bd1'))
    return s + H(p, 'أنماط الخلفية') + ck(p, 'أنماط الخلفية')

def p_content(stage):
    lines = ['جبال خضراء', 'هواء بارد', 'شلالات جميلة']
    if stage == 1: s, p = ppt(nslides=2, cur=1, slide=content_slide('مدينة أبها', lines, True)); return s + hl(64, 222, 432, 120)
    if stage == 2:
        def sl(x, y, w, h):
            s = ph(x + 24, y + 14, w - 48, 44, 'مدينة أبها', 20, True)
            for i, L in enumerate(lines): s += T(x + w / 2, y + 98 + i * 28, L, 16, 'middle', w=600)
            return s
        s, p = ppt(nslides=2, cur=1, slide=sl); return s + H(p, 'يمين') + H(p, 'وسط') + H(p, 'يسار') + ck(p, 'وسط')
    def sl3(x, y, w, h):
        s = ph(x + 24, y + 14, w - 48, 44, 'مدينة أبها', 22, True)
        for i, L in enumerate(lines): s += f'<circle cx="{x+w-42}" cy="{y+90+i*36}" r="4" fill="{INK}"/>' + T(x + w - 56, y + 98 + i * 36, L, 22, 'start', w=700)
        return s
    s, p = ppt(nslides=2, cur=1, slide=sl3); return s + H(p, 'حجم') + hl(80, 230, 420, 120)

def p_textbox(stage):
    if stage == 1:
        sl = lambda x, y, w, h: R(x + 120, y + 70, 240, 50, 'none', '#5b8def', 1.5, 0) + T(x + 340, y + 102, 'رحلتي إلى أبها', 18, 'start', w=600)
        s, p = ppt('إدراج', nslides=3, cur=2, slide=sl); return s + H(p, 'إدراج') + H(p, 'مربع نص')
    if stage == 2:
        sl = lambda x, y, w, h: T(x + w / 2, y + 110, 'رحلة ممتعة', 40, 'middle', w=900, fill='#c43e1c', extra='stroke="#7a2610" stroke-width="1.5" paint-order="stroke"')
        s, p = ppt('إدراج', nslides=3, cur=2, slide=sl); return s + H(p, 'WordArt') + ck(p, 'WordArt')
    rib = [('تعبئة الشكل', 70, ico('🪣', 16, sub='تعبئة الشكل')), ('مخطط الشكل', 70, ico('▢', 16, w=400, sub='مخطط الشكل')), ('تأثيرات', 64, ico('✦', 16, w=400, sub='تأثيرات')), '|', ('أنماط WordArt', 90, ico('A A A', 15, w=900, color='#c43e1c', sub='أنماط WordArt'))]
    s = window('PowerPoint · عرض ١', APP['ppt'])
    t, tp = tabs('ppt', None, reserve=110, ctx='تنسيق الشكل')
    b, bp = btnrow(rib)
    sl = R(40, 154, 480, 212, '#fff', '#c9c9c9', 1, 2) + R(170, 210, 240, 70, '#fde8e4', '#c43e1c', 2.5, 10) + T(290, 256, 'رحلة ممتعة', 30, 'middle', w=900, fill='#c43e1c')
    return s + t + b + R(10, 146, 620, 238, '#e9ecef', rx=0) + sl + H(tp, 'تنسيق الشكل', 4) + hl(*bp['تعبئة الشكل'])

def p_save(stage):
    s, p = ppt(nslides=3)
    if stage == 3:
        sh = R(10, 10, 620, 374, '#000', rx=10) + R(60, 40, 520, 300, '#fff', rx=2) + T(320, 170, 'مكان إجازتي', 34, 'middle', w=800, fill='#c43e1c') + T(320, 220, 'إعداد: الطالب أحمد', 16, 'middle', fill='#555')
        return sh + keys(270, 342, ['F5'])
    back = R(10, 40, 620, 344, '#fff', rx=0) + R(470, 40, 160, 344, '#c43e1c', rx=0)
    items = ['الصفحة الرئيسية', 'جديد', 'فتح', 'حفظ', 'حفظ باسم', 'طباعة']
    for i, n in enumerate(items): back += T(616, 80 + i * 40, n, 14, 'start', w=500, fill='#fff')
    tgt = 'حفظ' if stage == 1 else 'فتح'
    i = items.index(tgt)
    back += hl(478, 80 + i * 40 - 22, 146, 32)
    if stage == 1:
        back += T(440, 84, 'حفظ باسم', 20, 'start', w=700) + T(440, 124, '📁 المستندات', 15, 'start', w=600) + T(440, 154, '🖥️ سطح المكتب', 15, 'start') + hl(300, 106, 150, 26)
    else:
        back += T(440, 84, 'فتح', 20, 'start', w=700)
        for j, n in enumerate(['مكان إجازتي', 'عرض العلوم']): back += T(440, 124 + j * 34, '📊 ' + n, 14, 'start', w=600 if j == 0 else 500)
        back += hl(290, 106, 160, 26)
    return window('PowerPoint · عرض ١', APP['ppt']) + back

def picslide(rot=0, sel=False, big=False, style=None, pos_=(0, 0)):
    def d(x, y, w, h):
        s = ph(x + 24, y + 12, w - 48, 36, 'مدينة أبها', 18, True)
        pw, phh = (220, 140) if big else (160, 100)
        px, py = x + (w - pw) / 2 + pos_[0], y + 60 + pos_[1]
        fr = None
        if style == 1: fr = lambda a, b, c, d_: R(a - 6, b - 6, c + 12, d_ + 12, '#fff', '#bbb', 1, 0)
        if style == 2: fr = lambda a, b, c, d_: R(a - 4, b - 4, c + 8, d_ + 8, '#333', rx=0)
        s += pic(px, py, pw, phh, rot, fr)
        if sel: s += handles(px, py, pw, phh, rot)
        return s
    return d

def p_pic(stage):
    if stage == 1: s, p = ppt('إدراج', nslides=3, cur=1, slide=content_slide('مدينة أبها')); return s + H(p, 'th1') + ck(p, 'th1')
    if stage == 2:
        s, p = ppt('إدراج', nslides=3, cur=1, slide=content_slide('مدينة أبها')); x, y, w, h = p['صور']
        m, mp = menu(x - 100, y + 52, ['هذا الجهاز...', 'صور مخزنة', 'صور عبر الإنترنت...'], 150, 'هذا الجهاز...')
        return s + H(p, 'صور') + m
    s, p = ppt('إدراج', nslides=3, cur=1, slide=picslide())
    body = ''.join(R(400 - i * 110, 190, 90, 64, '#cce4ff' if i == 0 else '#eee', '#99c8ff' if i == 0 else '#ccc', 1, 4) for i in range(3))
    body += ''.join(pic(405 - i * 110, 195, 80, 54) for i in range(3)) + T(445, 270, 'أبها', 11, 'middle', w=600)
    d, dp = dialog(120, 150, 400, 180, 'إدراج صورة', body)
    return s + d + H(dp, 'إدراج') + ck(dp, 'إدراج')

def p_online(stage):
    s, p = ppt('إدراج', nslides=3, cur=1, slide=content_slide('مدينة أبها'))
    if stage == 1:
        x, y, w, h = p['صور']; m, mp = menu(x - 100, y + 52, ['هذا الجهاز...', 'صور مخزنة', 'صور عبر الإنترنت...'], 150, 'صور عبر الإنترنت...')
        return s + H(p, 'صور') + m
    body = R(150, 186, 340, 30, '#fff', '#0f6cbd', 1.5, 15) + T(474, 206, 'جبال أبها', 13, 'start', w=600)
    for i in range(4): body += pic(400 - i * 82, 226, 70, 46)
    if stage == 3: body += hl(400 - 82, 226, 70, 46) + f'<circle cx="{400-82+62}" cy="234" r="7" fill="#0f6cbd"/>' + T(400 - 82 + 62, 238, '✓', 10, 'middle', rtl=False, fill='#fff', w=800)
    d, dp = dialog(130, 150, 380, 186, 'صور عبر الإنترنت', body)
    out = s + d
    if stage == 2: out += hl(150, 186, 340, 30, 15) + keys(30, 330, ['Enter'])
    else: out += H(dp, 'إدراج')
    return out

def p_resize(stage):
    if stage == 1: s, p = ppt(nslides=3, cur=1, slide=picslide(sel=True)); return s + click(290, 270)
    if stage == 2: s, p = ppt(nslides=3, cur=1, slide=picslide(sel=True, big=True)); return s + ptr(390, 354) + hl(380, 344, 20, 20, 10) + T(430, 362, '⤡', 20, 'middle', rtl=False, fill=HL, w=800)
    s, p = ppt(nslides=3, cur=1, slide=picslide(sel=True, pos_=(-120, 10))); return s + ptr(180, 280) + T(250, 280, '✥', 26, 'middle', rtl=False, fill=HL, w=800)

def p_rotate(stage):
    if stage == 1: s, p = ppt(nslides=3, cur=1, slide=picslide(sel=True)); return s + click(290, 270)
    if stage == 2: s, p = ppt(nslides=3, cur=1, slide=picslide(rot=15, sel=True)); return s + hl(280, 176, 24, 24, 12) + T(330, 190, '⟳', 22, 'middle', rtl=False, fill=HL, w=800)
    s, p = ppt(None, ribbon=ppt_picfmt(), nslides=3, cur=1, slide=picslide(rot=0, sel=True), ctx='تنسيق الصورة')
    return s + H(p, 'تنسيق الصورة', 4) + H(p, 'تدوير')

def p_style(stage):
    s, p = ppt(None, ribbon=ppt_picfmt(), nslides=3, cur=1, slide=picslide(sel=stage == 1, style={1: None, 2: 1, 3: 2}[stage]), ctx='تنسيق الصورة')
    if stage == 1: return s + H(p, 'تنسيق الصورة', 4)
    if stage == 2: return s + H(p, 'نمط2') + ck(p, 'نمط2')
    return s + H(p, 'نمط1') + H(p, 'نمط2') + H(p, 'نمط3') + H(p, 'نمط4') + H(p, 'نمط5')

def p_trans(stage):
    if stage == 1: s, p = ppt('انتقالات', nslides=3, cur=1, slide=content_slide('مدينة أبها', ['جبال خضراء'], True)); return s + H(p, 'th1') + ck(p, 'th1')
    if stage == 2: s, p = ppt('انتقالات', nslides=3, cur=1, slide=content_slide('مدينة أبها', ['جبال خضراء'], True)); return s + H(p, 'تلاشي') + ck(p, 'تلاشي')
    s, p = ppt('انتقالات', nslides=3, cur=1, slide=lambda x, y, w, h: f'<g opacity=".45">' + content_slide('مدينة أبها', ['جبال خضراء'], True)(x, y, w, h) + '</g>')
    return s + H(p, 'معاينة') + ck(p, 'معاينة')

def p_timing(stage):
    s, p = ppt('انتقالات', nslides=3, cur=1, slide=content_slide('مدينة أبها', ['جبال خضراء'], True))
    if stage == 1: return s + H(p, 'المدة')
    if stage == 2:
        th = ''.join(hl(*p[f'th{i}']) for i in range(3))
        return s + H(p, 'تطبيق على الكل') + th
    box = R(140, 250, 240, 76, '#fff', '#c9c9c9', 1, 8) + T(364, 276, '☑ عند النقر بالماوس', 13, 'start', w=600) + T(364, 306, '☐ بعد: 00:03', 13, 'start', w=600)
    return s + box + hl(140, 250, 240, 76)

def anim_slide(nums=False, sel=False):
    def d(x, y, w, h):
        s = ph(x + 24, y + 14, w - 48, 44, 'مدينة أبها', 20, True)
        s += pic(x + 40, y + 76, 150, 100)
        s += T(x + w - 40, y + 110, 'جبال خضراء', 18, 'start', w=600) + T(x + w - 40, y + 146, 'هواء بارد', 18, 'start', w=600)
        if sel: s += handles(x + 40, y + 76, 150, 100)
        if nums:
            for i, (a, b) in enumerate([(x + w - 30, y + 98), (x + w - 30, y + 134), (x + 34, y + 72)]):
                s += R(a - 8 if i < 2 else a - 18, b - 12, 16, 16, '#fff', '#888', 1, 2) + T(a if i < 2 else a - 10, b, str(i + 1), 11, 'middle', rtl=False, w=700)
        return s
    return d

def p_anim(stage):
    if stage == 1: s, p = ppt('حركات', nslides=3, cur=1, slide=anim_slide(sel=True)); return s + click(160, 280)
    if stage == 2: s, p = ppt('حركات', nslides=3, cur=1, slide=anim_slide(sel=True, nums=True)); return s + H(p, 'ظهور') + H(p, 'تلاشي')
    s, p = ppt('حركات', nslides=3, cur=1, slide=anim_slide(nums=True)); return s + H(p, 'معاينة') + ck(p, 'معاينة')

def p_anim_tips(stage):
    if stage == 1: s, p = ppt('حركات', nslides=3, cur=1, slide=anim_slide(nums=True)); return s + hl(482, 240, 16, 16, 4) + hl(482, 276, 16, 16, 4) + hl(56, 214, 16, 16, 4)
    if stage == 2:
        s, p = ppt('حركات', nslides=3, cur=1, slide=anim_slide(nums=True))
        return s + T(300, 360, 'حركة أو حركتان تكفي', 14, 'middle', w=800, fill='#2e9c5f')
    th = [None] * 5
    s, p = ppt(nslides=5, cur=0, slide=title_slide('من أنا؟', 'الطالب أحمد · الصف الرابع', True, True))
    s = s.replace('', '')
    return s + ''.join(hl(*p[f'th{i}']) for i in range(4)) if False else s + hl(540, 150, 84, 230) + T(580, 140, '٥ شرائح', 12, 'middle', w=800, fill=HL)

def p_video(stage):
    if stage == 1: s, p = ppt('إدراج', nslides=3, cur=2, slide=content_slide('فيديو الرحلة')); return s + H(p, 'إدراج') + H(p, 'فيديو')
    if stage == 2:
        s, p = ppt('إدراج', nslides=3, cur=2, slide=content_slide('فيديو الرحلة'))
        body = ''.join(R(400 - i * 110, 190, 90, 64, '#cce4ff' if i == 0 else '#eee', '#99c8ff' if i == 0 else '#ccc', 1, 4) + T(445 - i * 110, 230, '🎬', 22, 'middle', rtl=False) for i in range(3)) + T(445, 270, 'رحلتي', 11, 'middle', w=600)
        d, dp = dialog(120, 150, 400, 180, 'إدراج فيديو', body)
        return s + d + H(dp, 'إدراج')
    s, p = ppt('إدراج', nslides=3, cur=2, slide=content_slide('فيديو الرحلة')); x, y, w, h = p['فيديو']
    m, mp = menu(x - 110, y + 52, ['هذا الجهاز...', 'فيديو عبر الإنترنت...'], 160, 'فيديو عبر الإنترنت...')
    return s + H(p, 'فيديو') + m

def p_show(stage):
    sh = R(10, 10, 620, 374, '#000', rx=10)
    if stage == 1:
        sh += R(60, 40, 520, 290, '#fff', rx=2) + T(320, 170, 'مكان إجازتي', 34, 'middle', w=800, fill='#c43e1c') + T(320, 220, 'إعداد: الطالب أحمد', 16, 'middle', fill='#555')
        return sh + keys(280, 340, ['F5'])
    if stage == 2:
        sh += R(60, 40, 520, 290, '#fff', rx=2) + T(540, 100, 'مدينة أبها', 28, 'start', w=800) + T(540, 150, '• جبال خضراء', 20, 'start', w=600)
        return sh + keys(230, 340, ['→', '←']) + click(450, 250)
    sh += R(60, 40, 520, 290, '#fff', rx=2) + T(320, 190, 'شكرًا لكم', 34, 'middle', w=800, fill='#c43e1c')
    return sh + keys(280, 340, ['Esc'])

def p_sort(stage):
    if stage == 1:
        s, p = ppt(nslides=4, cur=2, slide=content_slide('مدينة أبها', ['جبال خضراء'], True))
        return s + ptr(580, 290) + T(530, 230, '⇅', 26, 'middle', rtl=False, fill=HL, w=800) + hl(*p['th2'])
    s = window('PowerPoint · عرض ١', APP['ppt']); t, tp = tabs('ppt', 'عرض'); b, bp = btnrow(ppt_view())
    s += t + b + R(10, 146, 620, 238, '#e9ecef', rx=0)
    names = ['مكان إجازتي', 'مدينة أبها', 'الأماكن', 'الطعام', 'الخاتمة', 'شكرًا']
    for i, n in enumerate(names):
        x = 470 - (i % 3) * 170; y = 162 + (i // 3) * 104
        s += R(x, y, 140, 76, '#fff', '#c9c9c9', 1.2, 3) + T(x + 70, y + 44, n, 14, 'middle', w=700) + T(x + 70, y + 94, str(i + 1), 11, 'middle', rtl=False, fill=MUTE)
    if stage == 2: return s + H(tp, 'عرض') + H(bp, 'فارز الشرائح')
    return s + T(320, 376, 'بداية ← وسط ← نهاية', 13, 'middle', w=800, fill='#2e9c5f') + ''.join(T(470 - i * 170 + 154, 200, '←' if i < 2 else '', 18, 'middle', rtl=False, fill='#2e9c5f') for i in range(3))

def p_notes(stage):
    notes = {1: 'أبدأ بالتحية ثم أعرّف بمدينة أبها', 2: 'أذكر الجبال والهواء البارد', 3: 'أتدرب مرتين قبل الحصة'}[stage]
    s, p = ppt(nslides=3, cur=1, slide=content_slide('مدينة أبها', ['جبال خضراء', 'هواء بارد'], True), notes=notes)
    out = s + H(p, 'notes')
    if stage == 3: out += T(130, 270, '🗣️', 34, 'middle', rtl=False) + T(130, 300, 'تدرّب!', 14, 'middle', w=800, fill='#2e9c5f')
    return out

# ======================= Excel =======================
def x_start(stage):
    if stage == 1: s, p = desktop(); return s + H(p, 'بدء') + ck(p, 'بدء')
    if stage == 2:
        s, p = desktop(); m, mp = start_menu()
        lst = R(150, 70, 340, 270, '#f9f9fb', '#d9dde3', 1.5, 12) + T(470, 100, 'كل التطبيقات', 14, 'start', w=700)
        for i, (g, n) in enumerate([('W', 'Word'), ('X', 'Excel'), ('P', 'PowerPoint'), ('⚙', 'الإعدادات'), ('🖼', 'الصور')]):
            y = 128 + i * 40
            lst += (app_tile(436, y - 14, 22, {'W': 'word', 'X': 'excel', 'P': 'ppt'}[g]) if g in 'WXP' else T(447, y + 4, g, 16, 'middle', rtl=False)) + (T(424, y + 4, n, 13, 'end', w=600, rtl=False) if n.isascii() else T(424, y + 4, n, 13, 'start', w=600))
        lst += R(478, 110, 6, 200, '#e1e1e1', rx=3) + R(478, 170, 6, 70, '#999', rx=3) + T(500, 210, '⇕', 18, 'middle', rtl=False, fill=HL, w=800) + hl(150, 154, 340, 34)
        return s + lst
    s = window('Excel', APP['excel']) + R(510, 30, 120, 354, '#107c41', rx=0)
    for i, n in enumerate(['🏠 الرئيسية', '📄 جديد', '📂 فتح']): s += T(616, 70 + i * 40, n, 14, 'start', w=600, fill='#fff')
    s += T(490, 70, 'صباح الخير', 22, 'start', w=700)
    for i, n in enumerate(['مصنف فارغ', 'ميزانية', 'جدول']):
        x = 420 - i * 140
        s += R(x, 96, 100, 128, '#fff', '#c9c9c9', 1.2, 4)
        for r in range(6): s += f'<line x1="{x+6}" y1="{106+r*18}" x2="{x+94}" y2="{106+r*18}" stroke="#e1e1e1"/>'
        s += T(x + 50, 244, n, 13, 'middle', w=600)
    return s + hl(420, 96, 100, 156) + click(470, 160)

def x_parts(stage):
    if stage == 1:
        s, p = excel(hlrow=3); x, y, w, h = p['A3']; return s + hl(14, y, 612, h, 2) + T(560, y - 4, 'الصف ٣', 12, 'middle', w=800, fill=HL)
    if stage == 2:
        s, p = excel(hlcol='C'); x, y, w, h = p['colC']; return s + hl(x, y, w, 22 + 26 * 7, 2)
    s, p = excel(sel='C3'); return s + H(p, 'C3', 2) + T(p['C3'][0] + 46, p['C3'][1] - 6, 'خلية', 12, 'middle', w=800, fill=HL)

def x_addr(stage):
    if stage == 1:
        s, p = excel(cells={'B2': 'B2', 'D4': 'D4', 'A6': 'A6'}); return s + H(p, 'colB', 2) + H(p, 'row2', 2)
    if stage == 2: s, p = excel(sel='B4'); return s + ck(p, 'B4')
    s, p = excel(sel='B4'); return s + H(p, 'namebox', 3)

def x_nav(stage):
    if stage == 1: s, p = excel(sel='C3'); return s + keys(400, 330, ['→', '←', '↑', '↓'])
    if stage == 2:
        s, p = excel(sel='E5', cells={'E5': '💎'}); return s + T(320, 132, '', 1) + keys(400, 330, ['→', '↓'])
    s, p = excel(sel='B3', cells={'A1': 'م', 'B1': 'ر', 'C1': 'ح', 'B3': 'ب', 'D2': 'ا'}); return s + keys(400, 330, ['→', '←', '↑', '↓'])

def x_dir(stage):
    if stage == 1: s, p = excel('تخطيط الصفحة'); return s + H(p, 'تخطيط الصفحة')
    if stage == 2: s, p = excel('تخطيط الصفحة'); return s + H(p, 'من اليمين إلى اليسار') + ck(p, 'من اليمين إلى اليسار')
    s, p = excel('تخطيط الصفحة', rtl=True); return s + H(p, 'colA', 2) + T(p['colA'][0] + 46, 240, 'العمود A صار يمينًا', 13, 'middle', w=800, fill=HL)

HDR = {'A1': 'الفصل', 'B1': 'الفصل أ', 'C1': 'الفصل ب', 'D1': 'المجموع'}
def x_text(stage):
    if stage == 1: s, p = excel(rtl=True, sel='A1', cells={'A1': 'الفصل'}); return s + H(p, 'A1', 2)
    if stage == 2: s, p = excel(rtl=True, sel='B1', cells={'A1': 'الفصل', 'B1': 'الفصل أ'}); return s + keys(40, 330, ['Tab'])
    s, p = excel(rtl=True, sel='D1', cells=HDR); return s + H(p, 'C1', 2) + H(p, 'D1', 2)

def x_nums(stage):
    cells = dict(HDR, A2='الطلاب', B2=10, C2=10)
    if stage == 1: s, p = excel(rtl=True, sel='C2', cells=cells); return s + H(p, 'B2', 2) + H(p, 'C2', 2)
    if stage == 2:
        s, p = excel(rtl=False, sel='B2', cells={'A1': 'Name', 'A2': 'Ali', 'B2': 10, 'B3': 25});
        return s + T(p['B2'][0] + 120, p['B2'][1] + 18, '← رقم: يمين الخلية', 12, 'start', rtl=True, w=800, fill=HL) if False else s + hl(*p['B2'], 2) + hl(*p['A2'], 2) + T(320, 380, 'النص يسار الخلية · الرقم يمينها', 13, 'middle', w=800, fill=HL)
    s, p = excel(rtl=True, sel='C2', cells=cells); return s + keys(40, 330, ['Ctrl', 'S'])

def x_formula(stage):
    cells = dict(HDR, A2='الطلاب', B2=10, C2=10)
    if stage == 1: s, p = excel(rtl=True, sel='D2', cells=dict(cells, D2='='), fx='='); return s + hl(380, 150, 140, 20, 3)
    if stage == 2: s, p = excel(rtl=True, sel='D2', cells=dict(cells, D2='=B2+C2'), fx='=B2+C2'); return s + H(p, 'D2', 2) + keys(40, 330, ['Enter'])
    if stage == 3:
        s, p = excel(rtl=True, sel='D2', cells=dict(cells, D2=20), fx='=B2+C2')
        tb = R(30, 300, 250, 74, '#fff', '#107c41', 1.5, 8)
        for i, (sym, n) in enumerate([('+', 'جمع'), ('-', 'طرح'), ('*', 'ضرب'), ('/', 'قسمة')]):
            x = 250 - i * 60; tb += T(x, 332, sym, 22, 'middle', rtl=False, w=800, fill='#107c41') + T(x, 360, n, 12, 'middle', w=600)
        return s + tb
    s, p = excel(rtl=True, sel='D2', cells=dict(cells, B2=15, D2=25), fx='=B2+C2'); return s + H(p, 'B2', 2) + H(p, 'D2', 2) + T(320, 380, 'غيّرنا ١٠ إلى ١٥ فصار المجموع ٢٥', 13, 'middle', w=800, fill=HL)

def x_width(stage):
    cells = {'A1': 'عدد الطلبة في الفصل', 'B1': 10}
    if stage == 1:
        s, p = excel(rtl=True, cells={'A1': 'عدد الطلبة في الفصل ب', 'B1': 'الف'}); return s + H(p, 'A1', 2)
    if stage == 2:
        s, p = excel(rtl=True, cells={'A1': 'عدد الطلبة في الفصل ب'}, cw=[160, 80, 80, 80, 80, 92]); x, y, w, h = p['colA']
        return s + hl(x - 6, y, 12, 22, 3) + T(x, y + 16, '⟺', 16, 'middle', rtl=False, fill=HL, w=800) + ptr(x, y + 10)
    s, p = excel(rtl=True, cells={'A1': 'عدد الطلبة في الفصل ب'}, cw=[160, 80, 80, 80, 80, 92]); x, y, w, h = p['row2']
    return s + hl(x, y + h - 5, 30, 10, 3) + T(x + 15, y + h + 4, '⇕', 14, 'middle', rtl=False, fill=HL, w=800)

def x_format(stage):
    cells = dict(HDR, A2='الطلاب', B2=10, C2=10, D2=20)
    if stage == 1: s, p = excel(rtl=True, sel='A1', cells=cells); return s + H(p, 'الشريط الرئيسي')
    if stage == 2:
        st = {r: {'b': True, 'bg': '#d3ecdc', 'c': '#0b5a2e'} for r in ('A1', 'B1', 'C1', 'D1')}
        s, p = excel(rtl=True, cells=cells, styles=st); return s + H(p, 'B') + H(p, 'تعبئة') + H(p, 'لون')
    if stage == 3:
        s, p = excel(rtl=True, cells=cells); x, y, w, h = p['أنماط الخلية']
        x = x + w - 210
        g = R(x, y + 50, 210, 90, '#fbfbfb', '#d5d9de', 1, 8)
        for i, (c, n) in enumerate([('#c6efce', 'جيد'), ('#ffc7ce', 'سيئ'), ('#ffeb9c', 'محايد'), ('#107c41', 'عنوان')]):
            g += R(x + 10 + (i % 2) * 100, y + 60 + (i // 2) * 38, 90, 30, c, '#bbb', 1, 3) + T(x + 55 + (i % 2) * 100, y + 80 + (i // 2) * 38, n, 12, 'middle', w=700, fill='#fff' if i == 3 else INK)
        return s + H(p, 'أنماط الخلية') + g
    st = {r: {'b': True, 'size': 15} for r in ('A1', 'B1', 'C1', 'D1')}
    s, p = excel(rtl=True, cells=cells, styles=st); return s + H(p, 'row1', 2) + H(p, 'B') + H(p, 'حجم')

# ======================= مسجل الصوت والصور =======================
def r_open():
    s, p = desktop(); m, mp = start_menu('مسجل الصوت'); return s + m + ck(mp, 'مسجل الصوت')
def r_rec(): s, p = recorder(); return s + H(p, 'تسجيل', 38) + ck(p, 'تسجيل')
def r_stop(): s, p = recorder('rec'); return s + H(p, 'إيقاف', 36)
def r_list(stage):
    s, p = recorder('play', True, sel=0)
    if stage == 1: return s + H(p, 'rec0') + ck(p, 'rec0')
    if stage == 2: return s + H(p, 'مشاركة')
    return s + H(p, 'إعادة تسمية') + R(428, 72, 194, 44, '#fff', '#0f6cbd', 1.5, 6) + T(612, 99, 'تعريف بنفسي', 13, 'start', w=600)

def ph_folder():
    s, p = desktop(); e, ep = explorer('الصور', items=[('🖼️', 'أبها'), ('🖼️', 'البحر'), ('🖼️', 'الحديقة'), ('🎬', 'رحلتي')])
    return s + e + H(ep, 'أبها')
def ph_arrows(): s, p = photos_viewer(); return s + H(p, 'يسار') + H(p, 'يمين') + keys(250, 330, ['→', '←'])
def ph_video(stage):
    if stage == 1:
        s, p = desktop(); e, ep = explorer('الصور', items=[('🖼️', 'أبها'), ('🖼️', 'البحر'), ('🎬', 'رحلتي')], sel='رحلتي')
        return s + e + ck(ep, 'رحلتي')
    if stage == 2: s, p = photos_viewer(video=True); return s + H(p, 'controls')
    s, p = browser('www.youtube.com/results?search_query=رحلة', tabs_=['فيديو - بحث'], page=R(11, 85, 618, 298, '#fff', rx=0) + ''.join(R(440 - i * 210, 110, 180, 110, '#222', rx=6) + T(530 - i * 210, 172, '▶', 30, 'middle', rtl=False, fill='#fff') + T(610 - i * 210, 240, 'فيديو تعليمي ' + str(i + 1), 12, 'start', w=600) for i in range(3)))
    return s + H(p, 'العنوان', 13)

def ph_edit(stage):
    if stage == 1: s, p = photos_viewer(); return s + H(p, 'تحرير') + ck(p, 'تحرير')
    s, p = photos_viewer(editing=True); return s + H(p, 'اقتصاص') + H(p, 'تدوير') + H(p, 'تعديل') + H(p, 'مرشح')

def ph_rot(stage):
    s, p = photos_viewer(rot=-12 if stage == 1 else 0, editing=True, tool='تدوير')
    if stage == 1: return s + H(p, 'تدوير') + ck(p, 'تدوير')
    return s + T(320, 330, '✓ مستقيمة', 15, 'middle', w=800, fill='#4ade80')

def ph_crop(stage):
    s, p = photos_viewer(editing=True, tool='اقتصاص', crop=stage == 1)
    if stage == 1: return s + H(p, 'اقتصاص')
    return s + H(p, 'حفظ نسخة') + ck(p, 'حفظ نسخة')

def ph_light(stage):
    if stage == 1:
        s, p = photos_viewer(editing=True, tool='تعديل', bright=.15); sl, sp = sliders(130, [('الإضاءة', .4), ('التباين', .3)])
        return s.replace('', '') + sl + H(p, 'تعديل') + H(sp, 'الإضاءة')
    s, p = photos_viewer(editing=True, tool='تعديل')
    before = pic(40, 130, 240, 160)
    after = f'<g style="filter:brightness(1.1) contrast(1.1) saturate(1.15)">' + pic(360, 130, 240, 160) + '</g>'
    return window('الصور', None, light=True) + R(11, 31, 618, 352, '#202124', rx=0) + before + after + T(160, 320, 'قبل', 15, 'middle', w=800, fill='#fff') + T(480, 320, 'بعد', 15, 'middle', w=800, fill='#4ade80')

def ph_filter(stage):
    if stage == 1: s, p = photos_viewer(); return s + H(p, 'تحرير') + ck(p, 'تحرير')
    if stage == 2:
        s, p = photos_viewer(editing=True, tool='مرشح', filt='warm'); f, fp = filmstrip(300, 'دافئ')
        return s + f + H(p, 'مرشح') + H(fp, 'دافئ')
    s, p = photos_viewer(editing=True, tool='مرشح', filt='warm'); return s + H(p, 'حفظ نسخة') + ck(p, 'حفظ نسخة')

def ph_color(stage):
    s, p = photos_viewer(editing=True, tool='تعديل', filt='warm' if stage == 1 else None)
    sl, sp = sliders(130, [('التشبع', .35), ('الدفء', .3 if stage == 1 else .15)])
    out = s + sl + H(p, 'تعديل')
    if stage == 1: out += H(sp, 'التشبع') + H(sp, 'الدفء')
    else: out += T(240, 340, 'تعديل بسيط يكفي', 14, 'middle', w=800, fill='#4ade80')
    return out
