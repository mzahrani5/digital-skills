import sys; sys.path.insert(0, '/home/claude/work')
from w11 import *
from scenes import *
from build import L, B

def lbl(x, y, t, size=16, c=HL): return T(x, y, t, size, 'middle', w=800, fill=c)

# ---- سطح المكتب
def c_desktop(k):
    s, p = desktop()
    if k == 1: return s + hl(10, 10, 620, 332, 12) + lbl(320, 200, 'سطح المكتب', 26, '#fff')
    if k == 2: return s + H(p, 'هذا الحاسب') + H(p, 'سلة المحذوفات') + H(p, 'المستندات') + lbl(470, 120, 'أيقونات ←', 18, '#fff')
    return s + H(p, 'بدء') + ck(p, 'بدء') + lbl(376, 330, 'زر بدء ↓', 15, '#fff')

def c_filetypes(k):
    s, p = desktop()
    e, ep = explorer(items=[('📄', 'مقالي'), ('📊', 'عرضي'), ('🖼️', 'صورتي'), ('📁', 'مجلد')])
    if k == 1: return s + e + H(ep, 'مقالي') + H(ep, 'عرضي') + H(ep, 'صورتي')
    return s + e + H(ep, 'مقالي') + lbl(300, 300, 'اسم واضح يدل على المحتوى', 15)

def c_settings(k):
    if k == 1:
        s, p = settings('الرئيسية', T(450, 70, 'الإعدادات', 22, 'start', w=700))
        rows = ''; y = 92
        for t, ic in [('التاريخ والوقت', '🕒'), ('العرض ودقة الشاشة', '🖥️'), ('الصوت', '🔊')]:
            r, rp = settings_row(y, t, icon=ic); rows += r; y += 54
        return s + rows + hl(24, 92, 440, 154)
    d, p = desktop(); m, mp = start_menu('الإعدادات'); return d + m + ck(mp, 'الإعدادات')

def c_proj_desk(k):
    d, p = desktop()
    if k == 1:
        e, ep = explorer('سطح المكتب', items=[('📁', 'مجموعة النجوم'), ('📄', 'واجبي')], rename='مجموعة النجوم'); return d + e + H(ep, 'مجموعة النجوم')
    if k == 2:
        e, ep = explorer('مجموعة النجوم', items=[('📁', 'العلوم'), ('📁', 'الرياضيات'), ('📁', 'لغتي'), ('📁', 'المهارات')]); return d + e + hl(66, 100, 400, 100)
    if k == 3: return s_personal('bg')
    return d + R(150, 120, 340, 120, '#fff', '#2e9c5f', 2.5, 14) + lbl(320, 170, '👏 نعرض عملنا أمام الفصل', 20, '#2e9c5f') + lbl(320, 210, 'سطح مكتب مرتب ومجلدات منظمة', 15, INK)

# ---- Word
def c_edit(k):
    if k == 1: return w_edit_concept()
    return w_nav_concept()

def c_para(k):
    if k == 1:
        s, p = word(); return s + doc_page(['مدينتي الرياض ¶', 'الرياض عاصمة المملكة ¶', 'وفيها حدائق جميلة. ¶']) + keys(60, 330, ['Enter']) + lbl(160, 354, '¶ = نهاية فقرة', 14)
    return w_para('concept')

