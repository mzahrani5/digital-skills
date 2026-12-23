/* صفحة تدريب الاختبارات المركزية. الأسئلة في bank.js، ومفتاح الإظهار والإخفاء في لوحة التحكم. */
(() => {
const BANK = window.BANK, app = document.getElementById('app');
const API = 'https://vmexqibomkusfghgavmz.supabase.co/rest/v1/rpc/exams_open', KEY = 'sb_publishable_d-SQVl-OckC7FyaEiTE9dg_naUN5aSs';
const LET = ['أ', 'ب', 'ج', 'د'], MOCK_N = 15;
const TIPS = {
  math: 'اطلب من ابنك أن يشرح لك خطوات الحل بصوته، فالشرح يكشف موضع الخطأ.',
  science: 'اربط السؤال بشيء في البيت: ما المنتج والمستهلك في وجبتنا اليوم؟',
  arabic: 'اقرأ النص مع ابنك مرة بصوت مسموع، ثم اطلب منه الدليل على إجابته.'
};
const ar = n => String(n).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
/** صيغة المعدود: ٣–١٠ أسئلة، و١١ فأكثر سؤالًا */
const count = n => n === 1 ? 'سؤال واحد' : n === 2 ? 'سؤالان' : n % 100 >= 3 && n % 100 <= 10 ? `${ar(n)} أسئلة` : `${ar(n)} سؤالًا`;
const h = (tag, attrs, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...kids.flat().filter(k => k != null && k !== false));
  return e;
};
/** يمنع انكسار المعادلة القصيرة على سطرين */
const solid = s => s.replace(/[٠-٩٬]+ [−+×÷] [٠-٩٬]+ = [٠-٩٬]+/g, m => m.replace(/ /g, '\u00a0'));
const mix = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const load = () => { try { return JSON.parse(localStorage.getItem('mz:exams4')) || {}; } catch { return {}; } };
const save = (k, v) => { try { const s = load(); s[k] = v; localStorage.setItem('mz:exams4', JSON.stringify(s)); } catch {} };

/* ---------- الأشكال ---------- */
const svg = (w, ht, body, label) => { const d = h('div', {}); d.innerHTML = `<svg viewBox="0 0 ${w} ${ht}" role="img" aria-label="${label}">${body}</svg>`; return d.firstChild; };
function chart(f) {
  const data = f.bar || f.line, W = 360, H = 240, base = 195, top = 36, line = !!f.line;
  const min = line ? Math.min(...data.map(d => d[1])) - 4 : 0, max = Math.max(...data.map(d => d[1])), slot = W / data.length;
  const x = i => W - slot * (i + .5), y = v => base - (v - min) / (max - min) * (base - top); // الترتيب من اليمين
  let s = `<path d="M8 ${base}H${W - 8}" stroke="var(--muted)" stroke-width="2"/>`;
  if (line) s += `<polyline points="${data.map((d, i) => x(i) + ',' + y(d[1])).join(' ')}" fill="none" stroke="var(--c)" stroke-width="5" stroke-linejoin="round"/>`;
  data.forEach(([name, v], i) => {
    s += line ? `<circle cx="${x(i)}" cy="${y(v)}" r="8" fill="var(--c)"/>` : `<rect x="${x(i) - 26}" y="${y(v)}" width="52" height="${base - y(v)}" rx="7" fill="var(--c)"/>`;
    s += `<text x="${x(i)}" y="${y(v) - 13}" text-anchor="middle" font-size="21" font-weight="700">${ar(v)}</text><text x="${x(i)}" y="${base + 30}" text-anchor="middle" font-size="19">${name}</text>`;
  });
  return svg(W, H, s, `${f.cap}: ${data.map(d => d[0] + ' ' + ar(d[1])).join('، ')}`);
}
function figure(f) {
  if (!f) return null;
  if (f.text) return h('div', { class: 'fig pas' }, f.text);
  const cap = f.cap && h('figcaption', {}, f.cap);
  if (f.table) return h('figure', { class: 'fig' }, h('table', {}, f.table.map(r => h('tr', {}, r.map((c, i) => h(i ? 'td' : 'th', i ? {} : { scope: 'row' }, c))))), cap);
  if (f.chain) return h('figure', { class: 'fig' }, h('div', { class: 'chain' }, f.chain.flatMap((c, i) => i ? ['←', h('span', {}, c)] : [h('span', {}, c)])), cap);
  return h('figure', { class: 'fig' }, chart(f), cap);
}

/* ---------- عناصر مشتركة ---------- */
const show = (...kids) => { app.replaceChildren(...kids.flat().filter(Boolean)); window.scrollTo(0, 0); };
const paint = s => { const r = document.documentElement.style; ['--c', '--soft', '--cink'].forEach(p => r.removeProperty(p)); if (!s) return; r.setProperty('--c', s.color); r.setProperty('--soft', s.soft); r.setProperty('--cink', matchMedia('(prefers-color-scheme:dark)').matches ? s.soft : s.color); };
const topBar = (href, label, side) => h('nav', { class: 'top' }, h('a', { href }, '→ ' + label), h('span', {}, side || 'الصف الرابع · الفصل الأول'));
const progress = (i, n, label) => h('div', { class: 'prog' }, h('div', { class: 'bar', role: 'progressbar', 'aria-valuemin': 0, 'aria-valuemax': n, 'aria-valuenow': i }, h('i', { style: `width:${i / n * 100}%` })), h('span', {}, label));
/** يخلط الخيارات ويحفظ موضع الصحيح */
const deal = (q, unit) => ({ text: q[0], right: q[1], opts: mix(q.slice(1, 5)), why: q[5], fig: q[6], unit });
const doneUnits = k => BANK[k].units.filter((u, i) => load()[`${k}/${i}`]).length;

/* ---------- الصفحة الأولى ---------- */
function home() {
  paint();
  show(topBar('/', 'موقع المهارات الرقمية'),
    h('h1', {}, 'تدريب الاختبارات المركزية'),
    h('p', { class: 'lead' }, 'للصف الرابع، الفصل الدراسي الأول. اختر المادة وابدأ بقسم واحد.'),
    h('div', { class: 'subs' }, Object.entries(BANK).map(([k, s]) => {
      const n = allSets(s).reduce((a, u) => a + u.q.length, 0), d = doneUnits(k);
      return h('a', { class: 'sub', href: '#' + k, style: `--c:${s.color}` }, h('span', { class: 'em', 'aria-hidden': 'true' }, s.icon), h('b', {}, s.name),
        h('small', {}, d ? `أنهيت ${ar(d)} من ${ar(s.units.length)}` : `${count(n)} مع شرح الإجابات`), h('span', { class: 'go' }, d ? 'أكمل التدريب' : 'ابدأ التدريب'));
    })),
    h('section', { class: 'box' }, h('h2', {}, 'لولي الأمر'), h('ul', {}, h('li', {}, 'يكفي قسم واحد في اليوم، نحو ١٠ دقائق.'), h('li', {}, 'بعد إنهاء أقسام المادة، يجرّب ابنك الاختبار التجريبي وحده.'), h('li', {}, 'راجعا معًا الأسئلة التي أخطأ فيها، ففي كل سؤال شرح قصير.'))),
    h('p', { class: 'foot' }, 'أسئلة تدريبية محاكية لأسلوب الاختبارات، وليست أسئلة رسمية. يُحفظ التقدم على هذا الجهاز فقط.'));
}

const hotSet = s => ({ t: 'أسئلة متوقعة', q: s.hot });
const allSets = s => [...s.units, hotSet(s)];

/* ---------- صفحة المادة ---------- */
function subject(k) {
  const s = BANK[k], st = load(), best = st[k + '/mock']; paint(s);
  const note = h('p', { role: 'status', class: 'lead' });
  const copy = async (text, msg) => { try { await navigator.clipboard.writeText(text); note.textContent = msg; } catch { note.textContent = 'تعذّر النسخ من هذا المتصفح.'; } };
  const forTeams = () => allSets(s).map(u => `${u.t}\n\n` + u.q.map((q, i) => { const o = mix(q.slice(1, 5)), f = q[6]; return `${ar(i + 1)}. ${q[0]}${figText(f)}\n${o.map((x, j) => `${LET[j]}) ${x}`).join('\n')}\nالإجابة: ${LET[o.indexOf(q[1])]}`; }).join('\n\n')).join('\n\n');
  show(topBar('#', 'كل المواد'),
    h('div', { class: 'hd' }, h('span', { class: 'em', 'aria-hidden': 'true' }, s.icon), h('h1', {}, s.name)),
    h('p', { class: 'lead' }, 'ابدأ من القسم الأول. في كل قسم سؤال تمهيدي ومثال محلول ثم تدريب.'),
    h('ol', { class: 'units' }, s.units.map((u, i) => { const r = st[`${k}/${i}`]; return h('li', {}, h('a', { class: 'unit' + (r ? ' dn' : ''), href: `#${k}-${i + 1}` }, h('span', { class: 'no', 'aria-hidden': 'true' }, ar(i + 1)), h('span', { class: 'tx' }, h('b', {}, u.t), h('small', {}, r ? `آخر نتيجة: ${ar(r[0])} من ${ar(r[1])}` : count(u.q.length))))); })),
    h('a', { class: 'unit hot' + (st[k + '/hot'] ? ' dn' : ''), href: `#${k}-hot` }, h('span', { class: 'no', 'aria-hidden': 'true' }, '؟'), h('span', { class: 'tx' }, h('b', {}, 'أسئلة متوقعة'), h('small', {}, st[k + '/hot'] ? `آخر نتيجة: ${ar(st[k + '/hot'][0])} من ${ar(st[k + '/hot'][1])}` : `${count(s.hot.length)} من مهارات الفصل كلها`))),
    h('section', { class: 'mock' }, h('div', {}, h('h2', {}, 'الاختبار التجريبي'), h('p', {}, `${count(MOCK_N)} من كل الأقسام، والنتيجة في النهاية.` + (best ? ` أفضل نتيجة: ${ar(best[0])} من ${ar(best[1])}.` : ''))), h('a', { class: 'btn', href: `#${k}-mock` }, 'ابدأ الاختبار')),
    h('section', { class: 'box' }, h('h2', {}, 'لولي الأمر'), h('p', {}, TIPS[k]), h('div', { class: 'acts' }, h('a', { class: 'btn gh', href: `#${k}-print` }, 'نسخة للطباعة'))),
    h('details', { class: 'box' }, h('summary', {}, 'للمعلم: استخدامها في تيمز'), h('p', {}, 'انسخ الرابط إلى الواجبات (Assignments)، أو انسخ الأسئلة وإجاباتها لتلصقها في نموذج (Forms).'),
      h('div', { class: 'acts' }, h('button', { class: 'btn gh', onclick: () => copy(location.origin + '/exams/#' + k, 'نُسخ الرابط.') }, 'نسخ الرابط'), h('button', { class: 'btn gh', onclick: () => copy(forTeams(), 'نُسخت الأسئلة مع إجاباتها.') }, 'نسخ الأسئلة')), note));
}
const figText = f => !f ? '' : '\n' + (f.text || (f.table ? f.table.map(r => r[0] + ': ' + r.slice(1).join('، ')).join('\n') : f.chain ? f.chain.join(' ← ') : `${f.cap}: ${(f.bar || f.line).map(d => d[0] + ' ' + ar(d[1])).join('، ')}`));

