/* защита конверсий от ботов: живые действия, время заполнения, ловушка; цели phone и lead — один раз за визит */
window.dmG = window.dmG || (function(){ var H = { t0:Date.now(), n:0 };
  ['pointerdown','keydown','touchstart','wheel'].forEach(function(ev){ document.addEventListener(ev, function(e){ if (e.isTrusted) H.n++; }, { passive:true, capture:true }); });
  document.addEventListener('focusin', function(e){ var f = e.target && e.target.form; if (f && !f.dataset.t0) f.dataset.t0 = String(Date.now()); }, true);
  function bot(f){ if (f && f.dataset.t0) H.ft = +f.dataset.t0; if (navigator.webdriver) return 'webdriver'; if (H.n < 2) return 'noact';
    if (f){ var hp = f.querySelector('input[name=_honey], input[name=website]'); if (hp && hp.value) return 'honey'; var t = +(f.dataset.t0 || 0); if (!t || Date.now() - t < 2500) return 'fast'; } return ''; }
  function once(k){ try { if (sessionStorage.getItem('dm_g_' + k)) return false; sessionStorage.setItem('dm_g_' + k, '1'); } catch(e){} return true; }
  function ok(e){ return !!(e && e.isTrusted) && !navigator.webdriver && H.n >= 1; }
  function thanks(){ try { sessionStorage.setItem('dm_lead_ok', String(Date.now())); } catch(e){} }
  /* подпись заявки для сервера (api/src/leadsig.js): FNV-1a от телефона и времени начала заполнения */
  function sign(phone){ var t = H.ft || H.t0, str = String(phone || '').replace(/\D/g, '') + '|' + t + '|dm26', h = 0x811c9dc5; for (var i = 0; i < str.length; i++){ h ^= str.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return { _t:String(t), _n:String(H.n), _k:h.toString(36), _cap:String(window.__dmTk || '') }; }
  return { bot:bot, once:once, ok:ok, thanks:thanks, sign:sign }; })();
window.dmCap = window.dmCap || (function(){ var key = (window.SM || {}).captcha, st = 0, q = [];
  /* Яндекс SmartCaptcha, видимая: при отправке формы — окно «Я не робот». token(): null — капча не настроена, '' — окно закрыто, 'x' — скрипт не загрузился, иначе токен */
  function load(){ if (!key || st) return; st = 1;
    window.dmCapOnload = function(){ st = 2; var w = q; q = []; w.forEach(function(f){ f(); }); };
    var s = document.createElement('script'); s.src = 'https://smartcaptcha.cloud.yandex.ru/captcha.js?render=onload&onload=dmCapOnload'; s.defer = true; s.onerror = function(){ st = 3; var w = q; q = []; w.forEach(function(f){ f(); }); }; document.head.appendChild(s); }
  document.addEventListener('focusin', function(e){ if (e.target && e.target.form) load(); }, true);
  function ask(res){ var ov = document.createElement('div'), fin = false;
    ov.setAttribute('style', 'position:fixed;inset:0;z-index:2147483000;background:rgba(15,20,30,.55);display:flex;align-items:center;justify-content:center;padding:16px');
    ov.innerHTML = '<div style="background:#fff;color:#1b1f27;border-radius:14px;padding:22px 22px 18px;max-width:360px;width:100%;box-shadow:0 20px 60px rgba(0,0,0,.3);font:15px/1.45 system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif"><div style="font-weight:700;font-size:17px;margin-bottom:6px">Последний шаг</div><div style="margin-bottom:14px;color:#555">Подтвердите, что вы не робот, — и заявка уйдёт.</div><div class="dm-capbox" style="min-height:100px"></div><button type="button" style="margin-top:10px;background:none;border:0;color:#777;cursor:pointer;font:inherit;padding:4px 0">Отмена</button></div>';
    document.body.appendChild(ov);
    function end(t){ if (fin) return; fin = true; try { ov.remove(); } catch(e){} res(t); }
    var cx = function(){ try { window.dmT && dmT.ev('g', 'lp_cap_cancel'); } catch(e){} end(''); };
    ov.querySelector('button').onclick = cx;
    ov.addEventListener('click', function(e){ if (e.target === ov) cx(); });
    try { window.smartCaptcha.render(ov.querySelector('.dm-capbox'), { sitekey:key, hl:'ru', callback:function(t){ setTimeout(function(){ end(t || ''); }, 300); } }); } catch(e){ end('x'); } }
  function token(){ if (!key) return Promise.resolve(null); load();
    return new Promise(function(res){ var go = function(){ if (st === 2) ask(res); else res('x'); }; if (st === 2 || st === 3) go(); else { q.push(go); setTimeout(function(){ if (st !== 2 && st !== 3){ var i = q.indexOf(go); if (i >= 0){ q.splice(i, 1); res('x'); } } }, 8000); } }); }
  return { token:token }; })();
/* заявки сразу в CRM Домилия Про: адрес в assets/data.js → crm (меняется в админке) */
window.smCRM = function(url, d){ if (!url) return Promise.resolve(false); var skip = { _subject:1, _template:1, _captcha:1, _honey:1, 'Имя':1, 'Телефон':1 }, com = [], b = { name:(d['Имя'] && d['Имя'] !== '—') ? d['Имя'] : '', phone:d['Телефон'] || '', page:location.href };
    Object.keys(d).forEach(function(k){ if (skip[k]) return; if (/^utm_|^yclid$/.test(k)) { b[k] = d[k]; return; } if (d[k] !== '' && d[k] != null) com.push(k + ': ' + d[k]); });
    try { var q = new URLSearchParams(location.search), u = JSON.parse(sessionStorage.getItem('dm_utm') || '{}'); ['utm_source','utm_medium','utm_campaign','utm_term','utm_content','yclid'].forEach(function(k){ if (q.get(k)) u[k] = q.get(k); }); sessionStorage.setItem('dm_utm', JSON.stringify(u)); Object.keys(u).forEach(function(k){ if (!b[k]) b[k] = u[k]; }); } catch(e){}
    b.comment = com.join('\n'); try { if (window.dmT && dmT.vid) b.dmvid = dmT.vid; } catch(e){} if (window.dmG && dmG.sign){ var sg = dmG.sign(b.phone); Object.keys(sg).forEach(function(k){ b[k] = sg[k]; }); } var fd = new URLSearchParams(); Object.keys(b).forEach(function(k){ if (b[k] != null && b[k] !== '') fd.append(k, b[k]); });
    /* простая отправка формы: без лишних проверок браузера, не зависит от настроек CORS */
    var req = fetch(url, { method:'POST', mode:'no-cors', body:fd, keepalive:true }).then(function(){ return true; }).catch(function(){ return false; });
    return Promise.race([req, new Promise(function(res){ setTimeout(function(){ res(false); }, 5000); })]); };
try { (function(){ var q = new URLSearchParams(location.search), u = JSON.parse(sessionStorage.getItem('dm_utm') || '{}'), ch = false; ['utm_source','utm_medium','utm_campaign','utm_term','utm_content','yclid'].forEach(function(k){ if (q.get(k)) { u[k] = q.get(k); ch = true; } }); if (ch) sessionStorage.setItem('dm_utm', JSON.stringify(u)); })(); } catch(e){}
(function(){
  /* запасное фото, если картинка не загрузилась */
  var FB = '/img/6908500.jpg';
  function fix(im){ if (im.dataset.fb || im.src.indexOf('/img/6908500.jpg') >= 0) return false; im.dataset.fb = '1'; im.classList.remove('err'); im.style.visibility = ''; im.style.opacity = ''; im.src = FB; return true; }
  document.addEventListener('error', function(e){ if (e.target.tagName === 'IMG' && fix(e.target)) e.stopImmediatePropagation(); }, true);
  document.querySelectorAll('img').forEach(function(im){ if (im.complete && !im.naturalWidth && im.src) fix(im); });
  var items = document.querySelectorAll('.mn-item'), t;
  function close(except){ items.forEach(function(it){ if (it !== except){ it.classList.remove('open'); it.querySelector('.mn-btn').setAttribute('aria-expanded','false'); } }); }
  function open(it){ close(it); it.classList.add('open'); it.querySelector('.mn-btn').setAttribute('aria-expanded','true'); }
  var hover = window.matchMedia('(hover:hover)').matches;
  items.forEach(function(it){
    var b = it.querySelector('.mn-btn');
    b.addEventListener('click', function(e){ e.stopPropagation(); if (hover && it.classList.contains('open') && Date.now() - (it._ho || 0) < 600) return; it.classList.contains('open') ? close() : open(it); });
    if (hover){
      it.addEventListener('mouseenter', function(){ clearTimeout(t); if (!it.classList.contains('open')) it._ho = Date.now(); open(it); });
      it.addEventListener('mouseleave', function(){ t = setTimeout(close, 180); });
    }
    it.querySelectorAll('.mn-drop a').forEach(function(a){ a.addEventListener('click', function(){ close(); }); });
  });
  document.addEventListener('click', function(e){ if (!e.target.closest('.mn-item')) close(); });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape'){ close(); mob(false); } });
  var bg = document.querySelector('.mn-burger'), mm = document.getElementById('mnMob');
  function mob(on){ if (!mm) return; mm.hidden = !on; bg.setAttribute('aria-expanded', on ? 'true' : 'false'); bg.setAttribute('aria-label', on ? 'Закрыть меню' : 'Открыть меню'); document.documentElement.style.overflow = on ? 'hidden' : ''; }
  if (bg) bg.addEventListener('click', function(){ mob(mm.hidden); });
  if (mm) mm.querySelectorAll('a').forEach(function(a){ a.addEventListener('click', function(){ mob(false); }); });
  /* реквизиты из assets/data.js */
  var SM = window.SM || {}, co = SM.company || {};
  if (co.name){ document.querySelectorAll('[data-company]').forEach(function(e){ e.textContent = [co.name, co.inn && 'ИНН ' + co.inn, co.ogrn && 'ОГРН ' + co.ogrn, co.address, co.email].filter(Boolean).join(' · '); e.hidden = false; }); }
  document.querySelectorAll('[data-co]').forEach(function(e){ var v = co[e.dataset.co]; if (v){ e.textContent = v; e.classList.remove('ph-fill'); } });
  /* Яндекс Метрика на всех страницах */
  if (SM.ym && !window.ym){ (function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,'script','https://mc.yandex.ru/metrika/tag.js','ym'); ym(SM.ym,'init',{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:true}); }
  window.smGoal = function(n){ try { if (SM.ym && window.ym) ym(SM.ym, 'reachGoal', n); } catch(e){} };
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
    var h = a.getAttribute('href');
    if (/^tel:/.test(h)) { if (dmG.ok(e) && dmG.once('phone')) smGoal('phone'); }
    else if (/max\.ru|vk\.com|vk\.me|vkvideo/.test(h)) smGoal('messenger');
    else if (/checklist\.pdf/.test(h)) smGoal('checklist');
  });
  /* уведомление о cookie */
  var seen = false; try { seen = localStorage.getItem('sm-ck') === '1'; } catch(e){}
  if (!seen){
    var pl = document.querySelector('.mf-docs a'), root = pl ? pl.getAttribute('href') : 'privacy.html';
    var ck = document.createElement('div'); ck.className = 'ck';
    ck.innerHTML = '<span>Используем cookie и Яндекс Метрику. <a href="' + root + '">Подробнее</a></span><button type="button">Понятно</button>';
    ck.querySelector('button').addEventListener('click', function(){ try { localStorage.setItem('sm-ck', '1'); } catch(e){} ck.remove(); });
    /* страница цен: на узком экране уведомление стоит в потоке перед расчётом и не закрывает его кнопки */
    var pc = document.getElementById('pcCalc'), mn = pc && pc.closest('main');
    if (mn){ ck.classList.add('ck-in'); mn.insertBefore(ck, mn.firstChild); } else document.body.appendChild(ck);
  }
  /* таблицы на телефоне превращаются в карточки: подписываем ячейки названиями колонок */
  document.querySelectorAll('table.ptbl, table.tbl').forEach(function(t){
    var head = t.querySelector('tr'); if (!head || !head.querySelector('th')) { t.classList.add('t-plain'); return; }
    var names = [].map.call(head.children, function(c){ return c.textContent.trim(); });
    head.classList.add('t-head'); t.classList.add('t-cards');
    t.querySelectorAll('tr').forEach(function(tr){ if (tr === head) return; [].forEach.call(tr.children, function(td, i){ if (i && names[i]) td.setAttribute('data-label', names[i]); }); });
  });
  var here = location.pathname.replace(/index\.html$/, '');
  document.querySelectorAll('.mn-link, .mn-drop a').forEach(function(a){
    var u = new URL(a.getAttribute('href'), location.href);
    if (!u.hash && u.pathname.replace(/index\.html$/, '') === here) a.setAttribute('aria-current', 'page');
  });
})();
/* Живой логотип ДОМИЛИЯ: клик по логотипу на той же странице — знак собирается заново */
(function(){
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelectorAll('.mn-logo').forEach(function(a){
    a.addEventListener('click', function(){
      var s = a.querySelector('.lg'); if (!s) return;
      s.classList.remove('replay'); void s.getBoundingClientRect(); s.classList.add('replay');
      setTimeout(function(){ s.classList.remove('replay'); }, 1500);
    });
  });
})();
/* Фото услуг из админки («Фото услуг»): выпадающее меню «Услуги» и блок «Другие услуги» на всех страницах */
(function(){
  function apply(){ var M = (window.SM || {}).svc; if (!M) return;
    document.querySelectorAll('img[data-svc]').forEach(function(i){ var v = M[i.getAttribute('data-svc')]; if (!v) return; v = typeof v === 'object' ? (v.src || '') : String(v); if (!v) return; var src = /^(https?:|\/|data:)/.test(v) ? v : '/' + v; if (i.getAttribute('src') !== src){ i.style.visibility = ''; i.src = src; } }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', apply); else apply();
})();
/* «Объекты» в меню: разделы с количеством и два последних объекта с фото — из админки */
(function(){
  function build(){ var box = document.getElementById('mnObj'), SM = window.SM || {}; if (!box || box.dataset.live) return;
    var P = (SM.projects || []).filter(function(p){ return p && !p.demo && (!p.estimate || (p.photos && p.photos.length && p.price && p.smeta && p.smeta.length)); }); if (!P.length) return;
    var root = (document.querySelector('script[src*="assets/nav."]') || {}).src || ''; root = root.replace(/assets\/nav(\.min)?\.js.*$/, '');
    function esc(x){ return String(x == null ? '' : x).replace(/[&<>"]/g, function(c){ return { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;' }[c]; }); }
    function U(p){ return !p ? '' : /^(https?:|\/|data:)/.test(p) ? p : root + p; }
    var CATS = [['pod-klyuch', 'Квартиры под ключ', 'От черновых работ до уборки', ['remont-pod-klyuch']], ['kapitalnyj', 'Капитальный ремонт', 'Вторичка: всё до бетона и заново', ['kapitalnyj-remont']], ['novostrojki', 'В новостройках', 'Без отделки и white box', ['remont-v-novostrojke']],
      ['vannye', 'Ванные и санузлы', 'Плитка, сантехника, душевые', ['remont-vannoj']], ['dizajnerskij', 'Дизайнерский ремонт', 'Строго по проекту', ['dizajnerskij-remont']], ['kosmeticheskij', 'Косметический ремонт', 'Стены, полы, потолки', ['kosmeticheskij-remont']]];
    var real = P.filter(function(p){ return p.service !== 'dizajn-proekt'; }), des = P.length - real.length;
    var L = '<a class="mn-sm" href="' + root + 'obekty.html"><b>Все объекты <em>' + real.length + '</em></b><small>Готовые квартиры, ванные и санузлы с фото</small></a>';
    CATS.forEach(function(c){ var n = real.filter(function(p){ return c[3].indexOf(p.service) > -1 || (p.cats || []).indexOf(c[0]) > -1; }).length; if (n) L += '<a class="mn-sm" href="' + root + 'obekty.html#' + c[0] + '"><b>' + c[1] + ' <em>' + n + '</em></b><small>' + c[2] + '</small></a>'; });
    L += '<a class="mn-sm" href="' + root + 'dizajn-proekty.html"><b>Дизайн-проекты' + (des ? ' <em>' + des + '</em>' : '') + '</b><small>Визуализации и планировки</small></a>';
    var last = real.slice().reverse().filter(function(p){ return !p.estimate && (p.photos || []).length; }).slice(0, 2);
    var R = last.map(function(p){ var ph = p.photos[0], src = typeof ph === 'object' ? (ph.sm || ph.src) : ph;
      return '<a class="mn-oc" href="' + root + 'obekty/' + encodeURIComponent(p.id) + '/"><span><img src="' + esc(U(src)) + '" alt="" loading="lazy"></span><b>' + esc(String(p.title || '').trim()) + '</b><small>' + esc([p.area ? String(p.area).replace('.', ',') + ' м²' : '', p.days ? p.days + ' дн.' : '', p.district || ''].filter(Boolean).join(' · ')) + '</small></a>'; }).join('');
    box.innerHTML = '<div class="mn-obj"><div class="mn-obj-l">' + L + '</div>' + (R ? '<div class="mn-obj-r"><span class="mn-obj-t">Новые объекты</span>' + R + '</div>' : '') + '</div>';
    box.dataset.live = '1'; box.classList.add('mn-objw'); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
/* Большая карточка объекта [data-fobj]: собрана в HTML, а если цифры или фото поменяли в админке — берём свежие; объект удалён — убираем карточку */
(function(){
  function sync(){ var SM = window.SM || {}; if (!SM.projects) return;
    document.querySelectorAll('[data-fobj]').forEach(function(c){
      var p = SM.projects.filter(function(x){ return x && !x.demo && x.id === c.getAttribute('data-fobj'); })[0]; if (!p){ c.remove(); return; }
      function set(k, v){ var e = c.querySelector('[data-f="' + k + '"]'); if (e && v) e.textContent = v; }
      set('title', String(p.title || '').trim()); set('price', p.price); set('area', p.area && String(p.area).replace('.', ',') + ' м²'); set('days', p.days && p.days + ' ' + (p.days % 10 === 1 && p.days % 100 !== 11 ? 'день' : p.days % 10 >= 2 && p.days % 10 <= 4 && (p.days % 100 < 12 || p.days % 100 > 14) ? 'дня' : 'дней')); set('year', p.year && p.year + ' год');
      var n = (p.smeta || []).length, l = c.querySelector('[data-f="smeta"]'); if (l && n) l.textContent = 'Посмотреть смету из ' + n + (n % 10 === 1 && n % 100 !== 11 ? ' раздела' : ' разделов'); }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', sync); else sync();
})();
