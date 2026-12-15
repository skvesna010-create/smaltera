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

  /* ---------- Отправка заявок ----------
     Заявка уходит СРАЗУ в два места:
     1) в CRM «Домилия Про» (адрес в data.js → crm);
     2) на почту (data.js → leadEmail) через FormSubmit — как страховка, если CRM недоступна.
     Раньше письмо отправлялось только когда CRM не настроена, поэтому при сбое сервера заявка терялась. */
  function sendCRM(d){
    var url = SM.crm; if (!url) return Promise.resolve(false);
    var b = new URLSearchParams();
    if (d.name) b.append('name', d.name);
    b.append('phone', d.phone);
    b.append('page', location.href);
    try { if (window.dmT && dmT.vid) b.append('dmvid', dmT.vid); } catch(e){}
    Object.keys(utm).forEach(function(k){ if (utm[k]) b.append(k, utm[k]); });
    var com = Object.keys(d.extra || {}).map(function(k){ return k + ': ' + d.extra[k]; });
    com.unshift('Источник: ' + d.src);
    b.append('comment', com.join('\n'));
    if (window.dmG && dmG.sign){ var sg = dmG.sign(d.phone); Object.keys(sg).forEach(function(k){ b.append(k, sg[k]); }); }
    var req = fetch(url, { method:'POST', mode:'no-cors', body:b, keepalive:true }).then(function(){ return true; }).catch(function(){ return false; });
    return Promise.race([req, new Promise(function(r){ setTimeout(function(){ r(false); }, 6000); })]);
  }
  function sendMail(d){
    var to = SM.leadEmail; if (!to) return Promise.resolve(false);
    var body = { _subject:'Заявка с сайта Домилия: ' + d.src, _template:'table', _captcha:'false', 'Источник':d.src, 'Имя':d.name || '—', 'Телефон':d.phone, 'Страница':location.href };
    Object.keys(d.extra || {}).forEach(function(k){ body[k] = d.extra[k]; });
    Object.keys(utm).forEach(function(k){ body[k] = utm[k]; });
    var req = fetch('https://formsubmit.co/ajax/' + encodeURIComponent(to), { method:'POST', headers:{ 'Content-Type':'application/json', 'Accept':'application/json' }, body:JSON.stringify(body), keepalive:true })
      .then(function(r){ return r.json(); }).then(function(j){ return String(j.success) === 'true'; }).catch(function(){ return false; });
    return Promise.race([req, new Promise(function(r){ setTimeout(function(){ r(false); }, 10000); })]);
  }
  function sendLead(d){
    var a = sendCRM(d), b = sendMail(d);
    return new Promise(function(res){
      var left = 2, done = false;
      function one(ok){ left--; if (ok && !done){ done = true; res(true); } else if (!left && !done) res(false); }
      a.then(one); b.then(one);
    });
  }
  window.dmSendLead = sendLead;

  document.addEventListener('change', function(e){ if (e.target.name === 'consent' && e.target.checked) e.target.closest('.consent').classList.remove('need'); });
  $$('form[data-lead]').forEach(function(f){
    f.addEventListener('submit', function(e){
      e.preventDefault();
      var res = $('.res', f), btn = $('button[type=submit]', f), ph = $('input[type=tel]', f), nm = $('input[name=name]', f), c = $('input[name=consent]', f), hp = $('input[name=_honey]', f);
      function show(cls, t){ res.hidden = false; res.className = 'res ' + cls; res.textContent = t; }
      if (dmG.bot(f)){ show('ok', 'Заявка отправлена! Перезвоним в рабочее время.'); f.reset(); return; }   /* бот: без отправки и без цели */
      if (ph.value.replace(/\D/g, '').length !== 11){ show('err', 'Проверьте номер телефона: нужно 10 цифр после +7.'); ph.focus(); return; }
      if (c && !c.checked){ c.closest('.consent').classList.add('need'); show('err', 'Отметьте согласие на обработку данных.'); return; }
      var extra = {};
      if (f.closest('#calc')) extra = calcSummary();
      btn.disabled = true; show('', 'Отправляем…');
      dmCap.token().then(function(tk){ if (tk === ''){ btn.disabled = false; show('err', 'Подтвердите, что вы не робот, и нажмите ещё раз.'); return; } window.__dmTk = tk || '';
      sendLead({ src:f.getAttribute('data-lead'), name:nm ? nm.value.trim() : '', phone:ph.value, extra:extra }).then(function(ok){
        btn.disabled = false;
        if (ok){
          if (tk !== 'x' && dmG.once('lead')) { goal('lead'); goal('spasibo'); } try { window.dmT && dmT.ev('L', 'form'); } catch(e){} dmG.thanks(); show('ok', 'Заявка отправлена! Перезвоним в рабочее время.');
          f.reset();
          setTimeout(function(){ location.href = '/spasibo.html'; }, 1500);
        } else {
          show('err', 'Не получилось отправить. Позвоните нам: ' + PHONE + (MAX ? ' или напишите нам в MAX.' : '.'));
        }
      });
      });
    });
  });

  /* ---------- Калькулятор ----------
     Цены меняются в админке (data.js → calc). Ключи: cap (под ключ), capital, newb, design, cosm, bathM2,
     минимальные заказы — min_<тип>, для ванной bathCap. Коттедж и коммерция считаются индивидуально. */
  var C = SM.calc || {};
  function cv(k, d){ return C[k] != null && C[k] !== '' ? +C[k] : d; }
  var MAT = { econ:cv('matEcon', 6000), std:cv('matStd', 12000), prem:cv('matPrem', 25000) };
  var TYPES = [
    { id:'turnkey', name:'Квартира под ключ', rate:cv('cap', 13900), min:cv('min_turnkey', 300000), d:[38, 0.7], mat:'std', gift:false, inc:'Все черновые и чистовые работы, санузел, двери, свет, уборка' },
    { id:'newb', name:'Новостройка без отделки / white box', rate:cv('newb', 9900), min:cv('min_newb', 270000), d:[30, 0.6], mat:'std', gift:false, inc:'Стяжка, штукатурка, электрика, сантехника, чистовая отделка' },
    { id:'capital', name:'Капитальный ремонт квартиры (вторичка)', rate:cv('capital', 14900), min:cv('min_capital', 330000), d:[45, 0.8], mat:'std', gift:true, inc:'Демонтаж, новая проводка и трубы, выравнивание, чистовая отделка' },
    { id:'design', name:'Дизайнерский ремонт', rate:cv('design', 19900), min:cv('min_design', 450000), d:[55, 1.0], mat:'prem', gift:true, inc:'Сложные потолки, скрытые двери, подсветка, авторский надзор' },
    { id:'cosm', name:'Косметический ремонт', rate:cv('cosm', 4900), min:cv('min_cosm', 120000), d:[16, 0.4], mat:'econ', gift:false, inc:'Покраска или обои, напольные покрытия, потолки, двери' },
    { id:'bath', name:'Ванная или санузел под ключ', rate:cv('bathM2', 39900), min:cv('bathCap', 149000), d:[14, 1.5], mat:'', gift:false, inc:'Демонтаж, гидроизоляция, разводка, плитка, инсталляция', small:true },
    { id:'comm', name:'Коммерческое помещение', ind:true },
    { id:'cottage', name:'Коттедж или дом', ind:true }
  ];
  var sel = $('#cType'), areaIn = $('#cAreaIn'), rng = $('#cRange'), resBox = $('#cRes');
  sel.innerHTML = TYPES.map(function(t){ return '<option value="' + t.id + '">' + esc(t.name) + '</option>'; }).join('');
  var st = { t:TYPES[0], area:50 };
  function rub(n){ return Math.round(n).toLocaleString('ru-RU') + ' ₽'; }
  function rnd(n){ return Math.round(n / 1000) * 1000; }
  function weeks(w){ var m = w % 100, l = w % 10; if (m > 10 && m < 20) return w + ' недель'; if (l === 1) return w + ' неделя'; if (l > 1 && l < 5) return w + ' недели'; return w + ' недель'; }
  function result(){
    var t = st.t, a = st.area;
    if (t.ind) return { ind:true, type:t.name, area:a };
    var raw = t.rate * a, sum = Math.max(raw, t.min), minUsed = raw < t.min;
    var w = Math.max(2, Math.round((t.d[0] + t.d[1] * a) / 7));
    return { type:t.name, area:a, rate:t.rate, sum:rnd(sum), minUsed:minUsed, min:t.min, weeks:w, mat:t.mat ? rnd(MAT[t.mat] * a) : 0, gift:t.gift, inc:t.inc };
  }
  function calc(){
    var r = result();
    if (r.ind){
      resBox.innerHTML = '<div class="c-ind"><b>Смету составим индивидуально</b><span>Для коммерческих помещений и домов цена зависит от проекта, инженерных систем и материалов. Инженер приедет на бесплатный замер и пришлёт смету за 1–2 дня.</span></div>';
    } else {
      resBox.innerHTML = '<div class="c-top"><div><small>Стоимость работ, ' + esc(r.type.toLowerCase()) + ' · ' + r.area + ' м²</small><b>от ' + rub(r.sum) + '</b></div><div class="c-days"><small>Срок</small><b>≈ ' + weeks(r.weeks) + '</b></div></div>'
        + '<div class="c-rows">'
        + '<div><span>Ставка за работы</span><b>от ' + rub(r.rate) + '/м²</b></div>'
        + '<div><span>Что входит</span><b>' + esc(r.inc) + '</b></div>'
        + (r.mat ? '<div><span>Материалы, ориентировочно</span><b>от ' + rub(r.mat) + '</b></div>' : '<div><span>Материалы</span><b>по вашему выбору, считаем отдельно</b></div>')
        + (r.gift ? '<div><span>Дизайн-проект</span><b>в подарок</b></div>' : '')
        + '</div>'
        + (r.minUsed ? '<div class="c-note warn">Учтён минимальный заказ ' + rub(r.min) + ' — при такой площади считаем по нему.</div>' : '')
        + '<div class="c-note">Материалы не входят в стоимость работ. Расчёт предварительный: точную смету составим после бесплатного замера и закрепим в договоре.</div>';
    }
    return r;
  }
  function calcText(r){
    if (r.ind) return r.type + ', ' + r.area + ' м² — смета индивидуально';
    return r.type + ', ' + r.area + ' м²: от ' + rub(r.sum) + ' за работы, срок около ' + weeks(r.weeks) + (r.minUsed ? ' (учтён минимальный заказ)' : '');
  }
  function calcSummary(){ var r = calc(); return { 'Что ремонтируем':r.type, 'Площадь':r.area + ' м²', 'Расчёт на сайте':r.ind ? 'индивидуально' : 'от ' + rub(r.sum) + ', ≈ ' + weeks(r.weeks) }; }
  /* «Обсудить расчёт в MAX»: MAX не умеет подставлять текст по ссылке, поэтому копируем расчёт и открываем чат */
  var maxCalc = $('[data-max-calc]');
  if (maxCalc && MAX){
    maxCalc.href = MAX; maxCalc.hidden = false;
    maxCalc.addEventListener('click', function(){
      var t = 'Здравствуйте! Посчитал на сайте: ' + calcText(calc()) + '. Хочу записаться на замер.';
      try { navigator.clipboard.writeText(t).then(function(){ var hn = $('#cHint'); hn.hidden = false; setTimeout(function(){ hn.hidden = true; }, 6000); }); } catch(e){}
      goal('messenger');
    });
  }
  function setArea(v, from){
    v = Math.round(+v || 0); if (v < 1) return;
    st.area = Math.min(v, 2000);
    if (from !== 'in') areaIn.value = st.area;
    if (from !== 'rng') rng.value = Math.min(st.area, +rng.max);
    calc();
  }
  sel.addEventListener('change', function(){
    st.t = TYPES.filter(function(t){ return t.id === sel.value; })[0];
    if (st.t.small && st.area > 30) setArea(6); else if (!st.t.small && st.area < 15) setArea(50);
    rng.max = st.t.small ? 30 : (st.t.ind ? 500 : 200);
    calc(); goal('calc');
  });
  areaIn.addEventListener('input', function(){ setArea(areaIn.value, 'in'); });
  rng.addEventListener('input', function(){ setArea(rng.value, 'rng'); });
  rng.addEventListener('change', function(){ goal('calc'); });

  /* «Скачать расчёт» — файл, который открывается в любом браузере и печатается */
  $('#cDl').addEventListener('click', function(){
    var r = calc(), d = new Date().toLocaleDateString('ru-RU');
    var rows = r.ind ? [['Что ремонтируем', r.type], ['Площадь', r.area + ' м²'], ['Стоимость', 'смета составляется индивидуально после замера']]
      : [['Что ремонтируем', r.type], ['Площадь', r.area + ' м²'], ['Ставка за работы', 'от ' + rub(r.rate) + '/м²'], ['Стоимость работ', 'от ' + rub(r.sum)], ['Срок', 'около ' + weeks(r.weeks)], ['Что входит', r.inc], ['Материалы', r.mat ? 'ориентировочно от ' + rub(r.mat) : 'по вашему выбору, считаются отдельно']]
        .concat(r.gift ? [['Дизайн-проект', 'в подарок']] : []).concat(r.minUsed ? [['Примечание', 'учтён минимальный заказ ' + rub(r.min)]] : []);
    var html = '<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Расчёт ремонта — Домилия</title>'
      + '<style>body{font:16px/1.5 Arial,sans-serif;color:#141618;max-width:720px;margin:32px auto;padding:0 20px}h1{font-size:24px;margin:0 0 4px}.m{color:#5A6064;font-size:14px}table{width:100%;border-collapse:collapse;margin:24px 0}td{padding:10px 0;border-bottom:1px solid #E2E5E6;vertical-align:top}td:first-child{color:#5A6064;width:42%}.t{font-size:28px;font-weight:700;color:#007A55}.n{font-size:13px;color:#5A6064}.c{margin-top:24px;padding:16px;background:#E6F4EE}</style></head><body>'
      + '<h1>Предварительный расчёт ремонта</h1><div class="m">Домилия · ремонт квартир в Екатеринбурге · ' + esc(d) + '</div>'
      + (r.ind ? '' : '<p class="t">от ' + esc(rub(r.sum)) + '</p>')
      + '<table>' + rows.map(function(x){ return '<tr><td>' + esc(x[0]) + '</td><td>' + esc(x[1]) + '</td></tr>'; }).join('') + '</table>'
      + '<p class="n">Материалы не входят в стоимость работ. Расчёт предварительный и не является публичной офертой: точную смету инженер составит после бесплатного замера, цена фиксируется в договоре. Оплата по этапам после приёмки, гарантия 3 года.</p>'
      + '<div class="c">Записаться на бесплатный замер: <b>' + esc(PHONE) + '</b>, ежедневно 9:00–21:00 · domilia.ru</div></body></html>';
    var blob = new Blob([html], { type:'text/html;charset=utf-8' }), u = URL.createObjectURL(blob), l = document.createElement('a');
    l.href = u; l.download = 'Расчёт ремонта Домилия.html'; document.body.appendChild(l); l.click(); l.remove();
    setTimeout(function(){ URL.revokeObjectURL(u); }, 2000);
    goal('calc_download');
  });
  calc();

  /* ---------- Объекты (из админки) ---------- */
  function psrc(p){ var u = typeof p === 'string' ? p : (p && (p.src || p.url)) || ''; return /^\d+$/.test(u) ? '/img/' + u + '.jpg' : u; }
  var PD = (SM.projects || []).filter(function(p){ return p.service === 'dizajn-proekt' && p.photos && p.photos.length; });
  var P = (SM.projects || []).filter(function(p){ return !p.demo && p.service !== 'dizajn-proekt' && p.photos && p.photos.length; });
  P.sort(function(a, b){ return (a.demo ? 1 : 0) - (b.demo ? 1 : 0); });
  var grid = $('#objGrid');
  if (!P.length) $('#objects').hidden = true;
  else {
    grid.innerHTML = P.slice(0, 6).map(function(p){
      var ph = p.photos[0], meta = [p.type, p.district].filter(Boolean).join(' · '), sub = [p.area ? String(p.area).replace('.', ',') + ' м²' : '', p.days ? p.days + ' дней' : ''].filter(Boolean).join(' · ');
      return '<a class="ob" href="/obekty/' + encodeURIComponent(p.id) + '/">'
        + '<span class="im"><img src="' + esc(psrc(ph)) + '" alt="' + esc((ph && ph.alt) || p.title) + '" loading="lazy"><i class="ob-n">' + p.photos.length + ' фото</i></span>'
        + '<small>' + esc(meta) + '</small><h3>' + esc(p.title) + '</h3>'
        + '<span class="row"><span>' + esc(sub) + '</span><b>' + esc(p.price || '') + '</b></span></a>';
    }).join('');
    if (true){ var hd = document.querySelector('#objects .sec-head'), dl = document.createElement('a'); dl.className = 'btn btn-line btn-sm'; dl.href = '/dizajn-proekty.html'; dl.textContent = 'Дизайн-проекты' + (PD.length ? ' · ' + PD.length : ''); var lk = hd && hd.querySelector('a.btn'); if (lk){ var wr = document.createElement('div'); wr.className = 'sec-acts'; lk.parentNode.insertBefore(wr, lk); wr.appendChild(lk); wr.appendChild(dl); } }
  }

  /* ---------- Рейтинг и отзывы с Яндекс Карт и 2ГИС (всё из админки) ----------
     rating.value / rating.count — общий рейтинг; yandexMaps и gis — ссылки на карточки.
     Если в ссылке Яндекс Карт есть номер организации, показываем официальный бейдж Яндекса с рейтингом. */
  /* рейтинг: количество — не меньше, чем отзывов в админке; если оценка не указана — средняя по отзывам */
  (function(){ var rv = (SM.reviews || []).filter(function(r){ return r && r.text && !r.demo; }), R = SM.rating = SM.rating || {};
    if (rv.length > (+R.count || 0)) R.count = String(rv.length);
    if (!R.value && rv.length){ var s = rv.reduce(function(a, r){ return a + (+r.stars || 5); }, 0) / rv.length; R.value = String(Math.round(s * 10) / 10).replace('.', ','); } })();
  var RT = SM.rating || {}, YM_URL = SM.yandexMaps || '', GIS_URL = SM.gis || '';
  var orgId = (String(SM.yaWidget || '').match(/rating-badge\/(\d{5,})/) || [])[1] || (YM_URL.match(/\/org\/(?:[^\/]+\/)?(\d{5,})/) || [])[1] || '';
  if (!YM_URL && orgId) YM_URL = 'https://yandex.ru/maps/org/' + orgId + '/';
  /* 2ГИС: из кода виджета (iframe) берём номер организации и филиала */
  var GW = String(SM.gisWidget || '') + ' ' + GIS_URL;
  var gisOrg = (GW.match(/org_id=(\d{5,})/) || [])[1] || '', gisBr = (GW.match(/branch_id=(\d{5,})/) || [])[1] || (GIS_URL.match(/\/firm\/(\d{5,})/) || [])[1] || '';
  if (!GIS_URL && gisBr) GIS_URL = 'https://2gis.ru/ekaterinburg/firm/' + gisBr;
  function stars(n){ var k = Math.max(0, Math.min(5, Math.round(+n || 5))); return '★★★★★'.slice(0, k) + '<i>' + '★★★★★'.slice(0, 5 - k) + '</i>'; }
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
  if (heroRate && (RT.value || YM_URL || GIS_URL)){
    heroRate.innerHTML = (RT.value ? '<div class="hr-score"><b>' + esc(String(RT.value).replace('.', ',')) + '</b><span><em>' + stars(RT.value) + '</em><small>' + (RT.count ? esc(RT.count) + ' ' + plural(RT.count, 'отзыв', 'отзыва', 'отзывов') + ' на картах' : 'рейтинг на картах') + '</small></span></div>' : '') + '<div class="hr-badges">' + rateBadges() + '</div>';
    heroRate.hidden = false;
  }
  $('#rates').innerHTML = rateBadges();

  /* Отзывы: только настоящие (без пометки «пример»), с фото и источником */
  var SRC = { yandex:'Яндекс Карты', gis:'2ГИС', '2gis':'2ГИС', avito:'Авито', google:'Google' };
  var R = (SM.reviews || []).filter(function(r){ return !r.demo && r.text; });
  if (R.length){
    $('#reviews').hidden = false; var rl = $('[data-rev-link]'); if (rl) rl.hidden = false;
    $('#revGrid').innerHTML = R.slice(0, 6).map(function(r){
      var p = r.project && (SM.projects || []).filter(function(x){ return x.id === r.project; })[0];
      var ph = r.photo ? psrc(typeof r.photo === 'object' ? (r.photo.sm || r.photo.src) : r.photo) : '';
      return '<article class="rev">'
        + '<div class="who"><span class="ava">' + esc((r.name || '?').trim().charAt(0).toUpperCase()) + '</span><div><b>' + esc(r.name) + '</b><small>' + esc(r.place || '') + '</small></div>' + (SRC[r.source] ? '<span class="src-tag">' + SRC[r.source] + '</span>' : '') + '</div>'
        + '<span class="st">' + stars(r.stars) + '</span>'
        + '<p>' + esc(r.text) + '</p>'
        + (ph ? '<span class="rv-ph"><img src="' + esc(ph) + '" alt="Фото объекта из отзыва" loading="lazy"></span>' : '')
        + '<span class="src">' + (p ? '<a href="/obekty/' + encodeURIComponent(p.id) + '/">' + esc(r.work || p.title) + '</a>' : esc(r.work || '')) + (r.date ? ((p || r.work) ? ' · ' : '') + esc(r.date) : '') + '</span></article>';
    }).join('');
  }

  /* уведомление о cookie показывает общий скрипт шапки (nav.js) */
})();
