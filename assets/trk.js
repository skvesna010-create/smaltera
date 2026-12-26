/* свой счётчик визитов Домилии (программа «Директ» → «Посетители»): источник, прокрутка, блоки, кнопки, заявка + запись визита «как видео» (rrweb).
   Без телефона и имени: поля ввода в записи скрыты. Визит живёт, пока открыта вкладка (30 мин без действий — новый визит). */
(function(){
  var SM = window.SM || {}, m = /^(https?:\/\/[^\/]+)\/lead\/([\w-]+)/.exec(SM.crm || '');
  if (!m || /[?&]notrack/.test(location.search) || navigator.webdriver) { window.dmT = { vid:'', ev:function(){} }; return; }
  var URL_ = m[1] + '/t/' + m[2], rnd = function(){ return (Date.now().toString(36) + Math.random().toString(36).slice(2, 10)).slice(0, 18); };
  var ls = function(k, v){ try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch(e){ return null; } };
  var utm = {}; try { utm = JSON.parse(sessionStorage.getItem('dm_utm') || '{}'); var q = new URLSearchParams(location.search);
    ['utm_source','utm_medium','utm_campaign','utm_term','utm_content','yclid'].forEach(function(k){ if (q.get(k)) utm[k] = q.get(k); }); if (q.get('src')) utm.src = q.get('src'); sessionStorage.setItem('dm_utm', JSON.stringify(utm)); } catch(e){}
  var V = null; try { V = JSON.parse(sessionStorage.getItem('dm_v') || 'null'); } catch(e){}
  if (!V || Date.now() - (V.ts || 0) > 30 * 60e3){ var uid = ls('dm_uid'); if (!uid){ uid = rnd(); ls('dm_uid', uid); }
    V = { vid:rnd(), uid:uid, t0:Date.now(), host:location.host, land:location.pathname.slice(0, 180), ref:document.referrer || '', utm:utm, dev:/Mobi|Android|iPhone/i.test(navigator.userAgent) ? 'm' : 'd', ev:[], dur:0 }; }
  else V.utm = Object.assign({}, utm, V.utm || {});
  var dirty = true, add = function(c, x){ if (V.ev.length >= 290) return; V.ev.push([Math.round((Date.now() - V.t0) / 1000), c, String(x == null ? '' : x).slice(0, 150)]); dirty = true; };
  var keep = function(){ V.ts = Date.now(); try { sessionStorage.setItem('dm_v', JSON.stringify(V)); } catch(e){} };
  var send = function(){ if (!dirty) return; dirty = false; keep(); var body = JSON.stringify(V);
    try { if (navigator.sendBeacon && navigator.sendBeacon(URL_, new Blob([body], { type:'text/plain' }))) return; } catch(e){}
    try { fetch(URL_, { method:'POST', mode:'no-cors', body:body, keepalive:true, headers:{ 'Content-Type':'text/plain' } }); } catch(e){} };
  var tm = 0, soon = function(){ clearTimeout(tm); tm = setTimeout(send, 1200); };
  var once = {}, g = function(n){ if (once[n]) return; once[n] = 1; add('g', n); soon(); };
  add('p', location.pathname + (document.title ? '|' + document.title.slice(0, 60) : ''));
  var act = Date.now(); ['pointerdown', 'touchstart', 'keydown', 'scroll', 'mousemove'].forEach(function(e){ addEventListener(e, function(){ act = Date.now(); }, { passive:true }); });
  setInterval(function(){ if (document.visibilityState === 'visible' && Date.now() - act < 30e3){ V.dur += 5; dirty = true; } }, 5000);
  var sm = 0; addEventListener('scroll', function(){ var h = document.documentElement.scrollHeight - innerHeight; if (h <= 0) return; var p = Math.min(100, Math.round(scrollY / h * 100)); [25, 50, 75, 100].forEach(function(x){ if (p >= x && sm < x){ sm = x; add('s', x); } }); }, { passive:true });
  if (window.IntersectionObserver){ var seen = {}, io = new IntersectionObserver(function(L){ L.forEach(function(e){ if (!e.isIntersecting) return; var t = (e.target.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 60); if (t && !seen[t]){ seen[t] = 1; add('b', t); } io.unobserve(e.target); }); }, { threshold:.6 });
    setTimeout(function(){ [].slice.call(document.querySelectorAll('main h2, section h2, h2')).slice(0, 30).forEach(function(h){ io.observe(h); }); }, 300); }
  /* действия: телефон, мессенджер, начал вводить телефон, нажал «Отправить» */
  document.addEventListener('click', function(e){ var a = e.target.closest && e.target.closest('a[href]'); if (!a) return; var h = a.getAttribute('href') || '';
    if (/^tel:/.test(h)) g('lp_call'); else if (/max\.ru|wa\.me|whatsapp|t\.me|telegram/i.test(h)) g('lp_messenger'); }, true);
  document.addEventListener('focusin', function(e){ var t = e.target; if (t && t.form && (t.type === 'tel' || /phone/.test(t.name || ''))) g('lp_form_focus'); }, true);
  document.addEventListener('submit', function(e){ var f = e.target; if (f && f.matches && f.matches('form[data-lead], form')) { add('g', 'lp_form_submit'); soon(); } }, true);
  try { if (/spasibo/.test(location.pathname) && sessionStorage.getItem('dm_ty') === '1') g('lp_thanks'); } catch(e){}   /* один раз и только после подтверждённой заявки */
  /* цели Метрики дублируем в свой счётчик: калькулятор и т.п. */
  var GM = { calc:'lp_calc', calc_download:'lp_calc_download', callback_open:'lp_callback_open', lp_quiz_done:'lp_quiz_done' }, wrapped = false, tries = 0;
  (function hook(){ if (wrapped || tries++ > 40) return; if (typeof window.ym === 'function'){ var o = window.ym; window.ym = function(){ try { if (arguments[1] === 'reachGoal' && GM[arguments[2]]) g(GM[arguments[2]]); } catch(e){} return o.apply(this, arguments); }; for (var k in o) try { window.ym[k] = o[k]; } catch(e){} wrapped = true; return; } setTimeout(hook, 500); })();
  setInterval(send, 15000);
  addEventListener('pagehide', send); document.addEventListener('visibilitychange', function(){ if (document.visibilityState === 'hidden') send(); });
  setTimeout(send, 2000);
  /* запись визита «как видео»: поля ввода скрыты, куски раз в 5 сек */
  (function(){
    var RU = m[1] + '/r/' + m[2] + '/' + V.vid + '/', buf = [], size = 0, seq = +(V.rs || 0), stop = null;
    var flush = function(end){ if (!buf.length) return; var body = JSON.stringify(buf); buf = []; size = 0; var u = RU + (seq++); V.rs = seq; keep();
      if (end && body.length < 60000 && navigator.sendBeacon){ try { if (navigator.sendBeacon(u, new Blob([body], { type:'text/plain' }))) return; } catch(e){} }
      try { fetch(u, { method:'POST', mode:'no-cors', body:body, keepalive:body.length < 60000, headers:{ 'Content-Type':'text/plain' } }); } catch(e){} };
    var start = function(){ if (!window.rrwebRecord || stop) return;
      stop = rrwebRecord({ emit:function(e){ buf.push(e); try { size += JSON.stringify(e).length; } catch(x){ size += 500; } if (size > 400000) flush(); }, maskAllInputs:true, inlineStylesheet:true, recordCanvas:false, collectFonts:false,
        sampling:{ mousemove:80, scroll:150, input:'last', media:800 }, blockClass:'rr-block' });
      setInterval(function(){ flush(); }, 5000); addEventListener('pagehide', function(){ flush(true); }); document.addEventListener('visibilitychange', function(){ if (document.visibilityState === 'hidden') flush(true); }); };
    var load = function(){ var s = document.createElement('script'); s.src = '/assets/rr.js?v=1'; s.async = true; s.onload = start; document.head.appendChild(s); };
    var o1 = function(){ if (o1.d) return; o1.d = 1; load(); };
    if (document.readyState === 'complete') setTimeout(o1, 300); else { addEventListener('load', function(){ setTimeout(o1, 300); }); setTimeout(o1, 2500); }
  })();
  window.dmT = { vid:V.vid, ev:function(c, x){ add(c, x); soon(); }, now:send };
})();