def c_wproj(k):
    s, p = word()
    if k == 1: return s + doc_page([{'t': 'مدينتي الرياض', 'b': True, 'size': 18}, 'الرياض عاصمة المملكة العربية السعودية،', 'وفيها حدائق جميلة ومتاحف كثيرة.'])
    if k == 2: return s + doc_page([{'t': 'مدينتي الرياض', 'b': True, 'size': 22, 'c': '#185abd', 'align': 'C'}, DOC[1], DOC[2]]) + H(p, 'حجم') + H(p, 'لون') + H(p, 'وسط')
    if k == 3: return s + doc_page([{'t': 'مدينتي الرياض', 'b': True, 'size': 20, 'c': '#185abd', 'align': 'C'}, {'t': 'الحدائق', 'bullet': True}, {'t': 'المتاحف', 'bullet': True}, {'t': 'الأسواق', 'bullet': True, 'bg': '#fde68a'}]) + H(p, 'تعداد') + keys(60, 330, ['Ctrl', 'S'])
    return s + doc_page([{'t': 'مدينتي الرياض', 'b': True, 'size': 20, 'c': '#185abd', 'align': 'C'}, {'t': 'الحدائق', 'bullet': True}, {'t': 'المتاحف', 'bullet': True}]) + lbl(560, 250, '👏', 34) + lbl(560, 290, 'نقدّم للفصل', 14, '#2e9c5f')

# ---- الإنترنت
def c_internet(k):
    s = R(10, 10, 620, 374, '#f3f8fc', rx=12)
    if k == 1:
        s += f'<circle cx="320" cy="190" r="70" fill="#d6ecfb" stroke="#0f6cbd" stroke-width="3"/>' + lbl(320, 198, 'الإنترنت 🌐', 20, '#0f6cbd')
        for i, (x, y) in enumerate([(110, 80), (530, 80), (90, 300), (550, 300), (320, 350)]):
            s += f'<line x1="{x}" y1="{y}" x2="320" y2="190" stroke="#0f6cbd" stroke-width="3" stroke-dasharray="6 5"/>' + R(x - 38, y - 28, 76, 52, '#fff', '#555', 2, 6) + T(x, y + 8, '💻', 24, 'middle', rtl=False)
        return s + lbl(320, 40, 'شبكة عالمية تربط الحواسيب', 18, INK)
    b, p = browser('https://www.moe.gov.sa', page=site_page()); return b + H(p, 'العنوان', 13) + lbl(240, 370, 'صفحات كثيرة تحت عنوان واحد', 15, '#fff')

def c_reliable(k):
    if k == 1: return b_source(1)
    if k == 2: b, p = browser('https://www.moe.gov.sa', page=site_page()); return b + R(170, 300, 300, 40, '#e6f3ee', '#2e9c5f', 1.5, 8) + T(320, 326, 'gov.sa = موقع حكومي موثوق', 15, 'middle', w=800, fill='#0f5a43') + H(p, 'العنوان', 13)
    pg = R(11, 85, 618, 298, '#fff', rx=0) + T(590, 124, 'الكواكب الثمانية', 22, 'start', w=800) + T(590, 156, 'الكاتب: د. سارة العتيبي · نُشر: ١٤٤٨/٣/١٠', 14, 'start', fill='#555') + T(590, 196, 'في المجموعة الشمسية ثمانية كواكب...', 15, 'start')
    b, p = browser('https://www.science-kids.edu.sa', page=pg); return b + hl(250, 138, 350, 26)

def chat(lines, warn=None, ok=None):
    s = window('المحادثة', None, light=True) + R(11, 31, 618, 352, '#f5f7fa', rx=0)
    y = 70
    for who, t, good in lines:
        w_ = min(420, 30 + len(t) * 9)
        mine = who == 'me'
        x = 610 - w_ if mine else 30
        col = '#dcf2e3' if good else '#fde0dc'
        s += R(x, y, w_, 44, col if good is not None else ('#d6ecfb' if mine else '#fff'), '#c9c9c9', 1, 14) + T(x + w_ - 14, y + 28, t, 15, 'start', w=600)
        if good is True: s += T(x - 18 if mine else x + w_ + 18, y + 30, '✓', 22, 'middle', rtl=False, w=800, fill='#2e9c5f')
        if good is False: s += T(x - 18 if mine else x + w_ + 18, y + 30, '✗', 22, 'middle', rtl=False, w=800, fill=HL)
        y += 62
    return s

