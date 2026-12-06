import re, sys, glob
sys.path.insert(0, '/home/claude/work')
from scenes import *
B = '#0f6cbd'
L = lambda f, *a: (lambda: f(*a))
M = {
 ('g4-t1-u1-2', 'الخطوة ١: إنشاء ملف'): (B, [d_word_icon, d_file_save, d_save_dialog]),
 ('g4-t1-u1-2', 'الخطوة ٢: فتح الملف وحذفه'): (B, [d_dblclick, d_delete]),
 ('g4-t1-u1-2', 'الخطوة ٣: المجلدات'): (B, [d_folder_concept, d_new_folder, d_rename]),
 ('g4-t1-u1-2', 'الخطوة ٤: نقل المجلد ونسخه'): (B, [d_select_cut, d_paste]),
 ('g4-t1-u1-2', 'الخطوة ٥: استخدام البرامج والمساعدة'): (B, [d_start_app, d_help, d_close]),
 ('g4-t1-u1-3', 'الخطوة ١: التاريخ والوقت'): (B, [d_clock, d_clock_menu, d_calendar]),
 ('g4-t1-u1-3', 'الخطوة ٢: إعدادات الشاشة'): (B, [s_display_nav, L(s_resolution, False), L(s_resolution, True)]),
 ('g4-t1-u1-3', 'الخطوة ٣: مظهر سطح المكتب'): (B, [L(s_personal, 'nav'), L(s_personal, 'bg'), L(s_personal, 'sound')]),
 ('g4-t1-u2-1', 'الخطوة ١: فتح وورد'): (APP['word'], [d_word_icon, w_blank, w_caret]),
 ('g4-t1-u2-1', 'الخطوة ٢: كتابة الأرقام'): (APP['word'], [L(w_numbers, 1), L(w_numbers, 2), L(w_numbers, 3)]),
 ('g4-t1-u2-1', 'الخطوة ٣: الكتابة بالعربية'): (APP['word'], [L(w_lang, 'ar'), L(w_lang, 'type'), L(w_lang, 'enter')]),
 ('g4-t1-u2-1', 'الخطوة ٤: الكتابة بالإنجليزية'): (APP['word'], [L(w_lang, 'alt'), L(w_lang, 'en'), L(w_lang, 'back')]),
 ('g4-t1-u2-2', 'الخطوة ١: الحذف'): (APP['word'], [w_backspace, w_caret_place]),
 ('g4-t1-u2-2', 'الخطوة ٢: المسافات والأسهم'): (APP['word'], [w_space, w_arrows, w_mouse_place]),
 ('g4-t1-u2-2', 'الخطوة ٣: تحديد النص'): (APP['word'], [L(w_select, 'drag'), L(w_select, 'shift'), L(w_select, 'all')]),
 ('g4-t1-u2-2', 'الخطوة ٤: حذف النص المحدد'): (APP['word'], [L(w_replace, 1), L(w_replace, 2)]),
 ('g4-t1-u2-2', 'الخطوة ٥: الحروف الكبيرة والرموز'): (APP['word'], [L(w_caps, 'shift'), L(w_caps, 'caps'), L(w_caps, 'punct')]),
 ('g4-t1-u2-3', 'الخطوة ١: تظليل النص'): (APP['word'], [w_fmt_select, w_fontgroup]),
 ('g4-t1-u2-3', 'الخطوة ٢: غامق ومائل ومسطر'): (APP['word'], [L(w_biu, 1), L(w_biu, 2)]),
 ('g4-t1-u2-3', 'الخطوة ٣: الخط والحجم واللون'): (APP['word'], [L(w_font, 1), L(w_font, 2), L(w_font, 3)]),
 ('g4-t1-u2-3', 'الخطوة ٤: بحث وتراجع وتكبير'): (APP['word'], [L(w_shortcut, 'F'), L(w_shortcut, 'Z'), L(w_shortcut, 'S')]),
 ('g4-t1-u2-4', 'الخطوة ١: المحاذاة'): (APP['word'], [L(w_para, 'caret'), L(w_para, 'align')]),
 ('g4-t1-u2-4', 'الخطوة ٢: الحدود والتظليل'): (APP['word'], [L(w_para, 'border'), L(w_para, 'shade')]),
 ('g4-t1-u2-4', 'الخطوة ٣: التعداد والترقيم'): (APP['word'], [L(w_para, 'bullets'), L(w_para, 'end')]),
 ('g4-t1-u2-4', 'الخطوة ٤: إدراج رمز'): (APP['word'], [L(w_symbol, 1), L(w_symbol, 2)]),
 ('g4-t1-u3-1', 'الخطوة ١: فتح المتصفح'): (B, [b_icon, b_type_url, b_home]),
 ('g4-t1-u3-1', 'الخطوة ٢: التنقل داخل الصفحة'): (B, [b_scroll, b_link, b_back]),
 ('g4-t1-u3-2', 'أدوات المتصفح'): (B, [L(b_tools, 1), L(b_tools, 2)]),
 ('g4-t1-u3-2', 'الخطوة ١: البحث بمحرك البحث'): (B, [L(b_search, 1), L(b_search, 2), L(b_search, 3)]),
 ('g4-t1-u3-2', 'الخطوة ٢: اختيار النتيجة'): (B, [L(b_results, 1), L(b_results, 2), L(b_results, 3)]),
 ('g4-t1-u3-3', 'الخطوة ١: التحقق من المصدر'): (B, [L(b_source, 1), L(b_source, 2), L(b_source, 3)]),
 ('g4-t1-u3-3', 'الخطوة ٢: نسخ المعلومات'): (B, [L(b_copy, 1), L(b_copy, 2), L(b_copy, 3)]),
 ('g4-t2-u1-1', 'الخطوة ١: كتابة شريحة العنوان'): (APP['ppt'], [L(p_title, 1), L(p_title, 2), L(p_title, 3)]),
 ('g4-t2-u1-1', 'الخطوة ٢: إضافة شريحة جديدة'): (APP['ppt'], [L(p_newslide, 1), L(p_newslide, 2), L(p_newslide, 3)]),
 ('g4-t2-u1-1', 'الخطوة ٣: تخطيط الشريحة'): (APP['ppt'], [L(p_layout, 1), L(p_layout, 2), L(p_layout, 3)]),
 ('g4-t2-u1-1', 'الخطوة ٤: التصميم والخلفية'): (APP['ppt'], [L(p_design, 1), L(p_design, 2), L(p_design, 3)]),
 ('g4-t2-u1-1', 'الخطوة ٥: إضافة المحتوى'): (APP['ppt'], [L(p_content, 1), L(p_content, 2), L(p_content, 3)]),
 ('g4-t2-u1-1', 'الخطوة ٦: مربع النص وWordArt'): (APP['ppt'], [L(p_textbox, 1), L(p_textbox, 2), L(p_textbox, 3)]),
 ('g4-t2-u1-1', 'الخطوة ٧: الحفظ وفتح عرض'): (APP['ppt'], [L(p_save, 1), L(p_save, 2), L(p_save, 3)]),
 ('g4-t2-u1-2', 'الخطوة ١: إدراج صورة من الجهاز'): (APP['ppt'], [L(p_pic, 1), L(p_pic, 2), L(p_pic, 3)]),
 ('g4-t2-u1-2', 'الخطوة ٢: صور من الإنترنت'): (APP['ppt'], [L(p_online, 1), L(p_online, 2), L(p_online, 3)]),
 ('g4-t2-u1-2', 'الخطوة ٣: تغيير الحجم والنقل'): (APP['ppt'], [L(p_resize, 1), L(p_resize, 2), L(p_resize, 3)]),
 ('g4-t2-u1-2', 'الخطوة ٤: تدوير الصورة'): (APP['ppt'], [L(p_rotate, 1), L(p_rotate, 2), L(p_rotate, 3)]),
 ('g4-t2-u1-2', 'الخطوة ٥: نمط الصورة'): (APP['ppt'], [L(p_style, 1), L(p_style, 2), L(p_style, 3)]),
 ('g4-t2-u1-3', 'الخطوة ١: إضافة انتقال'): (APP['ppt'], [L(p_trans, 1), L(p_trans, 2), L(p_trans, 3)]),
 ('g4-t2-u1-3', 'الخطوة ٢: ضبط التوقيت'): (APP['ppt'], [L(p_timing, 1), L(p_timing, 2), L(p_timing, 3)]),
 ('g4-t2-u1-3', 'الخطوة ٣: تأثيرات الحركة'): (APP['ppt'], [L(p_anim, 1), L(p_anim, 2), L(p_anim, 3)]),
 ('g4-t2-u1-3', 'خطوات المعاينة والتنفيذ'): (APP['ppt'], [L(p_anim_tips, 1), L(p_anim_tips, 2), L(p_anim_tips, 3)]),
 ('g4-t2-u1-4', 'إدراج فيديو'): (APP['ppt'], [L(p_video, 1), L(p_video, 2), L(p_video, 3)]),
 ('g4-t2-u1-4', 'عرض الشرائح'): (APP['ppt'], [L(p_show, 1), L(p_show, 2), L(p_show, 3)]),
 ('g4-t2-u1-4', 'ترتيب الشرائح'): (APP['ppt'], [L(p_sort, 1), L(p_sort, 2), L(p_sort, 3)]),
 ('g4-t2-u1-4', 'ملاحظات المتحدث'): (APP['ppt'], [L(p_notes, 1), L(p_notes, 2), L(p_notes, 3)]),
 ('g4-t2-u2-1', 'الخطوة ١: فتح إكسل'): (APP['excel'], [L(x_start, 1), L(x_start, 2), L(x_start, 3)]),
 ('g4-t2-u2-1', 'أجزاء جدول البيانات'): (APP['excel'], [L(x_parts, 1), L(x_parts, 2), L(x_parts, 3)]),
 ('g4-t2-u2-1', 'عنوان الخلية'): (APP['excel'], [L(x_addr, 1), L(x_addr, 2), L(x_addr, 3)]),
 ('g4-t2-u2-1', 'الخطوة ٢: التنقل بين الخلايا'): (APP['excel'], [L(x_nav, 1), L(x_nav, 2), L(x_nav, 3)]),
 ('g4-t2-u2-2', 'الخطوة ١: اتجاه ورقة العمل'): (APP['excel'], [L(x_dir, 1), L(x_dir, 2), L(x_dir, 3)]),
 ('g4-t2-u2-2', 'الخطوة ٢: كتابة النص'): (APP['excel'], [L(x_text, 1), L(x_text, 2), L(x_text, 3)]),
 ('g4-t2-u2-2', 'الخطوة ٣: كتابة الأرقام'): (APP['excel'], [L(x_nums, 1), L(x_nums, 2), L(x_nums, 3)]),
 ('g4-t2-u2-2', 'الخطوة ٤: الصيغ والعمليات'): (APP['excel'], [L(x_formula, 1), L(x_formula, 2), L(x_formula, 3), L(x_formula, 4)]),
 ('g4-t2-u2-2', 'الخطوة ٥: عرض العمود'): (APP['excel'], [L(x_width, 1), L(x_width, 2), L(x_width, 3)]),
 ('g4-t2-u2-2', 'الخطوة ٦: التنسيق'): (APP['excel'], [L(x_format, 1), L(x_format, 2), L(x_format, 3), L(x_format, 4)]),
 ('g4-t2-u3-1', 'الخطوة ١: بدء التسجيل'): (APP['rec'], [r_open, r_rec, r_stop]),
 ('g4-t2-u3-1', 'الخطوة ٢: التشغيل والمشاركة'): (APP['rec'], [L(r_list, 1), L(r_list, 2), L(r_list, 3)]),
 ('g4-t2-u3-2', 'الخطوة ١: عرض الصور'): (B, [ph_folder, ph_arrows]),
 ('g4-t2-u3-2', 'الخطوة ٢: تشغيل الفيديو'): (B, [L(ph_video, 1), L(ph_video, 2), L(ph_video, 3)]),
 ('g4-t2-u3-3', 'الخطوة ١: افتح الصورة للتحرير'): (B, [L(ph_edit, 1), L(ph_edit, 2)]),
 ('g4-t2-u3-3', 'الخطوة ٢: التدوير'): (B, [L(ph_rot, 1), L(ph_rot, 2)]),
 ('g4-t2-u3-3', 'الخطوة ٣: القص'): (B, [L(ph_crop, 1), L(ph_crop, 2)]),
 ('g4-t2-u3-3', 'الخطوة ٤: تحسين الإضاءة'): (B, [L(ph_light, 1), L(ph_light, 2)]),
 ('g4-t2-u3-4', 'الخطوة ١: تطبيق مرشح'): (B, [L(ph_filter, 1), L(ph_filter, 2), L(ph_filter, 3)]),
 ('g4-t2-u3-4', 'الخطوة ٢: الألوان والإضاءة'): (B, [L(ph_color, 1), L(ph_color, 2)]),
}

