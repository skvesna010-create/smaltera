/* Прайс на ceny.html: поиск по названию и синонимам, фильтр раздела, сумма по своему объёму, сравнение двух вариантов.
   Ставки берутся из разметки (tools/prays.json → сборка). Введённые числа и запросы никуда не отправляются: в статистику уходит только факт действия, один раз за открытие страницы. */
(function(){
  var B = document.getElementById('prays'); if (!B) return;
  var all = function(s, r){ return [].slice.call((r || B).querySelectorAll(s)); }, id = function(x){ return document.getElementById(x); }, sent = {};
  var F = id('prF'), Q = id('prQ'), S = id('prS'), X = id('prX'), N = id('prN'), Z = id('pr0'), secs = all('.pr-s');
  function goal(n){ if (sent[n] || navigator.webdriver) return; sent[n] = 1; try { window.smGoal && smGoal(n); } catch(e){} try { window.dmT && dmT.ev('g', n); } catch(e){} }

  /* ---------- поиск ---------- */
  /* «60х120», «60 на 120», «600×1200» и «1200x600» — один размер */
  function size(m, a, b){ a = +a; b = +b; if (a >= 100 && b >= 100 && (a > 120 || b > 120) && a % 10 === 0 && b % 10 === 0){ a /= 10; b /= 10; } return Math.min(a, b) + 'x' + Math.max(a, b); }
  function norm(t){ return String(t).toLowerCase().replace(/ё/g, 'е').replace(/[\u00a0\u2060\s]+/g, ' ').replace(/(\d+)\s*(?:см|мм)?\s*(?:[x×х*]|на)\s*(\d+)/g, size).replace(/[^0-9a-zа-я]+/g, ' ').trim(); }
  var STOP = { 'без':1, 'на':1, 'под':1, 'за':1, 'для':1, 'и':1, 'в':1, 'с':1, 'к':1, 'из':1, 'от':1, 'по':1, 'см':1, 'мм':1, 'цена':1, 'стоимость':1, 'сколько':1, 'стоит':1, 'работы':1 };
  /* основа слова: «обоев» и «обои», «кухни» и «кухня», «розеток» и «розетка» */
  var END = /(?:иями|ями|ами|ого|его|ому|ему|ыми|ими|иях|иям|ией|ев|ов|ей|ой|ый|ий|ая|яя|ое|ее|ые|ие|ых|их|ую|юю|ам|ям|ах|ях|ом|ем|ии|ия|ы|и|а|я|о|е|у|ю|ь|й)$/;
  function stem(w){ if (/\d/.test(w) || w.length < 4) return w; var s = w.replace(END, ''); if (s === w) s = w.replace(/[ое]к$/, ''); return s.length > 2 ? s : w; }
  /* слова-действия: если с ними ничего не нашлось, ищем по самой работе */
  var ACT = /^(монтаж|установ|уклад|поклей|оклей|замен|сдела|ремонт|цен|работ)/;
  var rows = all('tr[data-w]').map(function(tr){ var th = tr.querySelector('th'), d = tr.closest('details'); return { tr:tr, d:d, s:d.id.slice(6), no:tr.dataset.no ? norm(tr.dataset.no) : '', w:norm(th.textContent.replace(/([а-я.])([А-Я])/g, '$1 $2') + ' ' + tr.dataset.w + ' ' + d.querySelector('h3').textContent).split(' ') }; });
  function hit(r, w, strict){ var s = stem(w), n = w.length; return r.w.some(function(x){ return x.indexOf(s) === 0 && (!strict || n > 3 || x.length - n < 2) && (!/\d/.test(w) || x === w || !strict); }); }
  function find(q, sec){
    var ws = norm(q).split(' ').filter(Boolean), use = ws.filter(function(w){ return !STOP[w]; }); if (!use.length) use = ws;
    var nq = norm(q), pool = rows.filter(function(r){ return (!sec || r.s === sec) && !(r.no && nq.indexOf(r.no.slice(0, -1)) >= 0); }), go = function(strict){ return pool.filter(function(r){ return use.every(function(w){ return hit(r, w, strict); }); }); };
    if (!use.length) return pool;
    var a = go(1); if (!a.length) a = go(0);
    if (!a.length){ var u2 = use.filter(function(w){ return !ACT.test(w); }); if (u2.length && u2.length < use.length){ use = u2; a = go(1); if (!a.length) a = go(0); } }
    return a;
  }
  function plural(n){ var a = n % 10, b = n % 100; return n + ' ' + (a === 1 && b !== 11 ? 'работа' : a > 1 && a < 5 && (b < 12 || b > 14) ? 'работы' : 'работ'); }
  var opened = null, wait;
  function show(){
    var q = Q.value.trim(), sec = S.value, on = !!(q || sec), found = find(q, sec);
    if (on && !opened) opened = secs.map(function(d){ return d.open; });      /* запоминаем, что было раскрыто до поиска */
    rows.forEach(function(r){ r.tr.hidden = found.indexOf(r) < 0; var c = r.tr.nextElementSibling; if (c && /^pr-z/.test(c.className)) c.hidden = r.tr.hidden; });
    secs.forEach(function(d, i){ var n = found.filter(function(r){ return r.d === d; }).length; d.hidden = !n; d.querySelector('summary span').textContent = n; if (on) d.open = !!n; else if (opened) d.open = opened[i]; });
    if (!on) opened = null;
    X.hidden = !on; Z.hidden = !!found.length; N.textContent = on ? found.length ? 'Найдено: ' + plural(found.length) : 'Ничего не найдено' : '';
    clearTimeout(wait); if (norm(q).length > 2) wait = setTimeout(function(){ goal('price_search'); }, 1200);
  }
  Q.addEventListener('input', show); S.addEventListener('change', show);
  Q.addEventListener('keydown', function(e){ if (e.key === 'Enter'){ e.preventDefault(); Q.blur(); } });
  X.addEventListener('click', function(){ Q.value = ''; S.value = ''; show(); Q.focus(); });
  F.hidden = false; X.hidden = true;

  /* ---------- точные суммы: объём в тысячных, деньги в копейках, только целые числа ---------- */
  var WHOLE = { 'шт.':1, 'компл.':1, 'точка':1, 'изделие':1, 'помещение':1 };
  function qty(v, u){
    v = String(v).replace(/[\u00a0\s]+/g, '').replace(',', '.'); if (!v) return { empty:1 };
    if (WHOLE[u]) return /^\d{1,4}$/.test(v) && +v > 0 ? { t:+v * 1000 } : { err:'Введите целое число от 1 до 9999.' };
    var m = /^(\d{1,4})(?:\.(\d{1,3}))?$/.test(v) && v.split('.'); if (!m) return { err:'Введите число до 9999, например 3,6. После запятой — не больше трёх цифр.' };
    var t = +m[0] * 1000 + +((m[1] || '') + '000').slice(0, 3); return t ? { t:t } : { err:'Объём должен быть больше нуля.' };
  }
  function sum(rate, t){ return Math.floor((rate * t + 5) / 10); }
  function rub(k){ var r = Math.floor(k / 100), c = k % 100; return String(r).replace(/\B(?=(\d{3})+$)/g, '\u00a0') + (c ? ',' + (c < 10 ? '0' : '') + c : '') + '\u00a0₽'; }
  function num(t){ return String(t / 1000).replace('.', ','); }
  function make(tag, cls, text){ var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function field(label, u, i){ var l = make('label', null, label), n = make('input'); n.type = 'text'; n.inputMode = WHOLE[u] ? 'numeric' : 'decimal'; n.autocomplete = 'off'; n.id = i; l.appendChild(n); return [l, n]; }

  rows.forEach(function(r){
    var tr = r.tr, rate = +tr.dataset.r, u = tr.dataset.u; if (!rate) return;
    var name = tr.querySelector('th').firstChild.textContent, b = make('button', 'pr-b', 'Посчитать'); b.type = 'button'; b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-label', 'Посчитать: ' + name);
    tr.lastElementChild.appendChild(b);
    b.addEventListener('click', function(){
      var z = tr.nextElementSibling; if (z && /^pr-z/.test(z.className)){ z.remove(); b.textContent = 'Посчитать'; b.setAttribute('aria-expanded', 'false'); return; }
      z = make('tr', 'pr-z rr-block ym-hide-content'); var td = make('td'), f = field('Объём, ' + ({ 'точка':'точек', 'изделие':'изделий', 'помещение':'помещений', 'компл.':'комплектов' }[u] || u), u, 'q-' + tr.id), out = make('p', 'pr-r'), i = f[1];
      td.colSpan = 4; out.id = 'r-' + tr.id; out.setAttribute('role', 'status'); i.setAttribute('aria-describedby', out.id); td.appendChild(f[0]); td.appendChild(out); z.appendChild(td); tr.parentNode.insertBefore(z, tr.nextSibling);
      b.textContent = 'Закрыть'; b.setAttribute('aria-expanded', 'true');
      var upd = function(){ var q = qty(i.value, u); i.setAttribute('aria-invalid', q.err ? 'true' : 'false'); out.className = 'pr-r' + (q.err ? ' bad' : ''); out.textContent = '';
        if (q.empty) out.textContent = 'Введите свой объём.'; else if (q.err) out.textContent = q.err;
        else { out.appendChild(make('b', null, rub(sum(rate, q.t)))); out.appendChild(make('small', null, num(q.t) + '\u00a0' + u + ' × ' + rub(rate * 100) + ' — только эта работа')); goal('price_calc'); } };
      i.addEventListener('input', upd); upd(); i.focus();
    });
  });

  /* ---------- сравнение: одинаковый объём, две ставки ---------- */
  all('.pr-k').forEach(function(k){
    var u = k.dataset.u, p = k.querySelector('.pr-q'), a = k.querySelector('[data-a]'), b = k.querySelector('[data-b]'), d = k.querySelector('.pr-d'), f = field(p.firstChild.textContent.replace(/:\s*$/, '') + ', ' + u, u, 'c-' + k.dataset.id), i = f[1];
    i.value = p.querySelector('span').textContent; d.id = 'd-' + k.dataset.id; i.setAttribute('aria-describedby', d.id); p.parentNode.replaceChild(f[0], p);
    i.addEventListener('input', function(){
      var q = qty(i.value, u), x, y; i.setAttribute('aria-invalid', q.err ? 'true' : 'false'); d.className = 'pr-d' + (q.err ? ' bad' : '');
      if (!q.t){ a.textContent = b.textContent = '—'; d.textContent = q.err || 'Введите объём, чтобы сравнить.'; return; }
      x = sum(+a.dataset.a, q.t); y = sum(+b.dataset.b, q.t); a.textContent = rub(x); b.textContent = rub(y); d.textContent = 'Разница — ' + rub(Math.abs(x - y)); goal('price_compare');
    });
  });

  /* ---------- переходы ---------- */
  B.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('.pr-x a'); if (!a) return; goal('price_smeta');
    if (!e.ctrlKey && !e.metaKey && !e.shiftKey) try { history.replaceState(history.state, '', '#' + a.closest('tr').id); } catch(x){}      /* «Назад» вернёт к этой же строке */
  });
  function toHash(){
    var h = location.hash.slice(1), t = /^(pr-|prays-)/.test(h) && id(h); if (!t) return;
    var d = t.closest('details'); if (d.hidden || t.hidden){ Q.value = ''; S.value = ''; show(); }
    d.open = true; t.scrollIntoView({ block:t === d ? 'start' : 'center', behavior:'instant' });
  }
  if (Q.value || S.value) show();
  if (/^#(pr-|prays-)/.test(location.hash)) try { history.scrollRestoration = 'manual'; } catch(e){}      /* раздел был раскрыт — прежняя прокрутка не совпадёт */
  toHash(); window.addEventListener('hashchange', toHash); window.addEventListener('pageshow', function(e){ if (!e.persisted){ toHash(); setTimeout(function(){ try { history.scrollRestoration = 'auto'; } catch(x){} }, 0); } });
})();
