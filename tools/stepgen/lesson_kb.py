# درس لوحة المفاتيح (رابع ف١ و٢ د١): خطوات عميقة، كل نقرة شريحة
import sys; sys.path.insert(0, '/home/claude/work')
from w11 import *
from kbfull import keyboard, callout, mini_doc
from scenes import C, H, ck, DOC

def SV(body, h=392):
    return f'<svg viewBox="0 0 640 {h}" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI,Tajawal,sans-serif">' + R(2, 2, 636, h - 4, '#ffffff', '#d0d0d0', 2, 14) + body + '</svg>'

def kbscene(hot, ar_title, en_title, body, doc_lines=None, caret=None, colors=False, mode='ar', numlock=False, ltr=False, extra=''):
    k, kp, _ = keyboard(hot, mode=mode, colors=colors, numlock=numlock)
    s = k
    if doc_lines is not None:
        s += callout(250, 272, 378, ar_title, en_title, body) + mini_doc(12, 266, 226, 116, doc_lines, caret, ltr)
    else:
        s += callout(12, 272, 616, ar_title, en_title, body)
    return SV(s + extra)

# ===== الهدف ١: أجزاء لوحة المفاتيح =====
def legend():
    s = ''
    for i, (c, b, n) in enumerate([('#d8f0c8', '#5aa53a', 'مفاتيح الكتابة: الحروف والأرقام والرموز'), ('#d6ecfb', '#2a86c9', 'مفاتيح خاصة لكل منها وظيفة'), ('#fde3c8', '#e07b1a', 'مفاتيح الأسهم للتنقل')]):
        y = 282 + i * 34
        s += R(560, y - 18, 56, 24, c, b, 1.5, 5) + T(546, y, n, 16, 'start', w=700)
    return s

def kb_overview():
    k, kp, _ = keyboard((), colors=True)
    return SV(k + R(12, 266, 616, 116, '#fff', '#d0d0d0', 1.5, 12) + legend())

TYPE = [c for c in "`1234567890-=QWERTYUIOP[]\\ASDFGHJKL;'ZXCVBNM,./"]
S = [
 ('kb', dict(hot=(), ar_title='', en_title='', body=''), 'overview'),
]