def c_safety(k):
    if k == 1: return R(10, 10, 620, 374, '#f3f8fc', rx=12) + lbl(320, 150, '🛡️', 70) + lbl(320, 240, 'نحافظ على أنفسنا ومعلوماتنا', 22, '#0f6cbd') + lbl(320, 280, 'كما نحافظ على الأمانة', 18, INK)
    return chat([('me', 'السلام عليكم، هل انتهيت من الواجب؟', True), ('o', 'وعليكم السلام، نعم الحمد لله', None)])

def c_ethics(k):
    if k == 1: return chat([('me', 'السلام عليكم، متى موعد المسابقة؟', True)])
    if k == 2: return chat([('me', 'لماذا لم ترد عليّ!!!', False), ('me', 'أرجو أن ترد عندما تستطيع 🙂', True)])
    s = window('البريد الوارد', None, light=True) + R(11, 31, 618, 352, '#fff', rx=0)
    for i, (f, t, bad) in enumerate([('المعلم أحمد', 'موعد المسابقة', False), ('مجهول ❓', 'اربح جائزة الآن!!! اضغط هنا', True), ('صديقي خالد', 'الواجب', False)]):
        y = 60 + i * 70
        s += R(30, y, 580, 56, '#fde0dc' if bad else '#fff', '#ddd', 1, 8) + T(590, y + 24, f, 15, 'start', w=800) + T(590, y + 46, t, 13, 'start', fill='#555')
        if bad: s += T(60, y + 36, '⛔ لا تفتح', 14, 'middle', w=800, fill=HL)
    return s

def c_privacy(k):
    if k == 1:
        s = window('ملفي الشخصي', None, light=True) + R(11, 31, 618, 352, '#fff', rx=0)
        for i, (f, v, ok) in enumerate([('الاسم المستعار', 'نجم_العلوم', True), ('الاسم الكامل', '— لا أكتبه —', False), ('عنوان المنزل', '— لا أكتبه —', False), ('كلمة المرور', '••••••••', False)]):
            y = 70 + i * 66
            s += T(590, y + 24, f, 15, 'start', w=800) + R(40, y, 360, 40, '#fff', '#2e9c5f' if ok else HL, 2, 8) + T(380, y + 26, v, 14, 'start', w=600, fill=INK if ok else HL)
        return s
    if k == 2:
        s = R(10, 10, 620, 374, '#f3f8fc', rx=12) + R(170, 90, 300, 60, '#fff', '#555', 2, 10) + T(320, 128, '•••••••••', 26, 'middle', rtl=False, w=800) + lbl(320, 70, 'كلمة المرور سرية 🔒', 20, INK)
        return s + lbl(320, 220, '👨‍👩‍👦', 46) + lbl(320, 270, 'إذا قلقت أخبر والديك', 18, '#0f6cbd')
    return chat([('me', 'صورتي أمام منزلي 🏠', False), ('me', 'رسمتي عن الفضاء 🚀', True)]) + lbl(320, 300, 'فكّر قبل أن تنشر', 20)

def c_safeproj(k):
    if k == 1: return b_search(2)
    if k == 2: return b_source(1)
    if k == 3: return b_copy(3)
    return R(10, 10, 620, 374, '#f3f8fc', rx=12) + lbl(320, 170, '🎤', 60) + lbl(320, 240, 'نعرض ما وجدناه أمام الفصل', 22, '#0f6cbd')

