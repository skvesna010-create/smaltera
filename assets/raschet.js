/* Расчёт по площади прямо на странице услуги (ванная, санузел, под ключ).
   Ставки и минимумы — из data.js → calc, как в калькуляторах на главной и на ceny.html; числа в data-атрибутах подставляет сборка на случай, если data.js не загрузился.
   Выбор хранится в sessionStorage (dm_calc) в том же виде, что и на главной, поэтому подробный расчёт открывается с той же площадью. Личных данных нет. */
(function(){
  var b = document.getElementById('rc'); if (!b) return;
  var $ = function(s){ return b.querySelector(s); }, D = b.dataset, K = 'dm_calc', C = (window.SM || {}).calc || {}, first = 0, live = 0, own = 0;
  function cv(k, d){ return C[k] != null && C[k] !== '' ? +C[k] : +d; }
  var flat = D.rc !== 'bath', cls = flat ? 'flat' : 'room', max = flat ? 2000 : 50, rate = flat ? cv(D.rc === 'turnkey' ? 'cap' : D.rc, D.rate) : cv('bathM2', D.rate), min = flat ? cv('min_' + D.rc, D.min) : cv('bathCap', D.min), two = +D.two;
  var inp = $('[data-a]'), err = $('[data-e]'), out = $('[data-r]'), nm = $('[data-n]'), note = $('[data-m]'), full = $('[data-f]'), lead = $('[data-lead]'), kinds = [].slice.call(b.querySelectorAll('[name="rc-k"]')), GEN = lead.getAttribute('data-lead');
  function fm(n){ return Math.round(n).toLocaleString('ru-RU') + ' ₽'; }
  function m2(a){ return String(a).replace('.', ',') + ' м²'; }
  /* вся строка целиком: до двух знаков после точки или запятой */
  function area(){ var v = inp.value.trim(), n = /^\d{1,4}([.,]\d{1,2})?$/.test(v) ? parseFloat(v.replace(',', '.')) : NaN; return n >= 1 && n <= max ? n : NaN; }
  function kind(){ var k = kinds.filter(function(x){ return x.checked; })[0]; return k ? k.value : D.rc; }
  function rd(){ try { return JSON.parse(sessionStorage.getItem(K) || 'null') || {}; } catch(e){ return {}; } }
  function keep(){
    var s = rd(), a = area(), k = kind(); s.t = k; s.mem = s.mem || {}; s.own = s.own || {}; s.hash = '';
    if (k !== 'tbath'){ if (a){ s.mem[cls] = a; s.own[cls] = own ? true : s.own[cls] || 'link'; } else { delete s.mem[cls]; s.own[cls] = false; } }
    try { sessionStorage.setItem(K, JSON.stringify(s)); return true; } catch(e){ return false; }
  }
  function upd(kept){
    var k = kind(), t = k === 'tbath', a = area(), pre = D.home + '#calc=';
    $('[data-al]').hidden = t; err.hidden = t || !!a; inp.setAttribute('aria-invalid', t || a ? 'false' : 'true');
    if (t){
      nm.textContent = 'Ванная и отдельный туалет вместе'; out.textContent = 'от ' + fm(two); note.textContent = 'Стартовая цена за оба помещения. По площади она не пересчитывается: точную сумму назовём после замера.';
      full.href = pre + 'tbath'; full.hidden = false; lead.setAttribute('data-lead', 'Смета: ванная и отдельный туалет (работы от ' + fm(two) + ')'); return;
    }
    nm.textContent = D.name + (a ? ', ' + m2(a) : '');
    if (!a){ out.textContent = '—'; note.textContent = 'Введите площадь, и мы посчитаем стоимость работ.'; full.hidden = true; full.removeAttribute('href'); lead.setAttribute('data-lead', GEN); return; }
    var raw = a * rate, sum = Math.max(raw, min);
    out.textContent = 'от ' + fm(sum);
    note.textContent = raw < min ? 'По площади — ' + fm(raw) + '. Действует минимальный заказ ' + fm(min) + '.' : m2(a) + ' × ' + fm(rate) + '/м². Минимальный заказ — ' + fm(min) + '.';
    full.hidden = false; full.href = pre + (kept ? 'my&t=' : '') + k + '&a=' + a;
    lead.setAttribute('data-lead', live ? 'Смета: ' + D.name.charAt(0).toLowerCase() + D.name.slice(1) + ', ' + m2(a) + ' (работы от ' + fm(sum) + ')' : GEN);
  }
  function touch(){ live = 1; upd(keep()); if (!first){ first = 1; try { window.smGoal && smGoal('calc'); } catch(e){} try { window.dmT && dmT.ev('g', 'lp_calc'); } catch(e){} } }
  inp.addEventListener('input', function(){ own = 1; touch(); });
  kinds.forEach(function(x){ x.addEventListener('change', touch); });
  (function(){   /* посетитель уже вводил свою площадь на другой странице — показываем её */
    var s = rd(), a = (s.mem || {})[cls], my = (s.own || {})[cls] === true && (flat || s.t === 'bath' || s.t === 'tbath');
    if (my && a >= 1 && a <= max){ inp.value = String(a).replace('.', ','); own = live = 1; }
    if (s.t === 'tbath') kinds.forEach(function(x){ x.checked = x.value === 'tbath'; });
  })();
  upd(false);
  window.addEventListener('pageshow', function(e){ if (e.persisted) upd(live && keep()); });
})();