/* ---------- السؤال ---------- */
function options(q, onPick) {
  const box = h('div', { class: 'opts', role: 'group', 'aria-label': 'الخيارات' });
  q.opts.forEach((o, i) => box.append(h('button', { class: 'opt', type: 'button', onclick: e => onPick(o, e.currentTarget, box) }, h('i', { 'aria-hidden': 'true' }, LET[i]), h('span', {}, o))));
  return box;
}

/* ---------- قسم: تمهيد ثم مثال ثم تدريب ---------- */
function unit(k, ui) {
  const s = BANK[k], hot = ui === 'hot', u = hot ? hotSet(s) : s.units[ui], n = u.q.length, pre = hot ? 0 : 2; paint(s);
  const last = u.q[n - 1], qs = [...mix(u.q.slice(0, -1)).sort((a, b) => u.q.findIndex(q => q[6] === a[6]) - u.q.findIndex(q => q[6] === b[6])), last].map(q => deal(q, ui));
  let ok = 0;
  const frame = (i, label, ...kids) => show(h('div', { class: 'n' }, topBar('#' + k, s.name, u.t), progress(i, n + pre, label), kids));
  const warm = () => {
    const a = h('div', { class: 'ans', hidden: true, role: 'status' }), next = h('button', { class: 'btn', hidden: true, onclick: example }, 'إلى المثال المحلول');
    const rev = h('button', { class: 'btn', onclick: () => { a.textContent = u.warm[1]; a.hidden = false; next.hidden = false; rev.hidden = true; next.focus(); } }, 'أظهر الإجابة');
    frame(0, 'تمهيد', h('section', { class: 'box' }, h('p', { class: 'step' }, 'فكّر أولًا'), h('p', { class: 'q' }, u.warm[0]), a, h('div', { class: 'acts' }, rev, next)));
  };
  const example = () => frame(1, 'مثال', h('section', { class: 'box' }, h('p', { class: 'step' }, 'مثال محلول'), h('p', { class: 'q' }, u.ex.q), figure(u.ex.fig), h('ol', { class: 'steps' }, u.ex.s.map(x => h('li', {}, h('span', {}, solid(x))))), h('p', { class: 'ans' }, h('b', {}, 'الجواب: '), u.ex.a), h('div', { class: 'acts' }, h('button', { class: 'btn', onclick: () => ask(0) }, 'ابدأ التدريب'))));
  const ask = i => {
    const q = qs[i], out = h('div', { role: 'status' }), acts = h('div', { class: 'acts' });
    const box = options(q, (o, btn, b) => {
      const right = o === q.right; if (right) ok++;
      [...b.children].forEach((c, j) => { c.disabled = true; if (q.opts[j] === q.right) { c.classList.add('ok'); c.append(h('em', {}, '✓', h('span', {}, ' الصحيح'))); } });
      if (!right) { btn.classList.add('no'); btn.append(h('em', {}, '✗', h('span', {}, ' إجابتك'))); }
      out.append(h('div', { class: 'why' + (right ? '' : ' no') }, h('b', {}, right ? 'إجابة صحيحة' : 'راجع الفكرة'), solid(q.why)));
      const nx = h('button', { class: 'btn', onclick: () => i + 1 < n ? ask(i + 1) : end() }, i + 1 < n ? 'السؤال التالي' : 'أظهر النتيجة'); acts.append(nx); nx.focus({ preventScroll: true }); acts.scrollIntoView({ block: 'nearest' });
    });
    frame(i + pre, `${ar(i + 1)} من ${ar(n)}`, h('section', { class: 'box' }, h('p', { class: 'step' }, hot ? 'سؤال متوقع' : i + 1 === n ? 'تحقق من فهمك' : 'تدريب'), figure(q.fig), h('p', { class: 'q' }, q.text), box, out, acts));
  };
  const end = () => {
    save(`${k}/${ui}`, [ok, n]);
    const more = !hot && ui + 1 < s.units.length;
    frame(n + pre, 'انتهى', h('section', { class: 'box score' }, h('h2', {}, ok === n ? 'أحسنت، أتقنتها كلها' : ok >= n * .7 ? 'عمل جيد' : 'تحتاج إلى محاولة أخرى'), h('p', { class: 'big' }, `${ar(ok)} من ${ar(n)}`), h('p', {}, ok === n ? 'كل إجاباتك صحيحة.' : hot ? 'اقرأ شرح ما أخطأت فيه، ثم حاول من جديد.' : 'اقرأ المثال المحلول مرة ثانية، ثم حاول من جديد.'),
      h('div', { class: 'acts' }, h('a', { class: 'btn', href: more ? `#${k}-${ui + 2}` : `#${k}-mock` }, more ? 'القسم التالي' : 'الاختبار التجريبي'), h('button', { class: 'btn gh', onclick: () => unit(k, ui) }, 'أعد المحاولة'))));
  };
  if (hot) ask(0); else warm();
}