# ---- PowerPoint
def c_pptwhat(k):
    if k == 1:
        s = R(10, 10, 620, 374, '#f3f8fc', rx=12)
        for i in range(4):
            x = 470 - i * 150
            s += R(x, 140, 130, 90, '#fff', '#c43e1c', 2, 6) + R(x + 12, 156, 106, 12, '#c43e1c', rx=3) + R(x + 12, 180, 80, 6, '#bbb', rx=2) + R(x + 12, 194, 90, 6, '#bbb', rx=2) + T(x + 65, 254, f'شريحة {"١٢٣٤"[i]}', 14, 'middle', w=700)
            if i < 3: s += T(x - 10, 190, '←', 18, 'middle', rtl=False, fill=HL, w=800)
        return s + lbl(320, 90, 'العرض التقديمي = مجموعة شرائح', 22, INK)
    if k == 2:
        sl = lambda x, y, w, h: ph(x + 24, y + 14, w - 48, 44, 'مدينة أبها', 20, True) + T(x + w - 40, y + 100, '• جبال خضراء', 16, 'start', w=600) + pic(x + 40, y + 70, 150, 100)
        s, p = ppt(nslides=3, cur=1, slide=sl); return s + hl(64, 166, 432, 46) + hl(80, 222, 160, 108) + hl(300, 230, 200, 30)
    s = window('PowerPoint', APP['ppt']) + R(510, 30, 120, 354, '#c43e1c', rx=0)
    for i, n in enumerate(['🏠 الرئيسية', '📄 جديد', '📂 فتح']): s += T(616, 70 + i * 40, n, 14, 'start', w=600, fill='#fff')
    for i, n in enumerate(['عرض تقديمي فارغ', 'سمة زرقاء', 'سمة خضراء']):
        x = 400 - i * 140
        s += R(x, 96, 120, 80, '#fff', '#c9c9c9', 1.2, 4) + T(x + 60, 196, n, 12, 'middle', w=700 if i == 0 else 500)
    return s + hl(400, 96, 120, 108) + click(460, 136)

def c_whypic(k):
    if k == 1:
        s, p = ppt(nslides=2, cur=1, slide=lambda x, y, w, h: ph(x + 24, y + 14, w - 48, 44, 'مدينة أبها', 20, True) + pic(x + 140, y + 66, 200, 130)); return s + hl(176, 216, 208, 138)
    return p_pic(2)

def c_transwhat(k):
    if k == 1:
        s = R(10, 10, 620, 374, '#f3f8fc', rx=12)
        s += R(360, 130, 200, 130, '#fff', '#c43e1c', 2, 6) + lbl(460, 200, 'شريحة ١', 18, INK) + f'<g opacity=".5">' + R(80, 130, 200, 130, '#fff', '#c43e1c', 2, 6) + '</g>' + lbl(180, 200, 'شريحة ٢', 18, INK)
        return s + lbl(320, 200, '⇦', 40) + lbl(320, 90, 'الانتقال بين الشرائح', 22, '#c43e1c')
    return p_anim(2)

def c_tips(k):
    if k == 1: return p_content(3)
    if k == 2: return p_style(2)
    return R(10, 10, 620, 374, '#f3f8fc', rx=12) + lbl(320, 160, '🧑‍🏫 👀 👥', 50) + lbl(320, 240, 'انظر إلى زملائك وتحدث بثقة', 22, '#0f6cbd')

def c_pproj(k):
    if k == 1: return p_title(1)
    if k == 2: return p_newslide(3)
    if k == 3: return p_style(2)
    return p_show(1)

# ---- Excel
def c_whyexcel(k):
    if k == 1:
        s = R(10, 10, 620, 374, '#f3f8fc', rx=12) + R(360, 70, 230, 270, '#fffdf2', '#c9b87a', 2, 4)
        for i in range(7): s += f'<line x1="372" y1="{110+i*30}" x2="578" y2="{110+i*30}" stroke="#d8cf9e"/>' + T(560, 104 + i * 30, ['١٢ + ٨ = ٢٠', '١٥ + ٧ = ٢٢', '...', '', '', '', ''][i], 14, 'start', w=600, fill='#555')
        s += lbl(475, 360, 'الورق ✏️', 15, INK) + lbl(320, 200, '⇦', 36)
        g, gp = excel(cells={'A1': 12, 'B1': 8, 'C1': 20})
        return s + '<g transform="translate(20,90) scale(.45)">' + g + '</g>' + lbl(160, 360, 'إكسل 💻', 15, '#107c41')
    if k == 2: s, p = excel(); return s + hl(44, 200, 582, 182, 2)
    return R(10, 10, 620, 374, '#f3f8fc', rx=12) + lbl(320, 150, '١٩٧٩', 60, '#107c41') + lbl(320, 230, 'أول برنامج جداول بيانات: VisiCalc', 20, INK)