def slides():
    out = []
    def add(goal, n, tot, title, text, detail, svg, tip=None, teacher=None):
        out.append(dict(goal=goal, n=n, tot=tot, title=title, text=text, detail=detail, svg=svg, tip=tip, teacher=teacher))
    G1 = 'الهدف ١: أجزاء لوحة المفاتيح'
    add(G1, 1, 9, 'لوحة <em>المفاتيح</em>', 'لوحة المفاتيح جهاز نكتب به النصوص والأرقام', 'لها ثلاثة أنواع من المفاتيح، ولكل نوع لون في الرسم', kb_overview(),
        'أشر إلى لوحة مفاتيح جهازك وابحث عن كل لون', 'اطلب من الطلاب لمس كل مجموعة على أجهزتهم.')
    add(G1, 2, 9, 'مفاتيح <em>الكتابة</em>', 'الحروف والأرقام والرموز في وسط اللوحة', 'كل مفتاح عليه حرف عربي وحرف إنجليزي',
        kbscene(tuple(TYPE), 'مفاتيح الكتابة', '', 'نضغطها لنكتب الحروف والأرقام', ['سلام ١٢٣'], (118, 310)),
        'الحرف العربي هو الكبير في وسط المفتاح')
    add(G1, 3, 9, 'مفتاح <em>الإدخال</em> Enter', 'ينشئ سطرًا جديدًا', 'نضغطه في نهاية الجملة لنبدأ سطرًا جديدًا',
        kbscene(('Enter',), 'إدخال', 'Enter', 'ينقل الكتابة إلى سطر جديد', ['أحب مدرستي', 'وأحب معلمي'], (96, 338)))
    add(G1, 4, 9, 'مفتاح <em>المسافة</em> Space', 'يضيف مسافة فارغة بين الكلمات', 'هو أطول مفتاح في اللوحة',
        kbscene(('Space',), 'مفتاح المسافة', 'Space', 'يضع مسافة بين كلمة وأخرى', ['أحب ␣ مدرستي'.replace('␣', '<tspan fill="#e2574c" font-weight="900">␣</tspan>')], (100, 310)))
    add(G1, 5, 9, 'مفتاح <em>التراجع</em> Backspace', 'يحذف الحرف الأخير قبل المؤشر', 'نستخدمه لتصحيح الخطأ مباشرة',
        kbscene(('Backspace',), 'التراجع', 'Backspace', 'يحذف الحرف الذي قبل المؤشر', ['مدرستي<tspan fill="#e2574c" text-decoration="line-through">ي</tspan>'], (126, 310)))
    add(G1, 6, 9, 'مفتاح <em>الحذف</em> Delete', 'يحذف الحرف الذي بعد المؤشر', 'يوجد فوق مفاتيح الأسهم ومكتوب عليه Del',
        kbscene(('Delete',), 'حذف', 'Delete', 'يحذف الحرف الذي بعد المؤشر', ['مد<tspan fill="#e2574c" text-decoration="line-through">د</tspan>رستي'], (156, 310)))
    add(G1, 7, 9, 'مفتاح <em>العالي</em> Shift', 'يكتب الحروف الإنجليزية الكبيرة والرموز العلوية', 'نضغطه مع الحرف في الوقت نفسه',
        kbscene(('Shift', 'ShiftR', 'A'), 'العالي', 'Shift', 'مع حرف إنجليزي يكتبه كبيرًا: A', ['Ali'], (78, 310), mode='en', ltr=True))
    add(G1, 8, 9, 'مفتاح <em>قفل الحروف الكبيرة</em>', 'Caps Lock يجعل كل الحروف الإنجليزية كبيرة', 'نضغطه مرة للتشغيل ومرة للإيقاف، ويضيء ضوؤه',
        kbscene(('Caps Lock',), 'قفل الحروف الكبيرة', 'Caps Lock', 'يكتب الحروف الإنجليزية كبيرة', ['ALI'], (78, 310), mode='en', ltr=True))
    add(G1, 9, 9, 'مفاتيح <em>الأسهم</em> وغيرها', 'الأسهم تحرك المؤشر، وCtrl وAlt وEsc مفاتيح خاصة', 'Ctrl تحكم، Alt تبديل، Esc خروج',
        kbscene(('Up', 'Down', 'Left', 'Right', 'Ctrl', 'CtrlR', 'Alt', 'AltR', 'Esc'), 'الأسهم ومفاتيح خاصة', '', '← ↑ → ↓ تحرك المؤشر · Ctrl تحكم · Alt تبديل · Esc خروج'))
    # ===== الهدف ٢: فتح وورد =====
    G2 = 'الهدف ٢: فتح برنامج وورد'
    d, p = desktop()
    add(G2, 1, 5, 'اضغط زر <em>بدء</em> Start', 'اضغط زر «بدء» Start في شريط المهام', 'شكله أربعة مربعات زرقاء أسفل الشاشة', SV(d + H(p, 'بدء') + ck(p, 'بدء')))
    d, p = desktop()
    lst = R(150, 60, 340, 280, '#f9f9fb', '#d9dde3', 1.5, 12) + T(470, 92, 'كل التطبيقات', 15, 'start', w=800)
    apps = [('A', 'الآلة الحاسبة', None), ('E', 'Excel', 'excel'), ('P', 'PowerPoint', 'ppt'), ('S', 'الإعدادات', None), ('W', 'Word', 'word')]
    for i, (_, n, a) in enumerate(apps):
        y = 124 + i * 42
        lst += (app_tile(432, y - 15, 24, a) if a else R(432, y - 15, 24, 24, '#c9d6e3', rx=5)) + (T(420, y + 3, n, 14, 'end', rtl=False, w=600) if n.isascii() else T(420, y + 3, n, 14, 'start', w=600))
    lst += R(478, 104, 7, 226, '#e3e3e3', rx=3) + R(478, 210, 7, 80, '#8a8a8a', rx=3) + T(500, 260, '⬇', 22, 'middle', rtl=False, fill=HL, w=800) + hl(476, 202, 11, 96, 5)
    add(G2, 2, 5, 'مرّر <em>الشريط الجانبي</em> للأسفل', 'مرّر الشريط الجانبي إلى الأسفل لترى كل البرامج', 'البرامج مرتبة حسب الحروف', SV(d + lst))
    lst2 = lst.replace(hl(476, 202, 11, 96, 5), '') + hl(160, 124 + 4 * 42 - 22, 330, 36) + click(400, 124 + 4 * 42 - 4)
    add(G2, 3, 5, 'اضغط أيقونة <em>Word</em>', 'اضغط على أيقونة Word (وورد)', 'لونها أزرق وعليها حرف W', SV(d + lst2), 'انتظر قليلًا حتى يفتح البرنامج')
    s = window('Word', APP['word']) + R(510, 30, 120, 354, '#185abd', rx=0)
    for i, n in enumerate(['🏠 الرئيسية', '📄 جديد', '📂 فتح']): s += T(616, 70 + i * 40, n, 14, 'start', w=600, fill='#fff')
    s += T(490, 70, 'صباح الخير', 22, 'start', w=700)
    for i, n in enumerate(['مستند فارغ', 'رسالة', 'سيرة ذاتية']):
        x = 420 - i * 140
        s += R(x, 96, 100, 128, '#fff', '#c9c9c9', 1.2, 4)
        if i: s += R(x + 14, 116, 72, 6, '#bbb', rx=2) + R(x + 14, 132, 60, 4, '#ddd', rx=2) + R(x + 14, 142, 66, 4, '#ddd', rx=2)
        s += T(x + 50, 244, n, 14, 'middle', w=700 if i == 0 else 500)
    s += T(470, 262, 'Blank document', 11, 'middle', rtl=False, fill=MUTE)
    add(G2, 4, 5, 'اضغط <em>مستند فارغ</em>', 'يفتح البرنامج، اضغط «مستند فارغ» Blank document', 'لإنشاء مستند جديد نكتب فيه', SV(s + hl(420, 96, 100, 172) + click(470, 160)))
    s, p = word()
    add(G2, 5, 5, 'المستند <em>جاهز</em> للكتابة', 'تظهر صفحة بيضاء فيها مؤشر يومض', 'المؤشر هو مكان ظهور ما تكتبه',
        SV(s + doc_page([''], caret=(466, 182)) + hl(452, 160, 28, 30) + T(330, 180, 'المؤشر الوامض ←', 16, 'middle', w=800, fill=HL)))
    # ===== الهدف ٣: كتابة الأرقام والحروف =====
    G3 = 'الهدف ٣: كتابة الأرقام والحروف'
    s, p = word()
    add(G3, 1, 5, 'اضغط على <em>الصفحة البيضاء</em>', 'باستخدام الفأرة اضغط على الصفحة البيضاء مرة واحدة', 'حتى يظهر المؤشر وتبدأ الكتابة', SV(s + doc_page([''], caret=(466, 182)) + click(380, 250)))
    k, kp, _ = keyboard(tuple('54321'), mode='ar')
    add(G3, 2, 5, 'اكتب الأرقام <em>54321</em>', 'اكتب الأرقام 54321 من صف الأرقام العلوي', 'مثل عمرك أو عدد الطلبة في صفك',
        SV(k + mini_doc(12, 266, 300, 116, ['54321'], (176, 310), ltr=True) + callout(324, 272, 304, 'صف الأرقام', '', 'أعلى حروف الكتابة')))
    k, kp, _ = keyboard(('NumLock', 'N5', 'N4', 'N3', 'N2', 'N1'), mode='ar', numlock=True)
    add(G3, 3, 5, 'لوحة <em>الأرقام</em> و Num Lock', 'يمكن الكتابة بمفاتيح الأرقام في الجزء الأيمن من اللوحة', 'اضغط Num Lock وتأكد أن ضوءه يعمل',
        SV(k + mini_doc(12, 266, 300, 116, ['54321'], (176, 310), ltr=True) + callout(324, 272, 304, 'Num Lock', '', 'يشغّل لوحة الأرقام، ويضيء ضوؤه')))
    k, kp, _ = keyboard(('L', 'V', 'H', 'F', 'G'), mode='ar')
    add(G3, 4, 5, 'اكتب <em>مرحبا</em> بالعربية', 'اضغط على الصفحة ثم اكتب الحروف: م ر ح ب ا', 'كل حرف تضغطه يظهر عند المؤشر',
        SV(k + mini_doc(12, 266, 300, 116, ['مرحبا'], (230, 310)) + callout(324, 272, 304, 'مرحبا', '', 'م ر ح ب ا: خمسة مفاتيح')), 'تأكد أن لغة الكتابة عربي (ع) في شريط المهام')
    k, kp, _ = keyboard(('Enter',), mode='ar')
    add(G3, 5, 5, 'اضغط <em>Enter</em> لسطر جديد', 'اضغط Enter في نهاية الكلمة لتبدأ الكتابة في سطر جديد', 'ويمكنك عمل قائمة مثل أسماء أصدقائك',
        SV(k + mini_doc(12, 266, 300, 116, ['أحمد', 'خالد', 'سعد'], (250, 366)) + callout(324, 272, 304, 'Enter', '', 'كل اسم في سطر = قائمة')))
    # ===== الهدف ٤: الكتابة بالإنجليزية =====
    G4 = 'الهدف ٤: الكتابة باللغة الإنجليزية'
    s, p = word()
    add(G4, 1, 4, 'افتح <em>مستندًا جديدًا</em>', 'افتح مستندًا جديدًا في وورد', 'المؤشر يبدأ من اليمين لأن الكتابة عربية', SV(s + doc_page([''], caret=(466, 182)) + hl(452, 160, 28, 30)))
    rib = [('خط', 78, dropdown('Arial')), ('حجم', 40, dropdown('16')), ('B', 29, ico('B', 17)), ('I', 29, ico('I', 17, extra='font-style="italic"')), ('U', 29, ico('U', 17, extra='text-decoration="underline"')), '|',
           ('تعداد', 31, bullets_icon()), ('يمين', 27, align_icon('R')), ('وسط', 27, align_icon('C')), ('يسار', 27, align_icon('L')), '|',
           ('rtl', 40, ico('¶←', 15, sub='يمين لليسار')), ('ltr', 40, ico('→¶', 15, sub='يسار لليمين'))]
    s, p = word(ribbon=rib)
    x1 = p['ltr'][0]; x0 = p['تعداد'][0] + p['تعداد'][2]
    add(G4, 2, 4, 'زر <em>اتجاه النص</em> من اليسار لليمين', 'الشريط الرئيسي Home ← قسم فقرة ← زر اتجاه النص من اليسار لليمين', 'Left-To-Right Text Direction',
        SV(s + doc_page([''], caret=(466, 182)) + H(p, 'الشريط الرئيسي') + H(p, 'ltr') + ck(p, 'ltr') + T(x1 + 20, 142, 'قسم فقرة', 12, 'middle', w=800, fill=HL)))
    add(G4, 3, 4, 'المؤشر ينتقل <em>لليسار</em>', 'يتغير موضع المؤشر ويبدأ من الجانب الأيسر', 'لأن الإنجليزية تُكتب من اليسار لليمين',
        SV(s + doc_page([''], caret=(174, 182)) + hl(160, 160, 28, 30) + T(300, 180, '→ المؤشر صار هنا', 16, 'middle', w=800, fill=HL) + H(p, 'ltr')))
    k, kp, _ = keyboard(('Alt', 'Shift', 'H', 'E', 'L', 'O'), mode='en')
    lang = R(548, 300, 40, 32, '#fff', '#999', 1.2, 5) + T(568, 322, 'ع', 16, 'middle', w=800) + T(530, 322, '←', 20, 'middle', rtl=False, w=800, fill=HL) + R(470, 300, 46, 32, '#fff1c2', HL, 2, 5) + T(493, 322, 'ENG', 13, 'middle', rtl=False, w=800)
    add(G4, 4, 4, 'Alt + Shift ثم اكتب <em>hello</em>', 'اضغط باستمرار على Alt ثم اضغط Shift لتصبح اللغة إنجليزية', 'ثم اكتب كلمة hello',
        SV(k + mini_doc(12, 266, 300, 116, ['hello'], (82, 310), ltr=True) + R(324, 272, 304, 100, '#fff', HL, 2.5, 14) + T(612, 296, 'تتغير لغة الكتابة', 15, 'start', w=800, fill=HL) + lang + T(420, 322, 'Alt + Shift', 14, 'middle', rtl=False, w=800)),
        'لإرجاع العربية اضغط Alt + Shift مرة أخرى')
    return out

GOALS = ['أجزاء لوحة المفاتيح', 'فتح برنامج وورد', 'كتابة الأرقام والحروف', 'الكتابة باللغة الإنجليزية']