def strip(x): return re.sub('<[^>]+>', '', x)

def cap_size(t):
    return max(13, min(18, int(1000 / max(1, len(t)))))

def frame(color, n, step, body):
    from w11 import R as RR, T as TT
    d = '١٢٣٤٥٦'[n - 1]
    sz = cap_size(step)
    cap = RR(14, 394, 612, 56, '#fff8e6', '#f5b400', 2, 12) + f'<circle cx="598" cy="422" r="18" fill="{color}"/>' + TT(598, 429, d, 20, 'middle', w=700, fill='#fff') + TT(570, 428, step, sz, 'start', w=700)
    return svg(body + cap)

def slides_of(path):
    s = open(path).read()
    return s, re.findall(r'<section class="sl[^"]*">.*?</section>', s, re.S)

def gen(deck, sec):
    h = strip(re.search(r'<h2>(.*?)</h2>', sec).group(1))
    key = (deck, h)
    if key not in M: return None
    color, fns = M[key]
    steps = [strip(re.sub(r'<small.*?</small>', '', x)) for x in re.findall(r'<b class="n">.</b><span>(.*?)</span></div>', sec)]
    steps = [re.sub(r'\s+', ' ', x).strip() for x in steps]
    assert len(steps) == len(fns), (key, len(steps), len(fns))
    return [frame(color, i + 1, st, fn()) for i, (st, fn) in enumerate(zip(steps, fns))], steps, h

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'preview':
        out = []; done = set()
        for f in sorted(glob.glob('/home/claude/digital-skills/decks/g4-*.html')):
            deck = f.split('/')[-1][:-5]
            s, secs = slides_of(f)
            for sec in secs:
                if 'vzp' not in sec: continue
                r = gen(deck, sec)
                if not r: continue
                svgs, steps, h = r; done.add((deck, h))
                out.append((deck, h, svgs))
        missing = set(M) - done
        print('slides', len(out), 'frames', sum(len(x[2]) for x in out), 'missing', missing)
        import json
        # صفحات معاينة: كل صفحة 4 شرائح
        for pi in range(0, len(out), 4):
            html = '<html dir="rtl"><body style="margin:0;background:#ddd;font-family:Tajawal">'
            for deck, h, svgs in out[pi:pi + 4]:
                html += f'<div style="padding:4px 8px;font:700 14px Tajawal">{deck} — {h}</div><div style="display:flex;gap:6px;padding:0 6px 8px">'
                for sv in svgs: html += f'<div style="width:400px;flex:none">{sv}</div>'
                html += '</div>'
            open(f'/home/claude/work/pv/p{pi//4:02d}.html', 'w').write(html + '</body></html>')

def apply():
    n = 0; files = 0
    for f in sorted(glob.glob('/home/claude/digital-skills/decks/g4-*.html')):
        deck = f.split('/')[-1][:-5]
        s, secs = slides_of(f)
        changed = False
        for sec in secs:
            if 'vzp' not in sec: continue
            r = gen(deck, sec)
            if not r: continue
            svgs = r[0]
            a = sec.index('<div class="vzp"'); a = sec.index('>', a) + 1
            b = sec.index('<div class="note">')
            assert sec[a:b].endswith('</div></div>')
            inner = ''.join(f'<div class="vz{" on" if i == 0 else ""}">{sv}</div>' for i, sv in enumerate(svgs))
            new = sec[:a] + inner + '</div></div>' + sec[b:]
            assert s.count(sec) == 1
            s = s.replace(sec, new); n += 1; changed = True
        if changed: open(f, 'w').write(s); files += 1
    print('replaced', n, 'in', files)

if __name__ == '__main__' and sys.argv[1] == 'apply': apply()
