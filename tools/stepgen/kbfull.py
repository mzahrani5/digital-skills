# لوحة مفاتيح كاملة واقعية (عربي/إنجليزي) مع تمييز المفاتيح
from w11 import R, T, esc, HL, INK, MUTE

AR = dict(zip("QWERTYUIOP[]ASDFGHJKL;'ZXCVBNM,./", list('ضصثقفغعهخحجدشسيبلاتنمكطئءؤر') + ['لا'] + list('ىةوزظ')))
GROUP_COL = {'type': ('#d8f0c8', '#5aa53a'), 'special': ('#d6ecfb', '#2a86c9'), 'arrow': ('#fde3c8', '#e07b1a')}

def layout(x0=10, y0=14, u=27, rh=38):
    keys = []  # (id, label, x, y, w, h, group)
    kh = rh - 5
    # صف الوظائف
    y = y0
    keys.append(('Esc', 'Esc', x0, y, u, kh - 6, 'special'))
    fx = x0 + 2 * u
    for i in range(12):
        gx = fx + i * u + (i // 4) * u * .5
        keys.append((f'F{i+1}', f'F{i+1}', gx, y, u, kh - 6, 'fn'))
    y = y0 + rh - 2
    rows = [
        [('`', 1, 'type')] + [(c, 1, 'type') for c in '1234567890-='] + [('Backspace', 2, 'special')],
        [('Tab', 1.5, 'special')] + [(c, 1, 'type') for c in 'QWERTYUIOP[]'] + [('\\', 1.5, 'type')],
        [('Caps Lock', 1.75, 'special')] + [(c, 1, 'type') for c in "ASDFGHJKL;'"] + [('Enter', 2.25, 'special')],
        [('Shift', 2.25, 'special')] + [(c, 1, 'type') for c in 'ZXCVBNM,./'] + [('ShiftR', 2.75, 'special')],
        [('Ctrl', 1.5, 'special'), ('Win', 1.25, 'special'), ('Alt', 1.25, 'special'), ('Space', 6.5, 'special'), ('AltR', 1.25, 'special'), ('Menu', 1.25, 'special'), ('CtrlR', 2, 'special')],
    ]
    for r, row in enumerate(rows):
        x = x0
        for k, w, g in row:
            lab = {'ShiftR': 'Shift', 'AltR': 'Alt', 'CtrlR': 'Ctrl', 'Win': '⊞', 'Menu': '☰'}.get(k, k)
            keys.append((k, lab, x, y + r * rh, w * u, kh, g))
            x += w * u
    nx = x0 + 15.3 * u
    for i, k in enumerate(['Insert', 'Home', 'PgUp']): keys.append((k, k, nx + i * u, y, u, kh, 'nav'))
    for i, k in enumerate(['Delete', 'End', 'PgDn']): keys.append((k, {'Delete': 'Del'}.get(k, k), nx + i * u, y + rh, u, kh, 'special' if k == 'Delete' else 'nav'))
    keys.append(('Up', '↑', nx + u, y + 3 * rh, u, kh, 'arrow'))
    for i, (k, l) in enumerate([('Left', '←'), ('Down', '↓'), ('Right', '→')]): keys.append((k, l, nx + i * u, y + 4 * rh, u, kh, 'arrow'))
    px = x0 + 18.6 * u
    pad = [('NumLock', 'Num', 0, 0, 1, 1), ('N/', '/', 1, 0, 1, 1), ('N*', '*', 2, 0, 1, 1), ('N-', '-', 3, 0, 1, 1),
           ('N7', '7', 0, 1, 1, 1), ('N8', '8', 1, 1, 1, 1), ('N9', '9', 2, 1, 1, 1), ('N+', '+', 3, 1, 1, 2),
           ('N4', '4', 0, 2, 1, 1), ('N5', '5', 1, 2, 1, 1), ('N6', '6', 2, 2, 1, 1),
           ('N1', '1', 0, 3, 1, 1), ('N2', '2', 1, 3, 1, 1), ('N3', '3', 2, 3, 1, 1), ('NEnter', '⏎', 3, 3, 1, 2),
           ('N0', '0', 0, 4, 2, 1), ('N.', '.', 2, 4, 1, 1)]
    for k, l, c, r, w, h in pad: keys.append((k, l, px + c * u, y + r * rh, w * u, h * rh - 5, 'numpad'))
    return keys

def keyboard(hot=(), mode='ar', colors=False, x0=10, y0=14, u=27, rh=38, dim=True, numlock=False, label_hot=None):
    keys = layout(x0, y0, u, rh)
    xs = [k[2] + k[4] for k in keys]; ys = [k[3] + k[5] for k in keys]
    W = max(xs) - x0 + 16; Hh = max(ys) - y0 + 16
    s = R(x0 - 8, y0 - 8, W, Hh, '#2f3b45', rx=14)
    for kid, lab, x, y, w, h, g in keys:
        on = kid in hot
        if colors and g in GROUP_COL: f, st = GROUP_COL[g]; sw = 1.5
        else: f, st, sw = '#eef2f4', '#a9b6bd', 1
        if on: f, st, sw = '#fff1c2', HL, 3
        op = '1' if (on or not dim or not hot or colors) else '.55'
        s += f'<g opacity="{op}">' + R(x + 1.5, y + 1.5, w - 3, h - 3, f, st, sw, 5)
        if mode == 'ar' and kid in AR:
            s += T(x + w / 2, y + h / 2 + 7, AR[kid], 15, 'middle', w=700)
            s += T(x + 6, y + 12, kid, 8, 'start', rtl=False, fill=MUTE)
        else:
            fs = 9 if len(lab) > 5 else 10.5 if len(lab) > 2 else 13
            s += T(x + w / 2, y + h / 2 + 5, lab, fs, 'middle', rtl=False, w=700)
        if kid == 'NumLock' and numlock: s += f'<circle cx="{x+w-6}" cy="{y+7}" r="3" fill="#2ee06b"/>'
        if kid == 'Caps Lock' and 'caps' in (label_hot or ()): s += f'<circle cx="{x+8}" cy="{y+8}" r="3" fill="#2ee06b"/>'
        s += '</g>'
    return s, {k[0]: k[2:6] for k in keys}, (x0 - 8, y0 - 8, W, Hh)

def callout(x, y, w, title_ar, title_en, body, color=HL):
    s = R(x, y, w, 100, '#fff', color, 2.5, 14)
    s += T(x + w - 16, y + 32, title_ar, 20, 'start', w=800, fill=color)
    if title_en: s += T(x + 16, y + 32, title_en, 16, 'start', rtl=False, w=800, fill=MUTE)
    s += T(x + w - 16, y + 66, body, 15, 'start', w=600)
    return s

def mini_doc(x, y, w, h, lines, caret=None, ltr=False):
    s = R(x, y, w, h, '#fff', '#c6d0d6', 1.5, 6) + R(x, y, w, 18, '#185abd', rx=6) + R(x, y + 10, w, 8, '#185abd', rx=0) + T(x + w / 2, y + 13, 'Word', 9, 'middle', rtl=False, w=700, fill='#fff')
    yy = y + 44
    for L in lines:
        raw = '<' in L
        if ltr: s += T(x + 16, yy, L, 17, 'start', rtl=False, w=600, raw=raw)
        else: s += T(x + w - 16, yy, L, 17, 'start', w=600, raw=raw)
        yy += 28
    if caret:
        cx, cy = caret
        s += f'<line x1="{cx}" y1="{cy-17}" x2="{cx}" y2="{cy+4}" stroke="{INK}" stroke-width="2.2"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></line>'
    return s