/* ---------- الاختبار التجريبي ---------- */
function mock(k) {
  const s = BANK[k]; paint(s);
  // نأخذ من كل قسم بالتساوي، ثم نكمل العدد من الأقسام بالدور
  const pools = s.units.map((u, i) => mix(u.q).map(q => deal(q, i))), pick = [];
  for (let r = 0; pick.length < MOCK_N; r++) mix(pools.keys()).forEach(i => { if (pick.length < MOCK_N && pools[i][r]) pick.push(pools[i][r]); });
  const qs = pick.sort((a, b) => a.unit - b.unit), got = Array(MOCK_N).fill(null);
  const ask = i => {
    const q = qs[i], next = h('button', { class: 'btn', disabled: got[i] === null, onclick: () => i + 1 < MOCK_N ? ask(i + 1) : end() }, i + 1 < MOCK_N ? 'التالي' : 'أنهِ الاختبار');
    const box = options(q, (o, btn, b) => { got[i] = o; [...b.children].forEach(c => { c.classList.toggle('on', c === btn); c.setAttribute('aria-pressed', c === btn); }); next.disabled = false; });
    q.opts.forEach((o, j) => { if (o === got[i]) box.children[j].classList.add('on'); });
    show(h('div', { class: 'n' }, topBar('#' + k, 'خروج', 'اختبار ' + s.name), progress(i + 1, MOCK_N, `${ar(i + 1)} من ${ar(MOCK_N)}`), h('section', { class: 'box' }, figure(q.fig), h('p', { class: 'q' }, q.text), box, h('div', { class: 'acts' }, next, i > 0 && h('button', { class: 'btn gh', onclick: () => ask(i - 1) }, 'السابق')))));
  };
  const end = () => {
    const ok = qs.filter((q, i) => got[i] === q.right).length, best = load()[k + '/mock'], wrong = qs.map((q, i) => [q, got[i]]).filter(([q, g]) => g !== q.right);
    if (!best || ok > best[0]) save(k + '/mock', [ok, MOCK_N]);
    show(h('div', { class: 'n' }, topBar('#' + k, s.name),
      h('section', { class: 'box score' }, h('h2', {}, 'نتيجة الاختبار التجريبي'), h('p', { class: 'big' }, `${ar(ok)} من ${ar(MOCK_N)}`)),
      h('section', { class: 'box' }, h('h2', {}, 'نتيجتك في كل قسم'), h('ul', { class: 'rows' }, s.units.map((u, i) => { const a = qs.map((q, j) => [q, j]).filter(([q]) => q.unit === i), r = a.filter(([q, j]) => got[j] === q.right).length; return h('li', {}, h('span', {}, u.t), h('b', {}, `${ar(r)} من ${ar(a.length)}`)); }))),
      wrong.length ? h('section', { class: 'box' }, h('h2', {}, 'راجع هذه الأسئلة'), wrong.map(([q, g]) => h('div', { class: 'rev' }, h('p', {}, q.text), figure(q.fig), h('p', { style: 'color:var(--bad)' }, 'إجابتك: ' + g), h('p', { style: 'color:var(--ok)' }, 'الصحيح: ' + q.right), h('p', {}, solid(q.why))))) : h('section', { class: 'box score' }, h('h2', {}, 'كل إجاباتك صحيحة')),
      h('div', { class: 'acts' }, h('button', { class: 'btn', onclick: () => mock(k) }, 'اختبار جديد'), h('a', { class: 'btn gh', href: '#' + k }, 'عودة إلى الأقسام'))));
  };
  ask(0);
}