HDR2 = {'A1': 'الوجهة', 'B1': 'الفصل أ', 'C1': 'الفصل ب', 'D1': 'الإجمالي'}
def c_xwhat(k):
    if k == 1: return x_text(3)
    if k == 2: return x_formula(2)
    return x_format(2)

def c_travel(k):
    cells = dict(HDR2, A2='أبها', B2=12, C2=9, A3='العلا', B3=8, C3=11, A4='جدة', B4=6, C4=7)
    if k == 1: s, p = excel(rtl=True, cells=cells); return s + hl(*p['A1'], 2) + hl(*p['B1'], 2) + hl(*p['C1'], 2)
    if k == 2: s, p = excel(rtl=True, sel='D2', cells=dict(cells, D2=21), fx='=B2+C2'); return s + H(p, 'D2', 2)
    if k == 3: s, p = excel(rtl=True, sel='B5', cells=dict(cells, D2=21, D3=19, D4=13, A5='المجموع', B5=26), fx='=B2+B3+B4'); return s + H(p, 'B5', 2)
    s, p = excel(rtl=True, sel='B2', cells=dict(cells, B2=15, D2=24, D3=19, D4=13, A5='المجموع', B5=29)); return s + H(p, 'B2', 2) + H(p, 'D2', 2) + H(p, 'B5', 2)

POP = {'A1': 'الدولة', 'B1': 'العاصمة', 'C1': 'سكان العاصمة', 'D1': 'سكان الدولة', 'A2': 'السعودية', 'B2': 'الرياض', 'A3': 'مصر', 'B3': 'القاهرة'}
def c_pop(k):
    if k == 1: return R(10, 10, 620, 374, '#f3f8fc', rx=12) + lbl(320, 170, '🌍', 80) + lbl(320, 260, 'أي قارة فيها أكبر عدد من السكان؟', 22, INK)
    if k == 2: return b_search(2)
    s, p = excel(rtl=True, cells=POP); return s + hl(*p['row1'], 2) + hl(p['A1'][0], p['A1'][1], 612 - 40, 22, 2)

def c_pop2(k):
    if k == 1: s, p = excel(rtl=True, cells=POP, sel='C2'); return s + H(p, 'A1', 2) + H(p, 'D1', 2)
    if k == 2:
        st = {r: {'b': True, 'bg': '#d3ecdc'} for r in ('A1', 'B1', 'C1', 'D1')}
        s, p = excel(rtl=True, cells=POP, styles=st); return s + H(p, 'B') + H(p, 'تعبئة')
    s, p = excel(rtl=True, cells=dict(POP, A4='المجموع', D2='35', D3='110', D4='145'), sel='D4', fx='=D2+D3'); return s + H(p, 'D4', 2)

# ---- الصوت والصور
def c_rec(k):
    if k == 1: return r_rec()
    return R(10, 10, 620, 374, '#f3f8fc', rx=12) + lbl(320, 170, '🎙️', 80) + lbl(320, 250, 'ميكروفون يعمل ومكان هادئ 🤫', 22, INK)
def c_recpractice(k):
    if k == 1: return r_stop()
    return r_list(3)
def c_media(k):
    if k == 1: return ph_folder()
    return ph_video(2)
def c_photoproj(k):
    if k == 1: return ph_folder()
    if k == 2: return ph_crop(1)
    return p_pic(3)

