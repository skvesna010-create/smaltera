/* >>> заявки: общий код форм. Исходник — assets/zayavka.js; в home.js, nav.js и pages.js его вставляет tools/minify.py, руками там не менять */
/* живые действия и ловушка для ботов; цели phone и lead — один раз за визит */
window.dmG = window.dmG || (function(){ var H = { t0:Date.now(), n:0 };
  ['pointerdown','keydown','touchstart','wheel'].forEach(function(ev){ document.addEventListener(ev, function(e){ if (e.isTrusted) H.n++; }, { passive:true, capture:true }); });
  document.addEventListener('focusin', function(e){ var f = e.target && e.target.form; if (f && !f.dataset.t0) f.dataset.t0 = String(Date.now()); }, true);
  /* Блокируем только автоматический браузер. Быстрое заполнение не признак бота: номер подставляет сам браузер. Остальные признаки уходят на сервер, решает он и проверка «Я не робот». */
  function bot(){ return navigator.webdriver ? 'webdriver' : ''; }
  function flags(f){ var L = [], hp = f && f.querySelector('input[name=_honey], input[name=website], input[name=company_site]'), t = +(f && f.dataset.t0 || 0); if (t) H.ft = t;
    if (hp && hp.value) L.push('honey'); if (navigator.webdriver) L.push('webdriver'); if (H.n < 2) L.push('noact'); if (!t || Date.now() - t < 2500) L.push('fast'); return L; }
  function once(k){ try { if (sessionStorage.getItem('dm_g_' + k)) return false; sessionStorage.setItem('dm_g_' + k, '1'); } catch(e){} return true; }
  function ok(e){ return !!(e && e.isTrusted) && !navigator.webdriver && H.n >= 1; }
  /* пропуск на страницу «Спасибо»; dm_ty — засчитать её открытие один раз */
  function thanks(lead){ try { sessionStorage.setItem('dm_lead_ok', String(Date.now())); if (lead) sessionStorage.setItem('dm_ty', '1'); } catch(e){} }
  /* «8 912…», «912…» и «+7 912…» после автозаполнения — один вид; пустая строка — номер неполный */
  function phone(v){ var d = String(v || '').replace(/\D/g, ''); if (d.length === 10) d = '7' + d; if (d.length === 11 && d[0] === '8') d = '7' + d.slice(1); return /^7\d{10}$/.test(d) ? '+7 (' + d.slice(1, 4) + ') ' + d.slice(4, 7) + '-' + d.slice(7, 9) + '-' + d.slice(9) : ''; }
  /* подпись заявки для сервера (api/src/leadsig.js): FNV-1a от телефона и времени начала заполнения */
  function sign(phone){ var t = H.ft || H.t0, str = String(phone || '').replace(/\D/g, '') + '|' + t + '|dm26', h = 0x811c9dc5; for (var i = 0; i < str.length; i++){ h ^= str.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return { _t:String(t), _d:String(Date.now() - t), _n:String(H.n), _k:h.toString(36), _cap:String(window.__dmTk || '') }; }
  /* номер отправки: повтор той же формы с тем же телефоном не создаёт вторую заявку */
  function id(f, ph){ var k = String(ph).replace(/\D/g, ''), d = f ? f.dataset : {}; if (!d.lid || d.lidp !== k){ d.lid = Date.now().toString(36) + Math.random().toString(36).slice(2, 10); d.lidp = k; } return d.lid; }
  return { bot:bot, flags:flags, once:once, ok:ok, thanks:thanks, phone:phone, sign:sign, id:id }; })();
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
/* Отправка в CRM. Успех — строго ответ сервера { ok:true, saved:true } после записи заявки в базу.
   Результат: { ok, review, again, err }: review — сохранена, но похожа на спам; again — тот же человек уже оставил заявку, сервер дополнил её; оба случая конверсией не считаем; err — offline, timeout, net или код ответа. */
window.dmPost = window.dmPost || function(url, fields){
  if (!url) return Promise.resolve({ ok:false, err:'нет адреса' });
  if (navigator.onLine === false) return Promise.resolve({ ok:false, err:'offline' });
  var fd = new URLSearchParams(); Object.keys(fields).forEach(function(k){ if (fields[k] != null && fields[k] !== '') fd.append(k, fields[k]); });
  function go(left){
    var ac = window.AbortController ? new AbortController() : null, tm, late = new Promise(function(r){ tm = setTimeout(function(){ r({ ok:false, err:'timeout' }); if (ac) ac.abort(); }, 12000); });
    var req = fetch(url, { method:'POST', body:fd, keepalive:true, headers:{ 'Accept':'application/json' }, signal:ac ? ac.signal : undefined }).then(function(r){ return r.json().catch(function(){ return {}; }).then(function(j){
      return r.ok && j && j.ok === true && j.saved === true ? { ok:true, review:!!j.review, again:!!j.again } : { ok:false, err:r.status, msg:j && j.error }; }); }).catch(function(){ return { ok:false, err:navigator.onLine === false ? 'offline' : 'net' }; });
    return Promise.race([req, late]).then(function(r){ clearTimeout(tm);
      /* сбой связи или сервера — одна тихая попытка; номер заявки прежний, второй записи не будет */
      return !r.ok && left && (r.err === 'net' || r.err === 'timeout' || r.err >= 500) ? new Promise(function(f){ setTimeout(f, 1200); }).then(function(){ return go(left - 1); }) : r; });
  }
  return go(1); };
/* Заявка с сайта: «Я не робот» → CRM и письмо одновременно. o: { form, src, name, phone, extra }.
   state: ok, cancel (окно закрыли), fail. При ok есть done — окончательный итог, известен после ответа CRM:
   lead — сохранена без признаков спама; review — сохранена, но подозрительная; again — повтор той же заявки; mail — CRM недоступна, приняла только почта. */
window.dmLead = window.dmLead || function(o){
  var SM = window.SM || {}, F = dmG.flags(o.form), honey = F.indexOf('honey') >= 0, page = location.href.replace(/#calc=.*$/, ''), utm = {};
  try { utm = JSON.parse(sessionStorage.getItem('dm_utm') || '{}') || {}; var q = new URLSearchParams(location.search); ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'yclid'].forEach(function(k){ if (q.get(k)) utm[k] = q.get(k); }); sessionStorage.setItem('dm_utm', JSON.stringify(utm)); } catch(e){}
  if (navigator.onLine === false) return Promise.resolve({ state:'fail', err:'offline' });
  return dmCap.token().then(function(tk){
    if (tk === '') return { state:'cancel' };
    window.__dmTk = tk || '';
    var ex = o.extra || {}, b = { name:o.name || '', phone:o.phone, page:page, comment:['Источник: ' + o.src].concat(Object.keys(ex).filter(function(k){ return ex[k] !== '' && ex[k] != null; }).map(function(k){ return k + ': ' + ex[k]; })).join('\n'), _id:dmG.id(o.form, o.phone), _f:F.join(',') };
    try { if (window.dmT && dmT.vid) b.dmvid = dmT.vid; } catch(e){}
    var sg = dmG.sign(o.phone); Object.keys(sg).forEach(function(k){ b[k] = sg[k]; }); Object.keys(utm).forEach(function(k){ b[k] = utm[k]; });
    /* письмо — запасной канал: уходит всегда, кроме явного бота. Засчитываем его, только если почтовый сервис ответил success */
    var body = { _subject:'Заявка с сайта Домилия: ' + o.src, _template:'table', _captcha:'false', 'Источник':o.src, 'Имя':o.name || '—', 'Телефон':o.phone, 'Страница':page }; [ex, utm].forEach(function(x){ Object.keys(x).forEach(function(k){ body[k] = x[k]; }); });
    var mail = !SM.leadEmail || honey ? Promise.resolve(false) : Promise.race([fetch('https://formsubmit.co/ajax/' + encodeURIComponent(SM.leadEmail), { method:'POST', headers:{ 'Content-Type':'application/json', 'Accept':'application/json' }, body:JSON.stringify(body), keepalive:true }).then(function(r){ return r.json(); }).then(function(j){ return String(j.success) === 'true'; }).catch(function(){ return false; }), new Promise(function(r){ setTimeout(function(){ r(false); }, 15000); })]);
    var err, kind = window.dmPost(SM.crm, b).then(function(c){ err = c.err; return c.ok ? (c.review ? 'review' : c.again ? 'again' : 'lead') : mail.then(function(m){ return m ? 'mail' : ''; }); }), good = { state:'ok', done:kind };
    /* CRM долго молчит, а письмо уже принято — человеку сразу говорим «принято», но цель не ставим: её решит окончательный ответ CRM */
    return Promise.race([kind.then(function(k){ return k ? good : { state:'fail', err:err }; }), new Promise(function(r){ setTimeout(function(){ mail.then(function(m){ if (m) r(good); }); }, 8000); })]);
  }).catch(function(){ return { state:'fail', err:'net' }; }); };
/* Учёт заявки: одна заявка — одна цель. lead — только заявка в CRM без признаков спама, lead_mail — только почта, подозрительные целей не дают.
   goal — счётчик страницы, next — переход на «Спасибо» (только когда заявка есть в CRM). */
window.dmDone = window.dmDone || function(r, goal, next){ return r.done.then(function(k){
  var lead = k === 'lead' && dmG.once('lead');
  if (lead){ goal('lead'); goal('spasibo'); }
  if (k === 'mail' && dmG.once('lead_mail')) goal('lead_mail');
  try { if (window.dmT) dmT.ev(k === 'lead' ? 'L' : 'g', k === 'lead' ? 'form' : k === 'mail' ? 'lead_mail' : 'lead_' + k); } catch(e){}
  if (k === 'lead' || k === 'again'){ dmG.thanks(lead); next(); }
  return k; }); };
/* текст ошибки: введённые данные остаются в форме, повтор возможен */
window.dmFail = window.dmFail || function(r, tel){ return (r && r.err === 'offline' ? 'Нет связи, заявка не отправлена. Проверьте интернет и нажмите ещё раз' : r && r.err === 429 ? 'Слишком много попыток подряд, заявка не отправлена' : 'Не получилось отправить заявку. Нажмите ещё раз') + ' или позвоните: ' + tel; };
/* <<< заявки */
/* Домилия — новая главная. Все настройки берутся из /assets/data.js (меняются в админке). */
(function(){
  'use strict';
  var SM = window.SM || {};
  var $ = function(s, r){ return (r || document).querySelector(s); };
  var $$ = function(s, r){ return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function(t){ return String(t == null ? '' : t).replace(/[&<>"]/g, function(c){ return { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;' }[c]; }); };

  /* ---------- Контакты из админки ---------- */
  var PHONE = SM.phone || '+7 (992) 001-43-88';
  var TEL = 'tel:+' + PHONE.replace(/\D/g, '').replace(/^8/, '7');
  $$('[data-phone]').forEach(function(el){ el.textContent = PHONE; });
  $$('[data-tel]').forEach(function(el){ el.setAttribute('href', TEL); });
  var email = (SM.company && SM.company.email) || '';
  $$('[data-email]').forEach(function(el){ if (email) el.innerHTML = '<a href="mailto:' + esc(email) + '">' + esc(email) + '</a>'; else el.remove(); });
  $$('[data-year]').forEach(function(el){ el.textContent = new Date().getFullYear(); });

  /* Мессенджер: только MAX (ссылка на чат — data.js → max, меняется в админке). ВКонтакте — data.js → vk. */
  var MAX = SM.max || '';
  var MESS = [['mx', 'Написать в MAX', MAX], ['vk', 'ВКонтакте', SM.vk || '']].filter(function(m){ return m[2]; });
  $$('[data-mess]').forEach(function(box){
    if (!MESS.length){ box.remove(); return; }
    box.innerHTML = MESS.map(function(m){ return '<a class="' + m[0] + '" href="' + esc(m[2]) + '" target="_blank" rel="noopener">' + m[1] + '</a>'; }).join('');
  });
  $$('[data-mess-top]').forEach(function(box){
    box.innerHTML = MESS.map(function(m){ return '<a href="' + esc(m[2]) + '" target="_blank" rel="noopener">' + (m[0] === 'mx' ? 'MAX' : m[1]) + '</a>'; }).join('');
  });
  $$('[data-max]').forEach(function(a){ if (MAX){ a.href = MAX; a.target = '_blank'; a.rel = 'noopener'; a.hidden = false; } });
  if (MAX) $$('[data-mb-cb]').forEach(function(b){ b.hidden = true; });

  /* ---------- Яндекс Метрика (номер счётчика — в data.js → ym) ---------- */
  var YM = +SM.ym || 0;
  if (YM){
    (function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window, document, 'script', 'https://mc.yandex.ru/metrika/tag.js', 'ym');
    window.ym(YM, 'init', { clickmap:true, trackLinks:true, accurateTrackBounce:true, webvisor:true });
  }
  function goal(n){ try { if (YM && window.ym) window.ym(YM, 'reachGoal', n); } catch(e){} }
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a'); if (!a) return;
    var h = a.getAttribute('href') || '';
    if (/^tel:/.test(h)) { if (dmG.ok(e) && dmG.once('phone')) goal('phone'); }
    else if (/max\.ru|vk\.com|vk\.me/.test(h)) goal('messenger');
    else if (/obekty\/[^#]*#smeta/.test(h) && dmG.once('smeta_open')) goal('smeta_open');
  });

  /* ---------- Метки рекламы: запоминаем на весь визит ---------- */
  var UTM_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'yclid'];
  var utm = {};
  try {
    utm = JSON.parse(sessionStorage.getItem('dm_utm') || '{}');
    var q = new URLSearchParams(location.search);
    UTM_KEYS.forEach(function(k){ if (q.get(k)) utm[k] = q.get(k); });
    sessionStorage.setItem('dm_utm', JSON.stringify(utm));
  } catch(e){}

  /* ---------- Меню ---------- */
  $$('.dd').forEach(function(dd){
    var b = $('button', dd);
    b.addEventListener('click', function(e){ e.stopPropagation(); var open = !dd.classList.contains('open'); $$('.dd.open').forEach(function(x){ x.classList.remove('open'); $('button', x).setAttribute('aria-expanded', 'false'); }); if (open){ dd.classList.add('open'); b.setAttribute('aria-expanded', 'true'); } });
    dd.addEventListener('mouseenter', function(){ if (matchMedia('(hover:hover)').matches){ dd.classList.add('open'); b.setAttribute('aria-expanded', 'true'); } });
    dd.addEventListener('mouseleave', function(){ if (matchMedia('(hover:hover)').matches){ dd.classList.remove('open'); b.setAttribute('aria-expanded', 'false'); } });
  });
  document.addEventListener('click', function(){ $$('.dd.open').forEach(function(x){ x.classList.remove('open'); }); });
  var drawer = $('#drawer') || document.createElement('div');
  $$('[data-burger]').forEach(function(b){ b.addEventListener('click', function(){ drawer.classList.add('open'); document.body.style.overflow = 'hidden'; }); });
  drawer.addEventListener('click', function(e){ if (e.target === drawer || e.target.closest('[data-close]') || e.target.closest('a')){ drawer.classList.remove('open'); document.body.style.overflow = ''; } });

  /* ---------- Окно «Заказать звонок» ---------- */
  var modal = $('#cbModal');
  function openCb(){ drawer.classList.remove('open'); modal.classList.add('open'); document.body.style.overflow = 'hidden'; goal('callback_open'); setTimeout(function(){ var i = $('input[type=tel]', modal); if (i) i.focus(); }, 50); }
  function closeCb(){ modal.classList.remove('open'); document.body.style.overflow = ''; }
  $$('[data-callback]').forEach(function(b){ b.addEventListener('click', openCb); });
  modal.addEventListener('click', function(e){ if (e.target === modal || e.target.closest('[data-close]')) closeCb(); });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape'){ closeCb(); drawer.classList.remove('open'); document.body.style.overflow = ''; } });

  /* ---------- Маска телефона ---------- */
  function fmt(v){
    var d = v.replace(/\D/g, ''); if (!d) return '';
    if (d[0] === '8') d = '7' + d.slice(1); if (d[0] !== '7') d = '7' + d; d = d.slice(0, 11);
    var r = '+7'; if (d.length > 1) r += ' (' + d.slice(1, 4); if (d.length >= 4) r += ')'; if (d.length > 4) r += ' ' + d.slice(4, 7); if (d.length > 7) r += '-' + d.slice(7, 9); if (d.length > 9) r += '-' + d.slice(9, 11);
    return r;
  }
  $$('input[type=tel]').forEach(function(i){
    i.addEventListener('input', function(){ i.value = fmt(i.value); });
    i.addEventListener('focus', function(){ if (!i.value) i.value = '+7 '; });
    i.addEventListener('blur', function(){ if (i.value.replace(/\D/g, '').length <= 1) i.value = ''; });
  });

  /* отправка — dmLead в общем коде форм (начало файла): CRM и письмо одновременно, успех только после ответа сервера */

  document.addEventListener('change', function(e){ if (e.target.name === 'consent' && e.target.checked) e.target.closest('.consent').classList.remove('need'); });
  $$('form[data-lead]').forEach(function(f){
    f.addEventListener('submit', function(e){
      e.preventDefault();
      var res = $('.res', f), btn = $('button[type=submit]', f), ph = $('input[type=tel]', f), nm = $('input[name=name]', f), c = $('input[name=consent]', f), hp = $('input[name=_honey]', f);
      function show(cls, t){ res.hidden = false; res.className = 'res ' + cls; res.textContent = t; }
      if (btn.disabled) return;
      if (dmG.bot(f)){ show('err', 'Не получилось отправить заявку. Позвоните: ' + PHONE); return; }
      var num = dmG.phone(ph.value); if (!num){ show('err', 'Проверьте номер телефона: нужно 10 цифр после +7.'); ph.focus(); return; } ph.value = num;
      if (c && !c.checked){ c.closest('.consent').classList.add('need'); show('err', 'Отметьте согласие на обработку данных.'); return; }
      var extra = {};
      if (f.closest('#calc')) extra = calcSummary();
      btn.disabled = true; show('', 'Отправляем…');
      dmLead({ form:f, src:f.getAttribute('data-lead'), name:nm ? nm.value.trim() : '', phone:num, extra:extra }).then(function(r){
        btn.disabled = false;
        if (r.state === 'cancel'){ show('err', 'Подтвердите, что вы не робот, и нажмите ещё раз.'); return; }
        if (r.state !== 'ok'){ show('err', dmFail(r, PHONE)); return; }
        btn.disabled = true; show('ok', 'Заявка отправлена! Перезвоним в рабочее время.');
        f.reset();
        dmDone(r, goal, function(){ setTimeout(function(){ location.href = '/spasibo.html'; }, 1500); });
      });
    });
  });

  /* ---------- Калькулятор ----------
     Цены меняются в админке (data.js → calc). Ключи: cap (под ключ), capital, newb, design, cosm, bathM2,
     минимальные заказы — min_<тип> (у white box свой min_wbox, с косметическим не связан), для ванной bathCap.
     san: in — санузел под ключ внутри ставки, opt — отдельно, прибавляется только по галочке клиента. Туалет, ванная с туалетом, кухня и комната — цены со страниц услуг. Коттедж и коммерция считаются индивидуально. */
  var C = SM.calc || {};
  function cv(k, d){ return C[k] != null && C[k] !== '' ? +C[k] : d; }
  var MAT = { econ:cv('matEcon', 6000), std:cv('matStd', 12000), prem:cv('matPrem', 25000) };
  /* Каждый вид ремонта имеет постоянный id — по нему приходят ссылки со страниц (#calc=<id>).
     cls: flat — квартира (есть жильё и планировка), room — отдельное помещение, ind — только индивидуальная смета.
     cmp — тариф ещё не выбран: показываем сравнение видов ремонта, чтобы не навязывать «под ключ». */
  var INC49 = 'Локальная подготовка стен, обои или окраска подготовленных стен, ламинат, натяжные потолки, плинтусы, двери';   /* косметический и white box: состав один, минимум разный */
  /* least: [площадь, недели] — минимальный срок начиная с этой площади; когда расчёт по d даёт больше, показываем его */
  var TYPES = [
    { id:'flat', cls:'flat', name:'Квартира: сравнить виды ремонта', cmp:['cosm', 'newb', 'turnkey', 'capital'] },
    { id:'turnkey', cls:'flat', name:'Квартира под ключ', rate:cv('cap', 13900), min:cv('min_turnkey', 300000), d:[38, 0.7], mat:'std', gift:false, san:'in', inc:'Черновые и чистовые работы, санузел под ключ, подготовка стен под покраску, двери, уборка' },
    { id:'newb', cls:'flat', house:'new', name:'Новостройка без отделки', rate:cv('newb', 9900), min:cv('min_newb', 270000), d:[30, 0.6], least:[38, 9], mat:'std', gift:false, san:'opt', inc:'Штукатурка, стяжка, электрика и сантехника по смете, обои, ламинат, натяжные потолки, двери, плинтусы, уборка', note:'Подготовка стен под покраску и укладка кварцвинила считаются отдельно.' },
    { id:'wbox', cls:'flat', house:'wb', name:'White Box: чистовые работы', rate:cv('cosm', 4900), min:cv('min_wbox', 150000), wk:'от 5 недель', mat:'econ', gift:false, san:'opt', inc:INC49, note:'Чистовая отделка после застройщика. Штукатурка по маякам, стяжка, замена электрики и труб считаются отдельно.' },
    { id:'vtor', cls:'flat', house:'old', name:'Вторичка: сравнить капитальный и косметический', cmp:['capital', 'cosm'] },
    { id:'capital', cls:'flat', house:'old', name:'Капитальный ремонт квартиры (вторичка)', rate:cv('capital', 14900), min:cv('min_capital', 330000), d:[45, 0.8], mat:'std', gift:true, inc:'Демонтаж, новая проводка и трубы, выравнивание, чистовая отделка' },
    { id:'design', cls:'flat', name:'Дизайнерский ремонт', rate:cv('design', 19900), min:cv('min_design', 450000), d:[55, 1.0], mat:'prem', gift:true, inc:'Сложные потолки, скрытые двери, подсветка, авторский надзор' },
    { id:'cosm', cls:'flat', name:'Косметический ремонт', rate:cv('cosm', 4900), min:cv('min_cosm', 120000), d:[16, 0.4], mat:'econ', gift:false, san:'opt', inc:INC49, note:'Обновляем существующую отделку. Демонтаж старой отделки, штукатурка по маякам, стяжка, замена электрики и труб считаются отдельно.' },
    { id:'bath', cls:'room', area:4, name:'Ванная или совмещённый санузел под ключ', rate:cv('bathM2', 39900), min:cv('bathCap', 149000), d:[14, 1.5], mat:'', gift:false, inc:'Демонтаж, гидроизоляция, разводка, плитка, инсталляция' },
    { id:'toilet', cls:'room', area:1.5, name:'Отдельный туалет под ключ', fix:89000, upto:1.5, wk:'от 2 недель', mat:'', gift:false, inc:'Замена труб от стояка, инсталляция, плитка, короб с люком', note:'Цена для туалета 1–1,5 м². Для большей площади сумму назовём после замера.' },
    { id:'tbath', cls:'room', area:4.5, name:'Ванная и отдельный туалет вместе', fix:229000, wk:'от 4 недель', mat:'', gift:false, inc:'Оба помещения: демонтаж, разводка, гидроизоляция, плитка, сантехника', note:'Это стартовая цена за оба помещения. Она зависит от площади и отделки, точную сумму назовём после замера.' },
    { id:'kitchen', cls:'room', area:10, name:'Кухня под ключ', rate:cv('cap', 13900), min:120000, wk:'от 3 недель', mat:'std', gift:false, inc:'Электрика под технику, вода, выравнивание, фартук, пол, потолок', note:'Гарнитур и техника считаются отдельно.' },
    { id:'room', cls:'room', area:15, name:'Одна комната: сравнить виды ремонта', cmp:['r_cosm', 'r_cap'] },
    { id:'r_cosm', hid:true, cls:'room', name:'Комната, косметический ремонт', rate:cv('cosm', 4900), min:120000, wk:'от 2 недель', mat:'econ' },
    { id:'r_cap', hid:true, cls:'room', name:'Комната, капитальный ремонт', rate:cv('capital', 14900), min:120000, wk:'от 4 недель', mat:'std' },
    { id:'comm', cls:'ind', area:100, name:'Коммерческое помещение', ind:true },
    { id:'cottage', cls:'ind', area:150, name:'Коттедж или дом', ind:true }
  ];
  /* Капитальный ремонт вторички с демонтажем: утверждённые минимальные сроки, та же таблица на /uslugi/remont-vtorichki.html.
     Для других площадей срока нет — пишем «уточним после замера», цену показываем. Студия и евротрёшка считаются по-прежнему. */
  var CAPW = { '1k':[31, 38, 12, 'однокомнатной'], '2k':[44, 56, 14, 'двухкомнатной'], '3k':[58, 75, 16, 'трёхкомнатной'] }, LATER = 'уточним после замера';
  function capTerm(a){
    if (st.house === 'new' || st.house === 'wb') return { term:LATER };
    var k = st.layout; if (k && !CAPW[k]) return null;
    if (!k) k = Object.keys(CAPW).filter(function(x){ return a >= CAPW[x][0] && a <= CAPW[x][1]; })[0];
    var c = CAPW[k]; if (!c || a < c[0] || a > c[1]) return { term:LATER };
    return { term:'от ' + weeks(c[2]), who:st.layout ? '' : 'для типовой ' + c[3] + ', ' + c[0] + '–' + c[1] + '\u00a0м²' };
  }
  function termText(r){ return r.term === LATER ? 'срок уточним после замера' : r.term + (r.who ? ' ' + r.who : ''); }
  var HOUSES = { '':'Не указано', 'new':'Новостройка без отделки', wb:'Новостройка с white box', old:'Вторичка' };
  var LAYOUTS = { '':['Не указана', 0], st:['Студия', 28], '1k':['Однокомнатная', 38], '2k':['Двухкомнатная', 56], '3k':['Трёхкомнатная', 75], e3:['Евротрёшка', 60] };
  function typeOf(id){ return TYPES.filter(function(t){ return t.id === id; })[0]; }
  var sel = $('#cType'), areaIn = $('#cAreaIn'), rng = $('#cRange'), resBox = $('#cRes'), hs = $('#cHouse'), ls = $('#cLayout'), areaErr = $('#cAreaErr');
  sel.innerHTML = TYPES.filter(function(t){ return !t.hid; }).map(function(t){ return '<option value="' + t.id + '">' + esc(t.name) + '</option>'; }).join('');
  hs.innerHTML = Object.keys(HOUSES).map(function(k){ return '<option value="' + k + '">' + HOUSES[k] + '</option>'; }).join('');
  ls.innerHTML = Object.keys(LAYOUTS).map(function(k){ return '<option value="' + k + '">' + LAYOUTS[k][0] + '</option>'; }).join('');
  /* площадь помним отдельно для квартиры и для помещения, чтобы 56 м² квартиры не превратились в ванную */
  var st = { t:typeOf('turnkey'), area:50, own:{}, mem:{}, house:'', layout:'', san:false, sanV:'', sanBad:false };   /* san — клиент сам добавил санузел, sanV — его площадь, как введена; пусто — клиент её не знает, считаем минимум.
     sanBad — площадь была введена с ошибкой до перезагрузки или перехода: пустое поле тогда не означает «посчитать по минимуму» */
  function rub(n){ return Math.round(n).toLocaleString('ru-RU') + ' ₽'; }
  function rnd(n){ return Math.round(n / 1000) * 1000; }
  function m2(a){ return String(a).replace('.', ',') + ' м²'; }
  function weeks(w){ var m = w % 100, l = w % 10; if (m > 10 && m < 20) return w + ' недель'; if (l === 1) return w + ' неделя'; if (l > 1 && l < 5) return w + ' недели'; return w + ' недель'; }
  /* «3,96» и «3.96» → 3.96. Проверяем всю строку: «3,9,6», «56abc», «3,» и три знака после запятой — ошибка, а не «примерно 3,9» */
  function parseArea(v){ v = String(v == null ? '' : v).trim(); return /^\d{1,4}([.,]\d{1,2})?$/.test(v) ? parseFloat(v.replace(',', '.')) : NaN; }
  /* санузел под ключ к тарифу, где он не входит: площадь помещения × ставка или минимум; из площади квартиры не вычитаем */
  function sanWrong(){ var v = String(st.sanV).trim(), a = parseArea(v); return st.san && (v ? !(a >= 1 && a <= 50) : st.sanBad); }
  function sanCalc(){
    if (st.t.san !== 'opt' || !st.san) return null; if (sanWrong()) return { bad:true };
    var min = cv('bathCap', 149000), v = String(st.sanV).trim(), a = parseArea(v); if (!v) return { sum:min, a:0 };
    return { sum:Math.round(Math.max(a * cv('bathM2', 39900), min)), a:a };
  }
  function sanName(s){ return s.a ? 'Санузел под ключ, ' + m2(s.a) : 'Санузел по минимальной цене'; }
  function term(t, a){
    var w = Math.max(2, Math.round((t.d[0] + t.d[1] * a) / 7)), m = t.least;
    return m && a >= m[0] && w < m[1] ? 'от ' + weeks(m[1]) : '≈ ' + weeks(w);
  }
  function price(t, a){
    var raw = t.fix || t.rate * a, sum = t.fix || Math.max(raw, t.min);
    return { type:t.name, area:a, rate:t.rate || 0, sum:Math.round(sum), raw:Math.round(raw), minUsed:!t.fix && raw < t.min, min:t.min || 0, over:!!(t.upto && a > t.upto),
      term:t.wk || term(t, a), mat:t.mat ? rnd(MAT[t.mat] * a) : 0, gift:t.gift, inc:t.inc, note:t.note || '', san:t.san || '' };
  }
  function result(){
    var t = st.t, a = st.area;
    if (t.ind) return { ind:true, type:t.name, area:a };
    if (t.cmp) return { cmp:t.cmp.map(function(id){ var x = typeOf(id), r = price(x, a); r.id = id; r.pick = !x.hid; return r; }), type:t.name, area:a };
    var r = price(t, a), s = sanCalc(), w = t.id === 'capital' && capTerm(a); if (w){ r.term = w.term; r.who = w.who || ''; }
    r.base = r.sum; if (s){ if (s.bad) return null; r.bath = s; r.sum += s.sum; }
    return r;
  }
  var FINE = 'Материалы, доставка, разгрузка и подъём не входят в стоимость работ. Расчёт предварительный: точную смету составим после бесплатного замера и закрепим в договоре.';
  function calc(){
    if (st.bad){ resBox.innerHTML = '<div class="c-ind"><b>Расчёта пока нет</b><span>Введите площадь цифрами, от 1 до 2000 м², и стоимость появится здесь.</span></div>'; return null; }
    var r = result(), box = $('#cSan'), s = sanCalc(), sb = !!(s && s.bad);
    box.hidden = st.t.san !== 'opt'; $('#cSanA').hidden = !st.san; $('#cSanErr').hidden = $('#cSanMin').hidden = !sb; $('#cSanIn').setAttribute('aria-invalid', sb ? 'true' : 'false'); actions(!r);
    if (!r){ resBox.innerHTML = '<div class="c-ind"><b>Расчёта пока нет</b><span>Введите площадь санузла или выберите расчёт по минимальной цене.</span></div>'; return null; }
    if (r.ind){
      resBox.innerHTML = '<div class="c-ind"><b>Смету составим индивидуально</b><span>Для коммерческих помещений и домов цена зависит от проекта, инженерных систем и материалов. Инженер приедет на бесплатный замер и пришлёт смету за 1–2 дня.</span></div>';
    } else if (r.cmp){
      resBox.innerHTML = '<div class="c-ind"><b>Стоимость работ для ' + m2(r.area) + '</b><span>Выберите вид ремонта, чтобы увидеть срок, состав работ и ориентир по материалам.</span></div><div class="c-rows c-cmp">'
        + r.cmp.map(function(x){ var n = esc(x.type) + (x.minUsed ? ' <i>минимальный заказ</i>' : '') + (x.san ? ' <i>' + (x.san === 'in' ? 'с санузлом' : 'без санузла') + '</i>' : ''); return '<div>' + (x.pick ? '<button type="button" data-pick="' + x.id + '">' + n + '</button>' : '<span>' + n + '</span>') + '<b>от ' + rub(x.sum) + '</b></div>'; }).join('')
        + '</div><div class="c-note">' + FINE + '</div>';
    } else {
      resBox.innerHTML = '<div class="c-top"><div><small>Стоимость работ, ' + esc(r.type.charAt(0).toLowerCase() + r.type.slice(1)) + ' · ' + m2(r.area) + (r.bath ? ', с санузлом' : r.san === 'opt' ? ', без санузла' : r.san === 'in' ? ', санузел включён' : '') + '</small><b>от ' + rub(r.sum) + '</b></div><div class="c-days"><small>Срок</small><b>' + r.term + '</b>' + (r.who ? '<small>' + r.who + '</small>' : '') + '</div></div>'
        + '<div class="c-rows">'
        + (r.bath ? '<div><span>Работы по тарифу</span><b>от ' + rub(r.base) + '</b></div><div><span>' + sanName(r.bath) + '</span><b>от ' + rub(r.bath.sum) + '</b></div>' : '')
        + (r.rate ? '<div><span>Ставка за работы</span><b>от ' + rub(r.rate) + '/м²</b></div>' : '')
        + (r.rate && r.min && !r.minUsed ? '<div><span>Минимальный заказ</span><b>' + rub(r.min) + '</b></div>' : '')
        + '<div><span>Что входит</span><b>' + esc(r.inc) + '</b></div>'
        + (r.mat ? '<div><span>Материалы, ориентировочно</span><b>от ' + rub(r.mat) + '</b></div>' : '<div><span>Материалы</span><b>по вашему выбору, считаем отдельно</b></div>')
        + (r.gift ? '<div><span>Дизайн-проект</span><b>в подарок</b></div>' : '')
        + '</div>'
        + (r.minUsed ? '<div class="c-note warn">' + minText(r) + '</div>' : '')
        + (r.note ? '<div class="c-note' + (r.over ? ' warn' : '') + '">' + esc(r.note) + '</div>' : '')
        + '<div class="c-note">' + FINE + '</div>';
    }
    return r;
  }
  function minText(r){ return 'По площади — ' + rub(r.raw) + '. Действует минимальный заказ ' + rub(r.min) + '.'; }
  function calcSum(r){
    if (r.ind) return 'индивидуально';
    if (r.cmp) return r.cmp.map(function(x){ return x.type + (x.san === 'opt' ? ' без санузла' : x.san === 'in' ? ' с санузлом' : '') + ' от ' + rub(x.sum); }).join('; ');
    return 'от ' + rub(r.sum) + (r.bath ? ' (работы по тарифу от ' + rub(r.base) + ' + ' + sanName(r.bath).toLowerCase() + ' от ' + rub(r.bath.sum) + ')' : r.san === 'opt' ? ' без санузла' : r.san === 'in' ? ', санузел включён' : '') + ', ' + termText(r) + (r.minUsed ? ' (учтён минимальный заказ)' : '');
  }
  function calcText(r){ return r.type + ', ' + m2(r.area) + ': ' + (r.ind ? 'смета индивидуально' : calcSum(r)); }
  /* уходит в CRM и письмо вместе с заявкой */
  function calcSummary(){
    var r = calc(), o = { 'Что ремонтируем':st.t.name, 'Площадь':r ? m2(r.area) + (st.own[st.t.cls] === true ? '' : ' (из примера на сайте)') : st.bad ? 'не указана' : m2(st.area) };
    if (st.t.san) o['Санузел'] = st.t.san === 'in' ? 'входит в тариф' : !st.san ? 'не добавлен' : r && r.bath ? sanName(r.bath) + ', от ' + rub(r.bath.sum) : 'добавлен, площадь указана с ошибкой';
    if (st.t.cls === 'flat'){ if (st.house) o['Жильё'] = HOUSES[st.house]; if (st.layout) o['Планировка'] = LAYOUTS[st.layout][0]; }
    o['Расчёт на сайте'] = r ? calcSum(r) : st.bad ? 'нет, клиент не указал площадь' : 'нет, площадь санузла с ошибкой'; return o;
  }
  /* «Обсудить расчёт в MAX»: MAX не умеет подставлять текст по ссылке, поэтому копируем расчёт и открываем чат */
  var maxCalc = $('[data-max-calc]');
  if (maxCalc && MAX){
    maxCalc.href = MAX; maxCalc.hidden = false;
    maxCalc.addEventListener('click', function(){
      var r = calc(), t = r ? 'Здравствуйте! Посчитал на сайте: ' + calcText(r) + '. Хочу записаться на замер.' : 'Здравствуйте! Хочу обсудить ремонт: ' + st.t.name + '.';
      $('#cHint').textContent = r ? 'Расчёт скопирован — вставьте его в чат' : 'Вопрос скопирован — вставьте его в чат';
      try { navigator.clipboard.writeText(t).then(function(){ var hn = $('#cHint'); hn.hidden = false; setTimeout(function(){ hn.hidden = true; }, 6000); }); } catch(e){}
      goal('messenger');
    });
  }
  /* площадь введена с ошибкой: прежнюю сумму не показываем, не скачиваем, не копируем, не сохраняем и не отправляем */
  function actions(off){ $('#cDl').disabled = off; if (maxCalc) maxCalc.textContent = off ? 'Задать вопрос в MAX' : 'Обсудить расчёт в MAX'; }
  function setSan(on, v, wrong){ st.san = !!on; st.sanV = v == null ? '' : String(v); st.sanBad = !!on && !!wrong; $('#cSanOn').checked = st.san; if ($('#cSanIn').value !== st.sanV) $('#cSanIn').value = st.sanV; calc(); }
  function badArea(on){
    st.bad = on; areaErr.hidden = !on; areaIn.setAttribute('aria-invalid', on ? 'true' : 'false');
    actions(on); if (!on) return;
    $('#cHint').hidden = true; delete st.mem[st.t.cls]; st.own[st.t.cls] = false; st.area = 50; calc();
  }
  function setArea(v, from){
    v = parseArea(v);
    if (!(v >= 1 && v <= 2000)){ badArea(true); return; }
    st.area = v; badArea(false); st.mem[st.t.cls] = v;
    if (from) st.own[st.t.cls] = true;
    if (from !== 'in') areaIn.value = String(v).replace('.', ',');
    if (from !== 'rng') rng.value = Math.min(v, +rng.max);
    calc();
  }
  function setType(id){
    var t = typeOf(id); if (!t || t.hid) return;
    var was = st.t.cls, own = st.own[t.cls], bad = st.bad; if (!bad) st.mem[was] = st.area; st.t = t; sel.value = id;
    var flat = t.cls === 'flat'; $$('[data-flat]').forEach(function(x){ x.hidden = !flat; });
    if (t.house) st.house = t.house;   /* вид ремонта сам задаёт жильё: «white box» с пометкой «без отделки» сбивал бы с толку */
    hs.value = st.house; ls.value = st.layout;
    rng.max = t.cls === 'room' ? 30 : (t.ind ? 500 : 200); rng.min = t.cls === 'room' ? 1 : 15; rng.step = t.cls === 'room' ? 0.1 : 1;
    if (bad && t.cls === was){ setArea(areaIn.value); return; }   /* вид сменили, а площадь всё ещё с ошибкой */
    setArea(own ? st.mem[t.cls] : t.area || (t.cls === was ? st.area : st.mem.flat || 50));
  }
  function setLayout(k){ st.layout = LAYOUTS[k] ? k : ''; ls.value = st.layout; if (st.layout && st.own.flat !== true) setArea(LAYOUTS[st.layout][1]); }
  sel.addEventListener('change', function(){ setType(sel.value); goal('calc'); save(); });
  hs.addEventListener('change', function(){ st.house = hs.value; calc(); goal('calc'); save(); });
  ls.addEventListener('change', function(){ setLayout(ls.value); goal('calc'); save(); });
  $('#cSanOn').addEventListener('change', function(){ setSan(this.checked, st.sanV); goal('calc'); save(); });
  $('#cSanIn').addEventListener('input', function(){ setSan(true, this.value); save(); });
  $('#cSanMin').addEventListener('click', function(){ setSan(true, ''); save(); $('#cSanIn').focus(); });
  areaIn.addEventListener('input', function(){ setArea(areaIn.value, 'in'); save(); });
  areaIn.addEventListener('change', function(){ goal('calc'); });
  rng.addEventListener('input', function(){ setArea(rng.value, 'rng'); save(); });
  rng.addEventListener('change', function(){ goal('calc'); });
  resBox.addEventListener('click', function(e){ var b = e.target.closest('[data-pick]'); if (b){ setType(b.getAttribute('data-pick')); goal('calc'); save(); } });

  /* ---------- Предвыбор по ссылке ----------
     #calc=<вид>&a=<площадь>&l=<планировка>&h=<жильё>, например /#calc=turnkey&l=2k&a=56
     Якорь не уходит на сервер: дублей страниц нет, UTM и yclid не затрагиваются. Цели Метрики отсюда не вызываются.
     Старые ссылки /#quiz и /#calc работают как раньше.
     #calc=my — вернуться к своему расчёту: берём сохранённый выбор клиента. t=<вид> — что открыть, если выбора ещё нет;
     a=<площадь> меняет только площадь. Выбор хранится в sessionStorage этой вкладки (вид, площадь, жильё, планировка — без личных данных). */
  var KEEP = 'dm_calc';
  function load(){ try { var s = JSON.parse(sessionStorage.getItem(KEEP) || 'null'); return s && typeOf(s.t) && !typeOf(s.t).hid ? s : null; } catch(e){ return null; } }
  function save(){ if (!st.bad) st.mem[st.t.cls] = st.area; try { sessionStorage.setItem(KEEP, JSON.stringify({ t:st.t.id, mem:st.mem, own:st.own, h:st.house, l:st.layout, san:st.san, sanV:st.san && !sanWrong() ? st.sanV : '', sanBad:!!sanWrong(), hash:location.hash })); } catch(e){} }
  function restore(s){
    st.bad = false; st.area = 50;
    st.own = {}; st.house = HOUSES[s.h] ? s.h : ''; st.layout = ''; setType(s.t); st.house = HOUSES[s.h] ? s.h : ''; hs.value = st.house;
    st.layout = LAYOUTS[s.l] ? s.l : ''; ls.value = st.layout; st.own = s.own || {}; st.mem = s.mem || {};
    var a = parseArea(st.mem[st.t.cls]); if (a >= 1 && a <= 2000) setArea(a);
    setSan(s.san, s.sanV, s.sanBad);
  }
  function fromHash(){
    var h = location.hash; if (h.indexOf('#calc=') !== 0) return false;
    var q = {}; h.slice(1).split('&').forEach(function(p){ var i = p.indexOf('='); if (i > 0) q[p.slice(0, i)] = decodeURIComponent(p.slice(i + 1)); });
    var s = load(), a = parseArea(q.a), okA = a >= 1 && a <= 2000, my = q.calc === 'my', id = my ? q.t || 'flat' : q.calc, t = typeOf(id);
    if (!t || t.hid) return false;
    st.bad = false;
    if (my && s && typeOf(s.t).cls === t.cls){ restore(s); if (okA){ st.own[t.cls] = true; setArea(a); } save(); return true; }
    /* другой раздел (квартира или помещение) или новый вид ремонта: площадь, которую клиент ввёл сам, не теряем */
    st.own = s && s.own || {}; st.mem = s && s.mem || {}; st.house = q.h && HOUSES[q.h] ? q.h : ''; st.layout = '';
    if (!q.h && !t.house && s && t.cls === 'flat') st.house = HOUSES[s.h] ? s.h : '';
    var keep = !okA && st.own[t.cls] && !(q.l && s.l !== q.l) ? parseArea(st.mem[t.cls]) : NaN;
    if (q.l && s && s.l !== q.l) st.own[t.cls] = false;
    setType(id); setLayout(q.l || (t.cls === 'flat' && s && s.l) || '');
    if (!okA && !(keep >= 1)) st.own[t.cls] = false;
    if (okA){ st.own[t.cls] = 'link'; setArea(a); } else if (keep >= 1) setArea(keep);
    /* s=min или s=<площадь> — санузел добавлен; ссылка с готовой площадью без s — расчёт без санузла */
    if (q.s) setSan(true, q.s === 'min' ? '' : q.s.replace('.', ',')); else setSan(!okA && s && s.san, s && s.sanV, s && s.sanBad);
    save(); return true;
  }
  function toCalc(now){ var c = $('#quiz'); if (c) c.scrollIntoView({ block:'start', behavior:now ? 'instant' : 'auto' }); }
  window.addEventListener('hashchange', function(){ if (fromHash()) toCalc(); });
  /* повторное нажатие на ту же ссылку: адрес не меняется и hashchange не срабатывает, поэтому открываем расчёт сами */
  document.addEventListener('click', function(e){ var l = e.target.closest && e.target.closest('a[href*="#calc="]'); if (l && !e.defaultPrevented && l.href === location.href && fromHash()) toCalc(); });

  /* «Скачать расчёт» — файл, который открывается в любом браузере и печатается */
  $('#cDl').addEventListener('click', function(){
    var r = calc(); if (!r) return;
    var d = new Date().toLocaleDateString('ru-RU');
    var rows = [['Что ремонтируем', r.type], ['Площадь', m2(r.area)]];
    if (st.t.cls === 'flat'){ if (st.house) rows.push(['Жильё', HOUSES[st.house]]); if (st.layout) rows.push(['Планировка', LAYOUTS[st.layout][0]]); }
    if (r.ind) rows.push(['Стоимость', 'смета составляется индивидуально после замера']);
    else if (r.cmp) r.cmp.forEach(function(x){ rows.push([x.type + (x.san === 'opt' ? ', без санузла' : x.san === 'in' ? ', с санузлом' : ''), 'от ' + rub(x.sum) + (x.minUsed ? ' (минимальный заказ)' : '')]); });
    else {
      if (r.rate) rows.push(['Ставка за работы', 'от ' + rub(r.rate) + '/м²']);
      if (r.rate && r.min && !r.minUsed) rows.push(['Минимальный заказ', rub(r.min)]);
      if (r.bath) rows.push(['Работы по тарифу', 'от ' + rub(r.base)], [sanName(r.bath), 'от ' + rub(r.bath.sum)]);
      else if (r.san) rows.push(['Санузел под ключ', r.san === 'in' ? 'входит в стоимость' : 'не входит, отдельно от ' + rub(cv('bathCap', 149000))]);
      rows.push(['Стоимость работ', 'от ' + rub(r.sum)], ['Срок', r.term + (r.who ? ' ' + r.who : '')], ['Что входит', r.inc], ['Материалы', r.mat ? 'ориентировочно от ' + rub(r.mat) : 'по вашему выбору, считаются отдельно']);
      if (r.gift) rows.push(['Дизайн-проект', 'в подарок']);
      if (r.minUsed) rows.push(['Минимальный заказ', minText(r)]);
      if (r.note) rows.push(['Важно', r.note]);
    }
    var html = '<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Расчёт ремонта — Домилия</title>'
      + '<style>body{font:16px/1.5 Arial,sans-serif;color:#141618;max-width:720px;margin:32px auto;padding:0 20px}h1{font-size:24px;margin:0 0 4px}.m{color:#5A6064;font-size:14px}table{width:100%;border-collapse:collapse;margin:24px 0}td{padding:10px 0;border-bottom:1px solid #E2E5E6;vertical-align:top}td:first-child{color:#5A6064;width:42%}.t{font-size:28px;font-weight:700;color:#007A55}.n{font-size:13px;color:#5A6064}.c{margin-top:24px;padding:16px;background:#E6F4EE}</style></head><body>'
      + '<h1>Предварительный расчёт ремонта</h1><div class="m">Домилия · ремонт квартир в Екатеринбурге · ' + esc(d) + '</div>'
      + (r.ind || r.cmp ? '' : '<p class="t">от ' + esc(rub(r.sum)) + '</p>')
      + '<table>' + rows.map(function(x){ return '<tr><td>' + esc(x[0]) + '</td><td>' + esc(x[1]) + '</td></tr>'; }).join('') + '</table>'
      + '<p class="n">Материалы не входят в стоимость работ. Расчёт предварительный и не является публичной офертой: точную смету инженер составит после бесплатного замера, цена фиксируется в договоре. Оплата по этапам после приёмки, гарантия 3 года.</p>'
      + '<div class="c">Записаться на бесплатный замер: <b>' + esc(PHONE) + '</b>, ежедневно 9:00–21:00 · domilia.ru</div></body></html>';
    var blob = new Blob([html], { type:'text/html;charset=utf-8' }), u = URL.createObjectURL(blob), l = document.createElement('a');
    l.href = u; l.download = 'Расчёт ремонта Домилия.html'; document.body.appendChild(l); l.click(); l.remove();
    setTimeout(function(){ URL.revokeObjectURL(u); }, 2000);
    goal('calc_download');
  });
  setType('turnkey');
  var saved = load(), nav = (performance.getEntriesByType && performance.getEntriesByType('navigation')[0] || {}).type;
  /* «Назад» и обновление страницы: показываем то, что клиент выбрал, а не исходный расчёт из ссылки */
  if (saved && (location.hash.indexOf('#calc=') !== 0 || ((nav === 'back_forward' || nav === 'reload') && saved.hash === location.hash))) restore(saved);
  else if (fromHash()){ toCalc(true); window.addEventListener('load', function(){ toCalc(true); }); }

  /* ---------- Объекты (из админки) ---------- */
  function psrc(p){ var u = typeof p === 'string' ? p : (p && (p.src || p.url)) || ''; return /^\d+$/.test(u) ? '/img/' + u + '.jpg' : u; }
  var PD = (SM.projects || []).filter(function(p){ return p.service === 'dizajn-proekt' && p.photos && p.photos.length; });
  var P = (SM.projects || []).filter(function(p){ return !p.demo && !p.estimate && p.service !== 'dizajn-proekt' && p.photos && p.photos.length; });
  /* сначала целые квартиры, потом отдельные помещения; объект из большой карточки в сетке не повторяем */
  function whole(p){ return p.service !== 'remont-vannoj' && +p.area >= 20 ? 0 : 1; }
  P.sort(function(a, b){ return whole(a) - whole(b); });
  var big = $('#objects [data-fobj]'); if (big) P = P.filter(function(p){ return p.id !== big.getAttribute('data-fobj'); });
  var grid = $('#objGrid');
  if (!P.length){ if (big) grid.hidden = true; else $('#objects').hidden = true; }
  else {
    grid.innerHTML = P.slice(0, 6).map(function(p){
      var ph = p.photos[0], meta = [p.type, p.district].filter(Boolean).join(' · '), sub = [p.area ? String(p.area).replace('.', ',') + ' м²' : '', p.days ? p.days + (p.days % 10 === 1 && p.days % 100 !== 11 ? ' день' : p.days % 10 > 1 && p.days % 10 < 5 && (p.days % 100 < 12 || p.days % 100 > 14) ? ' дня' : ' дней') : ''].filter(Boolean).join(' · ');
      return '<a class="ob" href="/obekty/' + encodeURIComponent(p.id) + '/">'
        + '<span class="im' + (ph && ph.w && ph.h / ph.w > 1.6 ? ' fit" style="--bg:url(' + esc(psrc(ph.sm || ph)).replace(/^(?!\/|https?:)/, '/') + ')' : '') + '"><img src="' + esc(psrc(ph)) + '" alt="' + esc((ph && ph.alt) || p.title) + '" loading="lazy"><i class="ob-n">' + p.photos.length + ' фото</i></span>'
        + '<small>' + esc(meta) + '</small><h3>' + esc(p.title) + '</h3>'
        + '<span class="row"><span>' + esc(sub) + '</span><b>' + esc(p.price || '') + '</b></span></a>';
    }).join('');
    if (true){ var hd = document.querySelector('#objects .sec-head'), dl = document.createElement('a'); dl.className = 'btn btn-line btn-sm'; dl.href = '/dizajn-proekty.html'; dl.textContent = 'Дизайн-проекты' + (PD.length ? ' · ' + PD.length : ''); var lk = hd && hd.querySelector('a.btn'); if (lk){ var wr = document.createElement('div'); wr.className = 'sec-acts'; lk.parentNode.insertBefore(wr, lk); wr.appendChild(lk); wr.appendChild(dl); } }
  }

  /* ---------- Рейтинг и отзывы с Яндекс Карт и 2ГИС (всё из админки) ----------
     Оценку показывают только официальные виджеты площадок: число из админки и среднее по своим карточкам за рейтинг карт не выдаём.
     Если в ссылке Яндекс Карт есть номер организации, показываем официальный бейдж Яндекса с рейтингом. */
  var YM_URL = SM.yandexMaps || '', GIS_URL = SM.gis || '';
  var orgId = (String(SM.yaWidget || '').match(/rating-badge\/(\d{5,})/) || [])[1] || (YM_URL.match(/\/org\/(?:[^\/]+\/)?(\d{5,})/) || [])[1] || '';
  if (!YM_URL && orgId) YM_URL = 'https://yandex.ru/maps/org/' + orgId + '/';
  /* 2ГИС: из кода виджета (iframe) берём номер организации и филиала */
  var GW = String(SM.gisWidget || '') + ' ' + GIS_URL;
  var gisOrg = (GW.match(/org_id=(\d{5,})/) || [])[1] || '', gisBr = (GW.match(/branch_id=(\d{5,})/) || [])[1] || (GIS_URL.match(/\/firm\/(\d{5,})/) || [])[1] || '';
  if (!GIS_URL && gisBr) GIS_URL = 'https://2gis.ru/ekaterinburg/firm/' + gisBr;
  GIS_URL = GIS_URL.replace(/(\/firm\/\d+)\/?$/, '$1/tab/reviews');   /* сразу список отзывов */
  /* нет оценки — нет и звёзд */
  function stars(n){ var k = Math.min(5, Math.round(+n || 0)); return k > 0 ? '<span class="st" role="img" aria-label="Оценка ' + k + ' из 5">' + '★★★★★'.slice(0, k) + '<i>' + '★★★★★'.slice(0, 5 - k) + '</i></span>' : ''; }
  function plural(n, a, b, c){ n = Math.abs(+n) % 100; var l = n % 10; return n > 10 && n < 20 ? c : l === 1 ? a : l > 1 && l < 5 ? b : c; }
  function rateBadges(){
    var h = '';
    if (orgId) h += '<a class="rb rb-ya-w" href="' + esc(YM_URL) + '" target="_blank" rel="noopener" aria-label="Отзывы на Яндекс Картах"><iframe src="https://yandex.ru/sprav/widget/rating-badge/' + orgId + '?type=rating" width="150" height="50" loading="lazy" title="Рейтинг на Яндекс Картах"></iframe></a>';
    else if (YM_URL) h += '<a class="rb rb-ya" href="' + esc(YM_URL) + '" target="_blank" rel="noopener"><span class="rb-ic">Я</span><span><b>Яндекс Карты</b><small>отзывы о нас</small></span></a>';
    if (gisOrg) h += '<a class="rb rb-ya-w rb-gis-w" href="' + esc(GIS_URL) + '" target="_blank" rel="noopener" aria-label="Отзывы в 2ГИС"><iframe src="https://widget.2gis.ru/api/widget?org_id=' + gisOrg + (gisBr ? '&branch_id=' + gisBr : '') + '&size=medium&theme=' + (SM.gisTheme === 'dark' ? 'dark' : 'light') + '" width="150" height="50" loading="lazy" title="Рейтинг в 2ГИС"></iframe></a>';
    else if (GIS_URL) h += '<a class="rb rb-gis" href="' + esc(GIS_URL) + '" target="_blank" rel="noopener"><span class="rb-ic">2</span><span><b>2ГИС</b><small>отзывы о нас</small></span></a>';
    return h;
  }
  var heroRate = $('#heroRate');
  if (heroRate && (YM_URL || GIS_URL)){
    heroRate.innerHTML = '<div class="hr-badges">' + rateBadges() + '</div>';
    heroRate.hidden = false;
  }
  $('#rates').innerHTML = rateBadges();

  /* Отзывы: только настоящие (без пометки «пример»), с фото и источником */
  var SRC = { yandex:'Яндекс Карты', gis:'2ГИС', '2gis':'2ГИС', avito:'Авито', google:'Google' }, SRC_URL = { yandex:YM_URL, gis:GIS_URL, '2gis':GIS_URL };
  function srcTag(k){ return !SRC[k] ? '' : SRC_URL[k] ? '<a class="src-tag" href="' + esc(SRC_URL[k]) + '" target="_blank" rel="noopener" aria-label="Источник: ' + SRC[k] + ', открыть отзывы">' + SRC[k] + '</a>' : '<span class="src-tag">' + SRC[k] + '</span>'; }
  var R = (SM.reviews || []).filter(function(r){ return !r.demo && r.text; });
  if (R.length){
    var rn = $('#revNote'); if (rn) rn.textContent = 'На сайте ' + (R.length % 10 === 1 && R.length % 100 !== 11 ? 'опубликован ' : 'опубликовано ') + R.length + ' ' + plural(R.length, 'отзыв', 'отзыва', 'отзывов') + '.' + (R.every(function(r){ return SRC[r.source]; }) ? (R.length > 1 ? ' Источник указан в каждой карточке.' : ' Источник указан в карточке.') : '');
    $('#reviews').hidden = false; var rl = $('[data-rev-link]'); if (rl) rl.hidden = false;
    $('#revGrid').innerHTML = R.slice(0, 6).map(function(r){
      var p = r.project && (SM.projects || []).filter(function(x){ return !x.demo && x.id === r.project; })[0];
      var ph = r.photo ? psrc(typeof r.photo === 'object' ? (r.photo.sm || r.photo.src) : r.photo) : '';
      return '<article class="rev">'
        + '<div class="who"><span class="ava">' + esc((r.name || '?').trim().charAt(0).toUpperCase()) + '</span><div><b>' + esc(r.name) + '</b><small>' + esc(r.place || '') + '</small></div>' + srcTag(r.source) + '</div>'
        + stars(r.stars)
        + '<p>' + esc(r.text) + '</p>'
        + (ph ? '<span class="rv-ph"><img src="' + esc(ph) + '" alt="Фото из отзыва" loading="lazy"></span>' : '')
        + '<span class="src">' + [esc(r.work || ''), esc(r.date || '')].filter(Boolean).join(' · ') + (p ? '<a class="rv-obj" href="/obekty/' + encodeURIComponent(p.id) + '/">Объект: ' + esc(p.title) + '</a>' : '') + '</span></article>';
    }).join('');
  }

  /* уведомление о cookie показывает общий скрипт шапки (nav.js) */
})();