/* ---------- نسخة الطباعة ---------- */
function sheet(k) {
  const s = BANK[k]; paint(s); let n = 0; const key = [];
  const body = allSets(s).map(u => { let prev; return [h('h2', {}, u.t), u.q.map(q => { const o = mix(q.slice(1, 5)), f = q[6] && q[6] !== prev ? q[6] : null; prev = q[6]; key.push(LET[o.indexOf(q[1])]); return h('div', { class: 'pq' }, figure(f), h('p', {}, h('b', {}, `${ar(++n)}. ${q[0]}`)), h('ol', {}, o.map((x, j) => h('li', {}, `${LET[j]}) ${x}`)))); })]; });
  show(topBar('#' + k, s.name), h('div', { class: 'acts noprint', style: 'margin:0 0 18px' }, h('button', { class: 'btn', onclick: () => print() }, 'اطبع')), h('h1', {}, `تدريب ${s.name} للصف الرابع`), h('p', {}, 'الفصل الدراسي الأول · الاسم: ........................................'), body.flat(2),
    h('section', { class: 'key' }, h('h2', {}, 'مفتاح الإجابات'), h('p', {}, key.map((x, i) => `${ar(i + 1)}: ${x}`).join('  ،  '))));
}

function closed() {
  paint();
  show(topBar('/', 'موقع المهارات الرقمية'), h('section', { class: 'box score' }, h('h1', {}, 'انتهت فترة التدريب'), h('p', {}, 'قسم الاختبارات المركزية مغلق الآن. دروس المهارات الرقمية متاحة في الموقع.'), h('div', { class: 'acts' }, h('a', { class: 'btn', href: '/' }, 'الصفحة الرئيسية'))));
}

let shut = false;
function route() {
  if (shut) return closed();
  const [k, p] = location.hash.slice(1).split('-');
  if (!Object.hasOwn(BANK, k)) return home();
  if (p === 'mock') return mock(k);
  if (p === 'hot') return unit(k, 'hot');
  if (p === 'print') return sheet(k);
  return BANK[k].units[p - 1] ? unit(k, p - 1) : subject(k);
}
addEventListener('hashchange', route);
route();
fetch(API, { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json' }, body: '{}' }).then(r => r.json()).then(v => { if (v === false) { shut = true; closed(); } }).catch(() => {});
})();