EXTRA = {
 ('g4-t1-u1-2', 'سطح المكتب'): (B, [L(c_desktop, i) for i in (1, 2, 3)]),
 ('g4-t1-u1-2', 'الملفات وأنواعها'): (B, [L(c_filetypes, i) for i in (1, 2)]),
 ('g4-t1-u1-3', 'إعدادات الحاسب'): (B, [L(c_settings, i) for i in (1, 2)]),
 ('g4-t1-u1-p', 'مشروع تنظيم سطح المكتب'): (B, [L(c_proj_desk, i) for i in (1, 2, 3, 4)]),
 ('g4-t1-u2-2', 'ماذا يعني تحرير النص؟'): (APP['word'], [L(c_edit, i) for i in (1, 2)]),
 ('g4-t1-u2-4', 'ما تنسيق الفقرة؟'): (APP['word'], [L(c_para, i) for i in (1, 2)]),
 ('g4-t1-u2-p', 'مشروع الوحدة'): (APP['word'], [L(c_wproj, i) for i in (1, 2, 3, 4)]),
 ('g4-t1-u3-1', 'ما الإنترنت؟'): (B, [L(c_internet, i) for i in (1, 2)]),
 ('g4-t1-u3-3', 'المعلومات الموثوقة'): (B, [L(c_reliable, i) for i in (1, 2, 3)]),
 ('g4-t1-u3-4', 'السلامة على الإنترنت'): (B, [L(c_safety, i) for i in (1, 2)]),
 ('g4-t1-u3-4', 'أخلاقيات التواصل'): (B, [L(c_ethics, i) for i in (1, 2, 3)]),
 ('g4-t1-u3-4', 'حماية معلوماتي'): (B, [L(c_privacy, i) for i in (1, 2, 3)]),
 ('g4-t1-u3-p', 'مشروع رحلة بحث آمنة'): (B, [L(c_safeproj, i) for i in (1, 2, 3, 4)]),
 ('g4-t2-u1-1', 'ما الشريحة والعرض التقديمي؟'): (APP['ppt'], [L(c_pptwhat, i) for i in (1, 2, 3)]),
 ('g4-t2-u1-2', 'لماذا نضيف الصور؟'): (APP['ppt'], [L(c_whypic, i) for i in (1, 2)]),
 ('g4-t2-u1-3', 'ما الانتقالات والحركة؟'): (APP['ppt'], [L(c_transwhat, i) for i in (1, 2)]),
 ('g4-t2-u1-4', 'نصائح للعرض الناجح'): (APP['ppt'], [L(c_tips, i) for i in (1, 2, 3)]),
 ('g4-t2-u1-p', 'مشروع الوحدة'): (APP['ppt'], [L(c_pproj, i) for i in (1, 2, 3, 4)]),
 ('g4-t2-u2-1', 'لماذا جداول البيانات؟'): (APP['excel'], [L(c_whyexcel, i) for i in (1, 2, 3)]),
 ('g4-t2-u2-2', 'ماذا سنفعل؟'): (APP['excel'], [L(c_xwhat, i) for i in (1, 2, 3)]),
 ('g4-t2-u2-2', 'تدريب: وجهات السفر'): (APP['excel'], [L(c_travel, i) for i in (1, 2, 3, 4)]),
 ('g4-t2-u2-p', 'مشروع سكان القارات'): (APP['excel'], [L(c_pop, i) for i in (1, 2, 3)]),
 ('g4-t2-u2-p', 'خطوات العمل'): (APP['excel'], [L(c_pop2, i) for i in (1, 2, 3)]),
 ('g4-t2-u3-1', 'التسجيل الصوتي'): (APP['rec'], [L(c_rec, i) for i in (1, 2)]),
 ('g4-t2-u3-1', 'تدريب: مقاطعي الصوتية'): (APP['rec'], [L(c_recpractice, i) for i in (1, 2)]),
 ('g4-t2-u3-2', 'عرض الصور والفيديو'): (B, [L(c_media, i) for i in (1, 2)]),
 ('g4-t2-u3-p', 'مشروع صور المنتخب'): (B, [L(c_photoproj, i) for i in (1, 2, 3)]),
}
