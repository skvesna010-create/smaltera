/* «Проверить смету на ремонт»: вопросы по выбранному ремонту и список для подрядчика.
   Ответы живут только в этой вкладке (sessionStorage); блок закрыт от записи визита (rr-block) и Вебвизора (ym-hide-content). В статистику уходит лишь факт действия, один раз за открытие страницы. */
(function(){
  var W = document.getElementById('proverka'); if (!W) return;
  var id = function(x){ return document.getElementById(x); }, D = JSON.parse(id('ckD').textContent), F = id('ckF'), Q = id('ckQ'), R = id('ckR'), K = 'dm_check', S = { t:'', s:'', x:'', w:null, a:{} }, sent = {}, shown = false;
  var ANS = [['in', 'Включено'], ['no', 'Не указано'], ['idk', 'Не знаю'], ['nn', 'Не требуется'], ['sep', 'Оплачивается отдельно']];
  function goal(n, p){ if (sent[n] || navigator.webdriver) return; sent[n] = 1; try { window.smGoal && smGoal(n, p); } catch(e){} try { window.dmT && dmT.ev('g', n); } catch(e){} }
  function save(){ try { sessionStorage.setItem(K, JSON.stringify(S)); } catch(e){} }
  function esc(t){ return String(t).replace(/[&<>"]/g, function(c){ return { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;' }[c]; }); }
  function wants(k){ return S.w.indexOf(k) >= 0; }
  function wet(){ return S.t === 'kv' ? wants('su') : !!S.t; }
  function ready(){ return !!(S.t && S.s && (!wet() || S.x)) && (S.t !== 'kv' || S.w.length > 0); }
  /* только пункты, которые относятся к выбранному ремонту */
  function fits(i){
    if (i.st && i.st.indexOf(S.s) < 0) return false;
    if (i.w) return S.t === 'kv' ? i.w.some(wants) : i.id === 'potolok' || i.id === 'rozetki' || i.id === 'dveri';
    if (!i.f) return true;
    if (!wet()) return false;
    if (i.f === 'dush') return S.x === 'dush' || S.x === 'both';
    if (i.f === 'vanna') return S.x === 'vanna' || S.x === 'both';
    if (i.f === 'wc') return S.t !== 'van';
    return true;
  }
  function list(){ return ready() ? D.items.filter(fits) : []; }

  function controls(){
    ['t', 's', 'x'].forEach(function(n){ [].forEach.call(F.elements[n], function(r){ r.checked = r.value === S[n]; }); });
    [].forEach.call(F.elements.w, function(r){ r.checked = S.w.indexOf(r.value) >= 0; });
    id('ckW').hidden = S.t !== 'kv'; id('ckX').hidden = !wet();
    id('ckH').textContent = ready() ? 'Вопросов по вашему ремонту: ' + list().length + '. Любой можно пропустить.' : !S.t || !S.s ? 'Выберите помещение и его состояние — ниже появятся вопросы.' : S.t === 'kv' && !S.w.length ? 'Отметьте хотя бы один вид работ.' : 'Укажите, что будет в санузле.';
    id('ckGo').hidden = !ready();
  }
  function questions(){
    var L = list();
    Q.innerHTML = D.groups.map(function(g){ var I = L.filter(function(i){ return i.g === g[0]; }); return !I.length ? '' : '<div class="ck-g"><div class="ck-hd"><h2>' + esc(g[1]) + '</h2><button type="button" class="ck-r" data-all="' + g[0] + '">Всё это включено</button></div>' + I.map(function(i){
      return '<fieldset class="ck-i"><legend>' + esc(i.n) + '</legend><div class="ck-a">' + ANS.map(function(a){ return '<label><input type="radio" name="q-' + i.id + '" value="' + a[0] + '"' + (S.a[i.id] === a[0] ? ' checked' : '') + ' autocomplete="off"><span>' + a[1] + '</span></label>'; }).join('') + '</div><button type="button" class="ck-x" data-clear="' + i.id + '"' + (S.a[i.id] ? '' : ' hidden') + '>Убрать ответ</button></fieldset>'; }).join('') + '</div>'; }).join('');
  }
  function split(){ var o = { in:[], sep:[], ask:[], nn:[], skip:[] }; list().forEach(function(i){ var a = S.a[i.id]; o[!a ? 'skip' : a === 'no' || a === 'idk' ? 'ask' : a].push(i); }); return o; }
  function sepQ(i){ return i.n + ': сколько это стоит и что входит в сумму?'; }
  function price(i){ return !i.p ? '' : '<small>Для ориентира из нашего прайса: ' + i.p.map(function(k){ return '<a href="ceny.html#pr-' + k + '">' + esc(D.price[k][0]) + '</a> — ' + D.price[k][1]; }).join('; ') + '</small>'; }
  function text(o){ return ['Вопросы по смете на ремонт', ''].concat(o.ask.map(function(i, n){ return (n + 1) + '. ' + i.q; }), o.sep.map(function(i, n){ return (o.ask.length + n + 1) + '. ' + sepQ(i); })).join('\n'); }
  function result(){
    var o = split(), all = list().length, n = all - o.skip.length, h = '<h2 id="ckT">Что уточнить до подписания</h2>';
    if (!n) h += '<p>Вы пока не ответили ни на один вопрос, поэтому вывода нет. Отметьте хотя бы то, что легко найти в смете.</p>';
    else {
      h += '<p class="ck-n">Отвечено ' + n + ' из ' + all + (o.skip.length ? '. Пропущенные пункты в выводе не учтены' : '') + '.</p>';
      if (o.ask.length) h += '<h3>Спросите у подрядчика</h3><ol class="ck-l">' + o.ask.map(function(i){ return '<li>' + esc(i.q) + price(i) + '</li>'; }).join('') + '</ol>';
      if (o.sep.length) h += '<h3>Оплачивается отдельно</h3><p>Попросите назвать сумму до начала работ.</p><ul class="ck-l">' + o.sep.map(function(i){ return '<li>' + esc(sepQ(i)) + price(i) + '</li>'; }).join('') + '</ul>';
      if (!o.ask.length && !o.sep.length) h += '<p><b>По отмеченным пунктам вопросов нет.</b> Это не гарантия полноты договора: сверьте объёмы, цены за единицу и сроки.</p>';
      if (o.in.length) h += '<h3>Включено в смету</h3><p>' + o.in.map(function(i){ return esc(i.n.charAt(0).toLowerCase() + i.n.slice(1)); }).join(', ') + '.</p>';
      if (o.nn.length) h += '<p class="ck-n">Отмечено как ненужное: ' + o.nn.map(function(i){ return esc(i.n.charAt(0).toLowerCase() + i.n.slice(1)); }).join(', ') + '.</p>';
      h += '<p class="ck-n">Если пункта нет в смете, это ещё не доплата: работа могла быть не нужна или учтена в другой строке.</p>';
    }
    if (n && (o.ask.length || o.sep.length)) h += '<div class="ck-b"><button type="button" class="btn" data-copy>Скопировать вопросы</button><button type="button" class="btn ghost" data-file>Сохранить файл</button><button type="button" class="btn ghost" data-print>Распечатать</button></div><p class="ck-m" role="status" id="ckM"></p>';
    h += '<div class="ck-c"><p><b>Хотите сравнить со своей сметой?</b> Посчитаем ваш ремонт по позициям после бесплатного замера.</p><button type="button" class="btn' + (n ? ' ghost' : '') + '" data-lead="Расчёт по моей квартире, после проверки сметы">Получить расчёт по моей квартире</button> <button type="button" class="ck-r" data-reset>Начать заново</button></div>';
    R.innerHTML = h; R.hidden = false; return n;
  }
  function hide(){ if (shown){ shown = false; } R.hidden = true; }

  F.addEventListener('change', function(e){
    var n = e.target.name, v = e.target.value; goal('check_start', 'proverka');
    if (n.indexOf('q-') === 0){ S.a[n.slice(2)] = v; e.target.closest('fieldset').querySelector('.ck-x').hidden = false; save(); if (shown) result(); return; }
    if (n === 'w') S.w = [].filter.call(F.elements.w, function(r){ return r.checked; }).map(function(r){ return r.value; }); else S[n] = v;
    save(); controls(); questions(); hide();
  });
  F.addEventListener('submit', function(e){ e.preventDefault(); });
  F.querySelector('[data-show]').addEventListener('click', function(){ if (!ready()) return; shown = true; if (result()) goal('check_done', 'proverka'); R.scrollIntoView({ block:'start' }); R.focus({ preventScroll:true }); });
  function msg(t){ id('ckM').textContent = t; }
  function hand(t){ var a = id('ckTxt') || document.createElement('textarea'); a.id = 'ckTxt'; a.readOnly = true; a.setAttribute('aria-label', 'Вопросы подрядчику'); a.value = t; id('ckM').after(a); a.focus(); a.select(); }
  W.addEventListener('click', function(e){
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.clear){ delete S.a[b.dataset.clear]; [].forEach.call(b.parentNode.querySelectorAll('input'), function(r){ r.checked = false; }); b.hidden = true; b.parentNode.querySelector('input').focus(); save(); if (shown) result(); }
    else if (b.dataset.all){ list().forEach(function(i){ if (i.g === b.dataset.all && !S.a[i.id]) S.a[i.id] = 'in'; }); goal('check_start', 'proverka'); save(); questions(); Q.querySelector('[data-all="' + b.dataset.all + '"]').focus(); if (shown) result(); }
    else if (b.hasAttribute('data-reset')){ S = { t:'', s:'', x:'', w:ALL.slice(), a:{} }; try { sessionStorage.removeItem(K); } catch(x){} controls(); questions(); hide(); W.scrollIntoView({ block:'start' }); F.elements.t[0].focus({ preventScroll:true }); }
    else if (b.hasAttribute('data-copy')){ var t = text(split()), ok = function(){ goal('check_copy', 'proverka'); msg('Скопировано. Отправьте вопросы подрядчику.'); }, no = function(){ msg('Скопировать не удалось. Выделите текст ниже и скопируйте вручную.'); hand(t); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok, no); else no(); }
    else if (b.hasAttribute('data-file')){ var a = document.createElement('a'), u = URL.createObjectURL(new Blob(['\ufeff' + text(split())], { type:'text/plain;charset=utf-8' })); a.href = u; a.download = 'voprosy-po-smete.txt'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function(){ URL.revokeObjectURL(u); }, 5000); goal('check_save', 'proverka'); msg('Файл с вопросами сохранён.'); }
    else if (b.hasAttribute('data-print')){ document.documentElement.classList.add('ck-print'); goal('check_print', 'proverka'); window.print(); }
    else if (b.hasAttribute('data-lead') && R.contains(b)) goal('check_lead', 'proverka');
  });
  window.addEventListener('afterprint', function(){ document.documentElement.classList.remove('ck-print'); });

  var ALL = [].map.call(F.elements.w, function(r){ return r.value; }); S.w = ALL.slice();
  try { var o = JSON.parse(sessionStorage.getItem(K) || 'null'); if (o && o.a && Array.isArray(o.w)) S = { t:String(o.t || ''), s:String(o.s || ''), x:String(o.x || ''), w:o.w, a:o.a }; } catch(e){}
  /* переход со страницы услуги сразу выбирает помещение */
  function preset(){ var h = { '#kvartira':'kv', '#vannaya':'van', '#sanuzel':'san' }[location.hash]; if (!h) return false; if (S.t !== h){ S.t = h; save(); } return true; }
  W.hidden = false; var p = preset(); controls(); questions(); if (p) W.scrollIntoView({ block:'start' });
  window.addEventListener('hashchange', function(){ if (preset()){ controls(); questions(); hide(); W.scrollIntoView({ block:'start' }); } });
})();
