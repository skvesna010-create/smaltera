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
/* Отрисовка объектов, отзывов, видео и команды из assets/data.js */
(function(){
  var SM = window.SM || {}, me = document.currentScript;
  /* примеры оформления (demo) на сайте не показываем — только свои объекты, видео, отзывы и команду */
  ['projects', 'videos', 'reviews', 'team'].forEach(function(k){ if (Array.isArray(SM[k])) SM[k] = SM[k].filter(function(x){ return x && !x.demo; }); });
  var ROOT = me ? me.src.replace(/assets\/pages(\.min)?\.js.*$/, '') : '';
  var anyDemo = false;
  function U(p){ return !p ? '' : /^(https?:|\/|data:)/.test(p) ? p : ROOT + p; }
  function el(tag, cls, txt){ var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function badge(){ anyDemo = true; return el('span', 'demo-badge', 'Пример'); }
  /* фото может быть строкой или объектом { src, sm, alt } */
  function PS(x){ return x && typeof x === 'object' ? x.src : x; }
  function PSM(x){ return x && typeof x === 'object' ? (x.sm || x.src) : x; }
  function PA(x, d){ return x && typeof x === 'object' && x.alt ? x.alt : (d || ''); }
  window.smGoal = window.smGoal || function(n){ try { if (SM.ym && window.ym) ym(SM.ym, 'reachGoal', n); } catch(e){} };
  function embedOf(v){
    if (v.embed) return v.embed;
    var u = v.url || '', m;
    if ((m = u.match(/rutube\.ru\/(?:video|shorts|play\/embed)\/([a-z0-9]+)/i))) return 'https://rutube.ru/play/embed/' + m[1];
    if ((m = u.match(/video(-?\d+)_(\d+)/))) return 'https://vk.com/video_ext.php?oid=' + m[1] + '&id=' + m[2] + '&hd=2&autoplay=1';
    if ((m = u.match(/(?:youtu\.be\/|v=|shorts\/|embed\/)([\w-]{11})/))) return 'https://www.youtube.com/embed/' + m[1] + '?autoplay=1';
    return '';
  }
  function img(src, alt, cls){ var i = new Image(); i.loading = 'lazy'; i.alt = alt || ''; if (cls) i.className = cls; i.src = U(src); i.onerror = function(){ i.style.visibility = 'hidden'; }; return i; }
  /* очень высокий снимок (уже 5:8) в горизонтальной рамке показываем целиком, а края заполняем им же, размытым; wide — то же для панорам */
  function fit(box, x, wide){ var r = x && x.w && x.h ? x.h / x.w : 1, on = r > 1.6 || !!wide && r < .5; box.classList.toggle('fit', on); if (on) box.style.setProperty('--bg', 'url("' + U(PSM(x)) + '")'); return on; }
  function byId(id){ return (SM.projects || []).filter(function(p){ return p.id === id; })[0]; }
  function objUrl(p){ return ROOT + 'obekty/' + encodeURIComponent(p.id) + '/'; }

  /* Для лент выполненных ремонтов и галереи по помещениям берём только готовые работы. */
  function works(){ return (SM.projects || []).filter(function(p){ return !p.estimate; }); }
  /* Общая сетка «Наши объекты»: готовые работы и квартиры со сметой, у которых есть изображения и цена. */
  function inGrid(p){ return !p.estimate || !!(p.photos && p.photos.length && p.price && p.smeta && p.smeta.length); }
  /* ---------- объекты ---------- */
  function projCard(p){
    var a = el('a', p.estimate ? 'pj pj-estimate' : 'pj'); a.href = objUrl(p);
    var ph = el('span', 'pj-ph'); ph.appendChild(img(PSM(p.photos && p.photos[0]), PA(p.photos && p.photos[0], p.title))); fit(ph, p.photos && p.photos[0]);
    if (p.demo) ph.appendChild(badge());
    if (!p.estimate) ph.appendChild(el('span', 'pj-cnt', (p.photos || []).length + ' фото'));
    a.appendChild(ph);
    var tx = el('span', 'pj-tx');
    tx.appendChild(el('small', 'pj-type', [p.type, p.district].filter(Boolean).join(' · ')));
    tx.appendChild(el('b', null, p.estimate ? p.title.replace(/ в Екатеринбурге$/, '').replace(/(\d) м²/g, '$1\u00a0м²') : p.title));
    var m = el('span', 'pj-meta'); [p.area && (!p.estimate || !/м²/.test(p.title)) && String(p.area).replace('.', ',') + ' м²', p.days && plural(p.days, 'день', 'дня', 'дней')].forEach(function(t){ if (t) m.appendChild(el('span', null, t)); }); if (m.firstChild) tx.appendChild(m);
    var rr = roomsOf(p).filter(function(r){ return !/^(до|в процессе)/i.test(r); }); if (rr.length > 1){ var rw = el('span', 'pj-rooms'); rr.slice(0, 4).forEach(function(r){ rw.appendChild(el('span', null, r)); }); if (rr.length > 4) rw.appendChild(el('span', null, '+' + (rr.length - 4))); tx.appendChild(rw); }
    if (p.price) tx.appendChild(el('span', 'pj-price', p.price));
    a.appendChild(tx);
    return a;
  }
  /* категории портфолио — по виду ремонта; объект может входить ещё в несколько: поле cats в data.js, например ["pod-klyuch"] */
  var CATS = [['pod-klyuch', 'Ремонт под ключ', ['remont-pod-klyuch']], ['kapitalnyj', 'Капитальный ремонт', ['kapitalnyj-remont']], ['novostrojki', 'В новостройках', ['remont-v-novostrojke']],
    ['vannye', 'Ванные и санузлы', ['remont-vannoj']], ['dizajnerskij', 'Дизайнерский ремонт', ['dizajnerskij-remont']], ['kosmeticheskij', 'Косметический', ['kosmeticheskij-remont']]];
  function inCat(p, c){ return c[2].indexOf(p.service) > -1 || (p.cats || []).indexOf(c[0]) > -1; }   /* одна проверка для кнопок, счётчиков и карточек */
  function isDesign(p){ return p.service === 'dizajn-proekt'; }
  /* «Санузел кв. 45» и «санузел» — одно помещение; неизвестные названия оставляем как есть */
  var ROOMS = ['Ванная', 'Санузел', 'Туалет', 'Кухня-гостиная', 'Кухня', 'Гостиная', 'Спальня', 'Детская', 'Прихожая', 'Коридор', 'Кабинет', 'Балкон', 'Лоджия', 'Гардеробная', 'До ремонта', 'В процессе'], NOROOM = 'Без помещения';
  function roomName(r){ r = String(r || '').trim(); if (!r) return NOROOM; var l = r.toLowerCase(), k = ROOMS.filter(function(x){ return l.indexOf(x.toLowerCase()) === 0; })[0]; return k || r.charAt(0).toUpperCase() + r.slice(1); }
  function renderRooms(box, list, setHash, room0){
    var items = []; list.forEach(function(p){ (p.photos || []).forEach(function(x){ if (!x) return; x = typeof x === 'string' ? { src:x } : x; items.push({ src:x.src, sm:x.sm, alt:PA(x, p.title), room:x.room || '', w:x.w, h:x.h, rn:roomName(x.room), obj:p }); }); });
    var names = []; items.forEach(function(x){ if (names.indexOf(x.rn) < 0) names.push(x.rn); });
    function late(n){ return n === NOROOM ? 3 : n === 'В процессе' ? 2 : n === 'До ремонта' ? 1 : 0; }
    function cnt(n){ return items.filter(function(x){ return x.rn === n; }).length; }
    names.sort(function(a, b){ return late(a) - late(b) || cnt(b) - cnt(a); });
    var PAGE = 12, shown = PAGE, cur = '', L = items, chips = el('div', 'qnav rm-chips'), grid = el('div', 'rm-grid'), more = el('button', 'btn ghost pj-more'); more.type = 'button';
    function card(x, k){ var d = el('div', 'rm'), b = el('button', 'rm-ph'); b.type = 'button'; b.setAttribute('aria-label', 'Увеличить фото: ' + x.alt); b.appendChild(img(PSM(x), x.alt)); b.appendChild(el('span', 'rm-n', x.rn)); b.onclick = function(){ lightbox(L, k); };
      var a = el('a', 'rm-obj', x.obj.title); a.href = objUrl(x.obj); d.appendChild(b); d.appendChild(a); return d; }
    function draw(){ for (var k = grid.children.length; k < Math.min(shown, L.length); k++) grid.appendChild(card(L[k], k)); var left = L.length - Math.min(shown, L.length); more.hidden = !left; more.textContent = 'Показать ещё ' + Math.min(left, PAGE) + ' из ' + left; }
    function pick(n){ cur = names.indexOf(n) > -1 ? n : ''; shown = PAGE; L = cur ? items.filter(function(x){ return x.rn === cur; }) : items; grid.textContent = ''; draw();
      [].forEach.call(chips.children, function(b){ var on = b.dataset.room === cur; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); }
    function chip(n, t, c){ var b = el('button', '', t + ' · ' + c); b.type = 'button'; b.dataset.room = n; b.onclick = function(){ pick(n); setHash('foto' + (n ? '=' + encodeURIComponent(n) : '')); }; chips.appendChild(b); }
    chip('', 'Все помещения', items.length); names.forEach(function(n){ chip(n, n, cnt(n)); });
    more.onclick = function(){ shown += PAGE; draw(); };
    box.appendChild(chips); box.appendChild(grid); box.appendChild(more); pick(room0); return pick;
  }
  function roomsOf(p){ var R = []; (p.photos || []).forEach(function(x){ var r = x && x.room; if (r && R.indexOf(r) < 0) R.push(r); }); return R; }
  function renderProjects(box){
    var design = box.dataset.only === 'design', catalog = box.dataset.filter && !design;
    var all = catalog ? (SM.projects || []).filter(inGrid) : works();
    var list = all.filter(function(p){ return design ? isDesign(p) : !isDesign(p); });
    if (box.dataset.service) list = list.filter(function(p){ return p.service === box.dataset.service; });
    if (box.dataset.exclude) list = list.filter(function(p){ return p.id !== box.dataset.exclude; });
    if (box.dataset.limit) list = list.slice(0, +box.dataset.limit);
    if (!list.length){ var sec = box.closest('[data-hide-empty]'); if (sec){ sec.hidden = true; return; }
      var em = el('div', 'pj-empty'); em.appendChild(el('b', null, design ? 'Скоро здесь появятся наши дизайн-проекты' : 'Скоро здесь появятся наши объекты'));
      em.appendChild(el('span', null, design ? 'Мы добавляем визуализации и планировки. Пока можно посмотреть готовые ремонты или заказать дизайн-проект.' : 'Мы добавляем фото готовых квартир, ванных и санузлов. Пока можно рассчитать стоимость или вызвать замерщика.'));
      var ea = el('a', 'btn', design ? 'Заказать дизайн-проект' : 'Рассчитать стоимость'); ea.href = design ? ROOT + 'dizajn-proekt.html' : ROOT + '#calc'; em.appendChild(ea); box.appendChild(em); return; }
    var grid = el('div', 'pj-grid'), PAGE = 12, shown = PAGE, curCat = '', host = box;
    var roomProjects = list.filter(function(p){ return !p.estimate; });
    if (catalog) list.sort(function(a,b){ return Number(a.service === 'remont-vannoj') - Number(b.service === 'remont-vannoj'); });
    var cards = list.map(function(p){ var c = projCard(p); grid.appendChild(c); return c; });
    var more = el('button', 'btn ghost pj-more', ''); more.type = 'button';
    function apply(){ var n = 0, tot = 0, cat = CATS.filter(function(c){ return c[0] === curCat; })[0]; cards.forEach(function(c, k){ var ok = !cat || inCat(list[k], cat); if (ok) tot++; c.hidden = !ok || ++n > shown; });
      var left = tot - Math.min(tot, shown); more.hidden = left <= 0; more.textContent = 'Показать ещё ' + Math.min(left, PAGE) + ' из ' + left; }
    more.onclick = function(){ shown += PAGE; apply(); };
    if (catalog){
      var chips = el('div', 'qnav pj-filter'), used = CATS.filter(function(c){ return list.some(function(p){ return inCat(p, c); }); });
      function pick(id){ curCat = id; shown = PAGE; chips.querySelectorAll('button').forEach(function(x){ x.classList.toggle('on', x.dataset.cat === id); x.setAttribute('aria-pressed', x.dataset.cat === id); }); apply(); }
      function chip(id, name, n){ var b = el('button', id === curCat ? 'on' : '', name + ' · ' + n); b.type = 'button'; b.dataset.cat = id;
        b.setAttribute('aria-pressed', id === curCat);
        b.onclick = function(){ pick(id); try { history.replaceState(null, '', id ? '#' + id : location.pathname + location.search); } catch(e){} };
        chips.appendChild(b); }
      var h0 = (location.hash || '').slice(1); if (used.some(function(c){ return c[0] === h0; })) curCat = h0;
      chip('', 'Все', list.length); if (used.length > 1) used.forEach(function(c){ chip(c[0], c[1], list.filter(function(p){ return inCat(p, c); }).length); });
      var dn = all.filter(isDesign).length, dl = el('a', 'pj-dlink', 'Наши дизайн-проекты' + (dn ? ' · ' + dn : '') + ' →'); dl.href = ROOT + 'dizajn-proekty.html'; chips.appendChild(dl);
      /* два вида: список объектов (по умолчанию) и все снимки по помещениям; адрес — #foto или #foto=Санузел */
      var nPh = roomProjects.reduce(function(n, p){ return n + (p.photos || []).length; }, 0), mode = el('div', 'pj-mode'), vo = el('div'), vf = el('div'), pickRoom = null; vf.hidden = true; mode.setAttribute('role', 'group'); mode.setAttribute('aria-label', 'Вид портфолио');
      var setHash = function(h){ try { history.replaceState(null, '', h ? '#' + h : location.pathname + location.search); } catch(e){} };
      var mb = [['Объекты · ' + list.length, false], ['Фото по помещениям · ' + nPh, true]].map(function(m){ var b = el('button', '', m[0]); b.type = 'button'; b.onclick = function(){ if (vf.hidden !== m[1]) return; setMode(m[1], ''); setHash(m[1] ? 'foto' : curCat); }; mode.appendChild(b); return b; });
      var setMode = function(f, room){ vo.hidden = f; vf.hidden = !f; mb.forEach(function(b, k){ var on = !!k === f; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); if (f){ if (pickRoom) pickRoom(room); else pickRoom = renderRooms(vf, roomProjects, setHash, room); } };
      var fromHash = function(){ var m = (location.hash || '').match(/^#foto(?:=(.*))?$/), r = ''; if (m) try { r = decodeURIComponent(m[1] || ''); } catch(e){} setMode(!!m, r); return !!m; };
      if (nPh) box.appendChild(mode); vo.appendChild(chips); box.appendChild(vo); box.appendChild(vf); if (nPh) fromHash(); host = vo;
      window.addEventListener('hashchange', function(){ var hh = (location.hash || '').slice(1); if (nPh && /^foto(=|$)/.test(hh)){ fromHash(); return; } if (hh && !CATS.some(function(c){ return c[0] === hh; })) return;   /* чужой якорь */
        setMode(false, ''); pick(used.some(function(c){ return c[0] === hh; }) ? hh : ''); });
    }
    host.appendChild(grid); host.appendChild(more); apply();
  }

  /* ---------- отзывы ---------- */
  /* Источник и ссылки на площадки — общие для страницы отзывов и блока на внутренних страницах.
     Оценку показывают только официальные виджеты: число из админки и среднее по своим карточкам за рейтинг карт не выдаём. */
  var SRC = { yandex:'Яндекс Карты', gis:'2ГИС', '2gis':'2ГИС', avito:'Авито', google:'Google' };
  var MAPS = (function(){
    var YM = SM.yandexMaps || '', GIS = SM.gis || '', GW = String(SM.gisWidget || '') + ' ' + GIS;
    var ya = (String(SM.yaWidget || '').match(/rating-badge\/(\d{5,})/) || [])[1] || (YM.match(/\/org\/(?:[^\/]+\/)?(\d{5,})/) || [])[1] || '';
    if (!YM && ya) YM = 'https://yandex.ru/maps/org/' + ya + '/';
    var org = (GW.match(/org_id=(\d{5,})/) || [])[1] || '', br = (GW.match(/branch_id=(\d{5,})/) || [])[1] || (GIS.match(/\/firm\/(\d{5,})/) || [])[1] || '';
    if (!GIS && br) GIS = 'https://2gis.ru/ekaterinburg/firm/' + br;
    GIS = GIS.replace(/(\/firm\/\d+)\/?$/, '$1/tab/reviews');   /* сразу список отзывов */
    return { ya:ya, YM:YM, org:org, br:br, GIS:GIS };
  })();
  var SRC_URL = { yandex:MAPS.YM, gis:MAPS.GIS, '2gis':MAPS.GIS };
  function hesc(x){ return String(x == null ? '' : x).replace(/[&<>"]/g, function(c){ return { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;' }[c]; }); }
  function srcTag(k, cls){
    if (!SRC[k]) return null;
    var t = el(SRC_URL[k] ? 'a' : 'span', cls, SRC[k]);
    if (SRC_URL[k]){ t.href = SRC_URL[k]; t.target = '_blank'; t.rel = 'noopener'; t.setAttribute('aria-label', 'Источник: ' + SRC[k] + ', открыть отзывы'); }
    return t;
  }
  function starsN(n){ return Math.max(0, Math.min(5, Math.round(+n || 0))); }   /* нет оценки — нет и звёзд */
  function mapBadges(){
    var b = '', m = MAPS;
    if (m.ya) b += '<a class="rb rb-w" href="' + hesc(m.YM) + '" target="_blank" rel="noopener" aria-label="Отзывы на Яндекс Картах"><iframe src="https://yandex.ru/sprav/widget/rating-badge/' + m.ya + '?type=rating" width="150" height="50" loading="lazy" title="Рейтинг на Яндекс Картах"></iframe></a>';
    else if (m.YM) b += '<a class="rb rb-ya" href="' + hesc(m.YM) + '" target="_blank" rel="noopener"><span class="rb-ic">Я</span><span><b>Яндекс Карты</b><small>отзывы о нас</small></span></a>';
    if (m.org) b += '<a class="rb rb-w" href="' + hesc(m.GIS) + '" target="_blank" rel="noopener" aria-label="Отзывы в 2ГИС"><iframe src="https://widget.2gis.ru/api/widget?org_id=' + m.org + (m.br ? '&branch_id=' + m.br : '') + '&size=medium&theme=' + (SM.gisTheme === 'dark' ? 'dark' : 'light') + '" width="150" height="50" loading="lazy" title="Рейтинг в 2ГИС"></iframe></a>';
    else if (m.GIS) b += '<a class="rb rb-gis" href="' + hesc(m.GIS) + '" target="_blank" rel="noopener"><span class="rb-ic">2</span><span><b>2ГИС</b><small>отзывы о нас</small></span></a>';
    return b;
  }
  function revNote(list){ var n = list.length; return n ? 'На сайте ' + (n % 10 === 1 && n % 100 !== 11 ? 'опубликован ' : 'опубликовано ') + plural(n, 'отзыв', 'отзыва', 'отзывов') + '.' + (list.every(function(r){ return SRC[r.source]; }) ? (n > 1 ? ' Источник указан в каждой карточке.' : ' Источник указан в карточке.') : '') : ''; }
  function revCard(r){
    var d = el('article', 'rv');
    var top = el('div', 'rv-top'); top.appendChild(el('span', 'rv-ava', (r.name || '?').trim().charAt(0).toUpperCase()));
    var who = el('span', 'rv-who'); who.appendChild(el('b', null, r.name)); who.appendChild(el('small', null, r.place || '')); top.appendChild(who);
    var tg = srcTag(r.source, 'rv-src'); if (r.demo) top.appendChild(badge()); else if (tg) top.appendChild(tg);
    d.appendChild(top);
    var k = starsN(r.stars); if (k){ var st = el('i', 'rv-stars', '★★★★★'.slice(0, k)); st.setAttribute('role', 'img'); st.setAttribute('aria-label', 'Оценка ' + k + ' из 5'); d.appendChild(st); }
    var t = el('p', 'rv-text', r.text); d.appendChild(t);
    var more = el('button', 'rv-more', 'Читать полностью'); more.type = 'button'; more.hidden = true; d.appendChild(more);
    more.addEventListener('click', function(){ d.classList.toggle('open'); more.textContent = d.classList.contains('open') ? 'Свернуть' : 'Читать полностью'; });
    requestAnimationFrame(function(){ if (t.scrollHeight > t.clientHeight + 4) more.hidden = false; });
    if (r.photo) d.appendChild(img(PSM(r.photo), PA(r.photo, 'Фото из отзыва'), 'rv-ph'));
    var f = el('div', 'rv-foot');
    var p = r.project && byId(r.project);
    if (r.work) f.appendChild(el('span', 'rv-work', r.work));
    if (r.date) f.appendChild(el('span', null, r.date));
    if (p && location.pathname.indexOf('/' + p.id + '/') < 0){ var a = el('a', 'rv-obj', 'Объект: ' + p.title); a.href = objUrl(p); f.appendChild(a); }
    if (f.children.length) d.appendChild(f);
    return d;
  }
  function renderReviews(box){
    var list = (SM.reviews || []).slice();
    if (box.dataset.project) list = list.filter(function(r){ return r.project === box.dataset.project; });
    if (box.dataset.limit) list = list.slice(0, +box.dataset.limit);
    if (!list.length){ var sec = box.closest('[data-hide-empty]'); if (sec) sec.hidden = true; else if (!box.dataset.project) box.appendChild(el('p', 'rv-none', 'На сайте пока нет опубликованных отзывов.')); return; }
    var g = el('div', 'rv-grid'); list.forEach(function(r){ g.appendChild(revCard(r)); }); box.appendChild(g);
  }
  function renderRating(box){
    var list = SM.reviews || [], b = mapBadges(), n = revNote(list);
    if (b || n){ var w = el('div', 'rvh rv-rate'); w.innerHTML = (b ? '<div class="rvh-rates">' + b + '</div>' : '') + (n ? '<p>' + n + '</p>' : ''); box.appendChild(w); }
    var s = document.querySelector('[data-rv-src]');   /* обещание про источник — только пока он есть у всех */
    if (s && !list.every(function(r){ return SRC[r.source]; })) s.textContent = 'Источник указан в карточке, если он известен.';
  }

  /* ---------- видео ---------- */
  var vp;
  function player(v){
    if (!vp){
      vp = el('div', 'vp'); vp.hidden = true; vp.setAttribute('role', 'dialog'); vp.setAttribute('aria-modal', 'true');
      var x = el('button', 'vp-x', '×'); x.type = 'button'; x.setAttribute('aria-label', 'Закрыть');
      var inner = el('div', 'vp-in'); vp.appendChild(x); vp.appendChild(inner); document.body.appendChild(vp);
      function close(){ vp.hidden = true; inner.innerHTML = ''; }
      x.addEventListener('click', close); vp.addEventListener('click', function(e){ if (e.target === vp) close(); });
      document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && !vp.hidden) close(); });
    }
    var box = vp.querySelector('.vp-in'); box.innerHTML = '';
    smGoal('video_play');
    var em = embedOf(v);
    if (em){ var f = el('iframe'); f.src = em; f.allow = 'autoplay; fullscreen'; f.allowFullscreen = true; box.appendChild(f); }
    else if (v.file){ var vd = el('video'); vd.src = U(v.file); vd.controls = true; vd.autoplay = true; box.appendChild(vd); }
    else box.appendChild(el('p', null, 'Здесь будет видео с объекта.'));
    vp.hidden = false;
  }
  function renderVideos(box){
    var list = (SM.videos || []).slice();
    if (box.dataset.project) list = list.filter(function(v){ return v.project === box.dataset.project; });
    if (!list.length){ var sec = box.closest('[data-hide-empty]'); if (sec) sec.hidden = true; return; }
    var g = el('div', 'vd-grid');
    list.forEach(function(v){
      var b = el('button', 'vd'); b.type = 'button';
      b.appendChild(img(PSM(v.poster), PA(v.poster, v.title)));
      if (v.demo) b.appendChild(badge());
      b.appendChild(el('span', 'vd-play'));
      var t = el('span', 'vd-t'); t.appendChild(el('b', null, v.title)); t.appendChild(el('span', null, v.note || '')); b.appendChild(t);
      b.addEventListener('click', function(){ player(v); });
      g.appendChild(b);
    });
    box.appendChild(g);
  }

  /* ---------- команда ---------- */
  function renderTeam(box){
    if (!(SM.team || []).length){ var sec = box.closest('section'); if (sec) sec.hidden = true; return; }
    var g = el('div', 'tm-grid');
    (SM.team || []).forEach(function(t){
      var c = el('div', 'tmc');
      var ph = el('div', 'tmc-ph');
      if (t.photo) ph.appendChild(img(PSM(t.photo), PA(t.photo, t.role + ' ' + t.name)));
      else ph.appendChild(el('span', null, (t.role || '?').charAt(0)));
      if (t.demo) ph.appendChild(badge());
      c.appendChild(ph);
      var tx = el('div', 'tmc-tx');
      tx.appendChild(el('small', null, t.role)); tx.appendChild(el('b', null, t.name)); if (t.exp) tx.appendChild(el('em', null, t.exp)); if (t.text) tx.appendChild(el('p', null, t.text));
      c.appendChild(tx); g.appendChild(c);
    });
    box.appendChild(g);
  }

  /* ---------- окно заявки (замер, «хочу так же») ---------- */
  var PHONE = SM.phone || '+7 (992) 001-43-88', TEL = '+' + PHONE.replace(/\D/g, '');
  function openLead(title, extra){
    smGoal('open_form');
    var w = el('div', 'ld'), box = el('div', 'ld-in'), x = el('button', 'ld-x', '×'); x.type = 'button'; x.setAttribute('aria-label', 'Закрыть');
    w.setAttribute('role', 'dialog'); w.setAttribute('aria-modal', 'true');
    box.appendChild(x); box.appendChild(el('h3', null, title || 'Бесплатный замер'));
    function close(){ w.remove(); document.removeEventListener('keydown', key); }
    function key(e){ if (e.key === 'Escape') close(); }
    x.onclick = close; w.onclick = function(e){ if (e.target === w) close(); }; document.addEventListener('keydown', key);
    if (!SM.leadEmail && !SM.crm){
      box.appendChild(el('p', null, 'Позвоните — инженер ответит на вопросы и договорится о времени замера. Замер и смета бесплатно.'));
      var t = el('a', 'btn', 'Позвонить ' + PHONE); t.href = 'tel:' + TEL; box.appendChild(t);
      box.appendChild(el('small', null, 'Ежедневно 9:00–21:00'));
    } else {
      box.appendChild(el('p', null, 'Оставьте телефон — инженер перезвонит, ответит на вопросы и договорится о замере. Это бесплатно и ни к чему не обязывает.'));
      var f = el('form'); f.noValidate = true;
      f.innerHTML = '<label>Имя<input name="name" autocomplete="name" placeholder="Как к вам обращаться"></label><label>Телефон<input name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+7 (___) ___-__-__" required></label>' +
        '<label class="consent"><input type="checkbox" name="consent"><span>Даю <a href="' + ROOT + 'soglasie.html" target="_blank">согласие на обработку персональных данных</a> и принимаю <a href="' + ROOT + 'privacy.html" target="_blank">политику конфиденциальности</a></span></label>' +
        '<input name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0"><button class="btn" type="submit">Жду звонка</button><div class="ld-msg" role="status"></div>';
      box.appendChild(f);
      var ph = f.phone;
      ph.addEventListener('input', function(){ var d = ph.value.replace(/\D/g, ''); if (d[0] === '8') d = '7' + d.slice(1); if (d[0] !== '7') d = '7' + d; d = d.slice(0, 11); var r = '+7'; if (d.length > 1) r += ' (' + d.slice(1, 4); if (d.length >= 4) r += ') ' + d.slice(4, 7); if (d.length >= 7) r += '-' + d.slice(7, 9); if (d.length >= 9) r += '-' + d.slice(9, 11); ph.value = r; });
      f.addEventListener('submit', function(e){
        e.preventDefault(); var m = f.querySelector('.ld-msg');
        var num = dmG.phone(ph.value); if (!num){ m.textContent = 'Введите номер полностью.'; ph.focus(); return; } ph.value = num;
        if (!f.consent.checked){ f.querySelector('.consent').classList.add('need'); m.textContent = 'Отметьте согласие на обработку данных.'; return; }
        var sb = f.querySelector('button[type=submit]'); if (sb.disabled) return;      /* второе нажатие не создаёт вторую заявку */
        if (dmG.bot(f)){ m.textContent = 'Не получилось отправить заявку. Позвоните: ' + PHONE; return; }
        sb.disabled = true; m.textContent = 'Отправляем…';
        dmLead({ form:f, src:title || 'Бесплатный замер', name:f.name.value.trim(), phone:num, extra:extra }).then(function(r){
          sb.disabled = false;
          if (r.state === 'cancel'){ m.textContent = 'Подтвердите, что вы не робот, и нажмите ещё раз.'; return; }
          if (r.state !== 'ok'){ m.innerHTML = dmFail(r, '<a href="tel:' + TEL + '">' + PHONE + '</a>'); return; }
          box.innerHTML = ''; box.appendChild(x); box.appendChild(el('h3', null, 'Спасибо, заявка у нас!')); box.appendChild(el('p', null, 'Инженер перезвонит вам в рабочее время.'));
          dmDone(r, smGoal, function(){ setTimeout(function(){ location.href = ROOT + 'spasibo.html'; }, 1200); });
        });
      });
    }
    w.appendChild(box); document.body.appendChild(w);
    var first = box.querySelector('input, a.btn'); if (first) first.focus();
  }
  document.addEventListener('click', function(e){ var b = e.target.closest && e.target.closest('[data-lead]'); if (b){ e.preventDefault(); openLead(b.dataset.lead); } });
  window.smOpenLead = openLead;

  /* ---------- общие помощники ---------- */
  /* суммы считаем в целых копейках: «263 363,60 ₽» → 26336360, число 22645.1 → 2264510 */
  function kop(v){ if (typeof v === 'number') return Math.round(v * 100); var t = String(v == null ? '' : v).replace(/[^\d.,]/g, '').replace(/^[.,]+|[.,]+$/g, ''), m = t.match(/[.,](\d{1,2})$/), i = m ? t.slice(0, m.index) : t; return (parseInt(i.replace(/\D/g, ''), 10) || 0) * 100 + (m ? +(m[1] + '0').slice(0, 2) : 0); }
  function money(k){ var c = k % 100, s = rub((k - c) / 100); return c ? s.replace(/(\D*)$/, ',' + ('0' + c).slice(-2) + '$1') : s; }
  function rub(n){ return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' ₽'; }
  function plural(n, a, b, c){ var m = n % 10, h = n % 100; return n + ' ' + (m === 1 && h !== 11 ? a : m >= 2 && m <= 4 && (h < 12 || h > 14) ? b : c); }

  /* подробная смета: строки «# Раздел» и «Работа | ед. | объём | ставка»; суммы — в целых копейках */
  function smetaRows(p){ var G = [], N = 0; (p.smetaFull || []).forEach(function(l){ l = String(l).trim(); if (/^#/.test(l)) G.push({ t:l.replace(/^#\s*/, ''), k:0, r:[] }); else { var a = l.split('|').map(function(x){ return x.trim(); }), g = G[G.length - 1], q = parseFloat(String(a[2] || '').replace(/\s/g, '').replace(',', '.')) || 0; if (g && a[0] && a.length > 3){ var k = Math.round(q * kop(a[3])); g.k += k; g.r.push({ n:a[0], q:a[2] + '\u00a0' + a[1], s:money(kop(a[3])), k:k, i:++N }); } } }); return G; }

  /* ---------- лента портфолио (на всех страницах) ---------- */
  function renderPortfolio(box){
    var only = box.dataset.only, all = works().filter(function(p){ return only === 'design' ? isDesign(p) : !isDesign(p); }), list = all;
    if (box.dataset.exclude) list = list.filter(function(p){ return p.id !== box.dataset.exclude; });
    /* порядок: названный объект, затем объекты этой услуги, затем целые квартиры, затем отдельные помещения */
    var sv = box.dataset.service || '', fst = box.dataset.first || '';
    function rank(p){ return p.id === fst ? 0 : sv && p.service === sv ? 1 : p.service !== 'remont-vannoj' && +p.area >= 20 ? 2 : 3; }
    list = list.map(function(p, i){ return [rank(p), i, p]; }).sort(function(a, b){ return a[0] - b[0] || a[1] - b[1]; }).map(function(x){ return x[2]; });
    if (!list.length){ box.hidden = true; var hs = box.closest('[data-hide-empty]'); if (hs) hs.hidden = true; return; }
    var wrap = el('div', 'pf');
    var inn = el('div', 'pf-in'), head = el('div', 'pf-head'), hl = el('div');
    hl.appendChild(el('h2', null, box.dataset.title || 'Наши объекты'));
    hl.appendChild(el('p', null, box.dataset.text || 'Реальные квартиры: фото, сроки и стоимость работ. Нажмите на объект, чтобы посмотреть всё.'));
    head.appendChild(hl);
    var ctrl = el('div', 'pf-ctrl');
    var all_ = el('a', 'pf-all', (only === 'design' ? 'Все дизайн-проекты · ' : 'Все объекты · ') + (only === 'design' ? all.length : (SM.projects || []).filter(function(p){ return inGrid(p) && !isDesign(p); }).length)); all_.href = ROOT + (only === 'design' ? 'dizajn-proekty.html' : 'obekty.html'); ctrl.appendChild(all_);
    var pv = el('button', 'pf-arr', '‹'), nx = el('button', 'pf-arr', '›'); pv.type = nx.type = 'button'; pv.setAttribute('aria-label', 'Назад'); nx.setAttribute('aria-label', 'Вперёд');
    ctrl.appendChild(pv); ctrl.appendChild(nx); head.appendChild(ctrl); inn.appendChild(head); wrap.appendChild(inn);
    var tr = el('div', 'pf-track');
    list.forEach(function(p){
      var a = el('a', 'pf-card'); a.href = objUrl(p);
      a.appendChild(img(PSM(p.photos && p.photos[0]), PA(p.photos && p.photos[0], p.title))); fit(a, p.photos && p.photos[0]);
      var top = el('span', 'pf-top'), tl = el('span'); tl.style.display = 'flex'; tl.style.gap = '8px';
      tl.appendChild(el('span', 'pf-type', p.type)); if (p.demo){ anyDemo = true; tl.appendChild(el('span', 'pf-demo', 'Пример')); }
      top.appendChild(tl); top.appendChild(el('span', 'pf-cnt', (p.photos || []).length + ' фото')); a.appendChild(top);
      var inf = el('span', 'pf-info'); inf.appendChild(el('b', null, p.title));
      var ch = el('span', 'pf-chips'); [p.area && String(p.area).replace('.', ',') + ' м²', p.days && plural(p.days, 'день', 'дня', 'дней'), p.district].forEach(function(t){ if (t) ch.appendChild(el('span', null, t)); }); inf.appendChild(ch);
      var row = el('span', 'pf-row'), pr = el('span', 'pf-price');
      if (p.price){ pr.appendChild(el('small', null, 'Стоимость работ')); pr.appendChild(document.createTextNode(p.price)); row.appendChild(pr); } row.appendChild(el('span', 'pf-go', 'Смотреть объект')); inf.appendChild(row); a.appendChild(inf);
      tr.appendChild(a);
    });
    wrap.appendChild(tr);
    var bar = el('div', 'pf-bar'), bi = el('i'); bar.appendChild(bi); wrap.appendChild(bar);
    box.appendChild(wrap);
    function upd(){ var max = tr.scrollWidth - tr.clientWidth; var w = tr.clientWidth / tr.scrollWidth; bi.style.width = (w * 100) + '%'; bi.style.transform = 'translateX(' + (max > 0 ? tr.scrollLeft / max * (1 / w - 1) * 100 : 0) + '%)'; pv.disabled = tr.scrollLeft < 5; nx.disabled = tr.scrollLeft > max - 5; }
    function go(d){ var c = tr.querySelector('.pf-card'); tr.scrollBy({ left: d * (c.offsetWidth + 20), behavior: 'smooth' }); }
    pv.addEventListener('click', function(){ go(-1); }); nx.addEventListener('click', function(){ go(1); });
    tr.addEventListener('scroll', upd, { passive: true }); window.addEventListener('resize', upd); setTimeout(upd, 50);
  }

  /* ---------- страница объекта ---------- */
  function lightbox(photos, start){
    var lb = el('div', 'lbx'), stage = el('div', 'lbx-st'), im = new Image(), i = start || 0, cnt = el('span', 'lbx-c'), cap = el('div', 'lbx-cap');
    var x = el('button', 'x', '×'), p = el('button', 'p', '‹'), n = el('button', 'n', '›'), strip = el('div', 'lbx-th');
    [x, p, n].forEach(function(b){ b.type = 'button'; }); x.setAttribute('aria-label', 'Закрыть'); p.setAttribute('aria-label', 'Предыдущее'); n.setAttribute('aria-label', 'Следующее');
    stage.appendChild(im); lb.appendChild(stage); lb.appendChild(x); if (photos.length > 1){ lb.appendChild(p); lb.appendChild(n); }
    var bot = el('div', 'lbx-bot'); bot.appendChild(cnt); bot.appendChild(cap); var lk = el('a', 'lbx-a'); bot.appendChild(lk); lb.appendChild(bot);
    if (photos.length > 1 && photos.length <= 80){ photos.forEach(function(ph, k){ var b = el('button'); b.type = 'button'; b.setAttribute('aria-label', 'Фото ' + (k + 1)); b.appendChild(img(PSM(ph), '')); b.onclick = function(e){ e.stopPropagation(); i = k; show(); }; strip.appendChild(b); }); lb.appendChild(strip); }
    var ov = document.documentElement.style.overflow; document.documentElement.style.overflow = 'hidden'; document.body.appendChild(lb);
    function pre(k){ var q = photos[(k + photos.length) % photos.length]; if (q){ var t = new Image(); t.src = U(PS(q)); } }
    function show(){ im.src = U(PS(photos[i])); im.alt = PA(photos[i]); cnt.textContent = (i + 1) + ' / ' + photos.length; var r = photos[i] && photos[i].room; cap.textContent = r || ''; var o = photos[i] && photos[i].obj; lk.hidden = !o; if (o){ lk.href = objUrl(o); lk.textContent = 'Смотреть объект'; lk.setAttribute('aria-label', 'Смотреть объект: ' + o.title); }
      [].forEach.call(strip.children, function(b, k){ b.classList.toggle('on', k === i); if (k === i && b.scrollIntoView) b.scrollIntoView({ block:'nearest', inline:'center' }); }); pre(i + 1); pre(i - 1); }
    function go(d){ i = (i + d + photos.length) % photos.length; show(); }
    function close(){ lb.remove(); document.removeEventListener('keydown', key); document.documentElement.style.overflow = ov; }
    function key(e){ if (e.key === 'Escape') close(); if (e.key === 'ArrowRight') go(1); if (e.key === 'ArrowLeft') go(-1); }
    x.onclick = close; lb.onclick = function(e){ if (e.target === lb || e.target === stage) close(); };
    p.onclick = function(e){ e.stopPropagation(); go(-1); }; n.onclick = function(e){ e.stopPropagation(); go(1); };
    /* листание пальцем: влево-вправо — фото, вниз — закрыть */
    var sx = 0, sy = 0, dx = 0, on = false;
    stage.addEventListener('touchstart', function(e){ if (e.touches.length !== 1) { on = false; return; } on = true; sx = e.touches[0].clientX; sy = e.touches[0].clientY; dx = 0; im.style.transition = 'none'; }, { passive:true });
    stage.addEventListener('touchmove', function(e){ if (!on) return; dx = e.touches[0].clientX - sx; var dy = e.touches[0].clientY - sy; if (Math.abs(dx) > Math.abs(dy)) im.style.transform = 'translateX(' + dx + 'px)'; else if (dy > 0) im.style.transform = 'translateY(' + dy + 'px)'; }, { passive:true });
    stage.addEventListener('touchend', function(e){ if (!on) return; on = false; var dy = (e.changedTouches[0] || {}).clientY - sy; im.style.transition = ''; im.style.transform = '';
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) && photos.length > 1) go(dx < 0 ? 1 : -1); else if (dy > 110 && Math.abs(dy) > Math.abs(dx)) close(); });
    document.addEventListener('keydown', key); show();
  }
  function sec(box, title, sub){ var s = el('section', 'blk'); if (title) s.appendChild(el('h2', null, title)); if (sub) s.appendChild(el('p', 'sub', sub)); box.appendChild(s); return s; }
  function renderProject(box){
    var id = box.dataset.id || new URLSearchParams(location.search).get('id');
    var p = id && byId(id);
    var h1 = document.querySelector('.pg-hero h1'), lead = document.querySelector('.pg-hero .lead');
    if (!p && box.firstElementChild) return;   /* данных нет — оставляем готовый текст, фото и смету из HTML */
    if (!p){ h1.textContent = 'Объект не найден'; lead.innerHTML = 'Возможно, ссылка устарела. <a href="' + ROOT + 'obekty.html">Посмотреть все объекты</a>'; return; }
    var was = box.querySelector('.ob2-main img'); box.textContent = '';   /* первый кадр из HTML переезжает в галерею, без повторной загрузки */
    document.body.classList.add('has-ob2');
    /* расчёт открывается с выбором клиента; площадь объекта подставляет только кнопка «Взять площадь» */
    var MY = ROOT + '#calc=my&t=' + (p.service === 'remont-vannoj' ? 'bath' : 'flat');
    document.querySelectorAll('a[href$="#quiz"]').forEach(function(a){ a.href = MY; });
    var price = kop(p.price) / 100, perM = p.area ? price / p.area : 0;
    (function(){ var t = String(p.title || '').trim(), ar = p.area ? String(p.area).replace('.', ',') + ' м²' : '', tt = t + ' — ' + [p.type, ar, p.price].filter(Boolean).join(', ') + ' | Домилия';
      if (tt.length > 70) tt = t + (ar ? ', ' + ar : '') + ' | Домилия';
      if (tt.length > 70) tt = t.slice(0, 58).replace(/\s+\S*$/, '').replace(/\s+(под|на|в|во|с|со|и|по|для|из|от|до|у|к)$/i, '') + ' | Домилия';
      document.title = p.seoTitle || tt; })();   /* поисковики обрезают заголовки длиннее ~70 знаков */
    h1.textContent = String(p.title || '').replace(/(\d) м²/g, '$1\u00a0м²');   /* площадь не рвём по строкам */
    lead.textContent = '';
    var EST = !!p.estimate, sub = el('div', 'ob2-sub'); [p.type, p.district, p.address, p.area && String(p.area).replace('.', ',') + ' м²', p.days && plural(p.days, 'день', 'дня', 'дней'), p.year].forEach(function(t){ if (!t) return; var c = el('span', null, String(t)); sub.appendChild(c);
      if (t === p.district && p.rajon){ c.appendChild(document.createTextNode(', ')); var ra = el('a', null, p.rajon[1]); ra.href = ROOT + 'remont-kvartir-' + p.rajon[0] + '.html'; c.appendChild(ra); } }); lead.appendChild(sub);   /* район города — ссылкой на его страницу */
    var cr = document.querySelector('.crumbs .cur'); if (cr) cr.textContent = p.title;

    /* галерея по помещениям + карточка заказа */
    var lay = el('div', 'ob2'), gal = el('div', 'ob2-gal'), main = el('div', 'ob2-main'), all = p.photos || [], cur = all, tall = all[0] && all[0].h / all[0].w > 1.6, mi = was && was.src === U(PS(all[0])) ? was : img(PS(all[0]), PA(all[0], p.title)), gi = 0;
    smGoal('object_view');
    if (tall) main.classList.add('tall');   /* обложка в полный рост — рамка выше */
    main.appendChild(mi); if (p.demo) main.appendChild(badge());
    var cnt = el('span', 'ob2-count'), rl = el('span', 'ob2-room'); main.appendChild(cnt); main.appendChild(rl); main.appendChild(el('span', 'ob2-zoom', 'Нажмите, чтобы увеличить'));
    var th = el('div', 'ob2-th'), pb = el('button', 'ob2-nav p', '‹'), nb = el('button', 'ob2-nav n', '›'); pb.type = nb.type = 'button'; pb.setAttribute('aria-label', 'Предыдущее фото'); nb.setAttribute('aria-label', 'Следующее фото');
    pb.onclick = function(e){ e.stopPropagation(); show(gi - 1); }; nb.onclick = function(e){ e.stopPropagation(); show(gi + 1); };
    main.appendChild(pb); main.appendChild(nb);
    function show(i){ if (!cur.length) return; gi = (i + cur.length) % cur.length; fit(main, cur[gi], true); var s = U(PS(cur[gi])); if (mi.src !== s) mi.src = s; mi.alt = PA(cur[gi], p.title); cnt.textContent = (gi + 1) + ' / ' + cur.length; rl.textContent = (cur[gi] && cur[gi].room) || ''; rl.hidden = !rl.textContent;
      th.querySelectorAll('button').forEach(function(b, k){ b.classList.toggle('on', k === gi); if (k === gi && th.scrollWidth > th.clientWidth) th.scrollLeft = b.offsetLeft - th.clientWidth / 2 + b.offsetWidth / 2; }); }
    function setList(L){ cur = L; th.innerHTML = ''; pb.hidden = nb.hidden = L.length < 2; th.hidden = L.length < 2;
      L.forEach(function(src, k){ var b = el('button'); b.type = 'button'; b.setAttribute('aria-label', 'Фото ' + (k + 1)); b.appendChild(img(PSM(src), '')); b.onclick = function(){ show(k); }; th.appendChild(b); }); show(0); }
    /* вкладки помещений: «Все фото», «Ванная», «Санузел»… «До ремонта» в конце */
    var R = roomsOf(p).sort(function(x, y){ var a1 = /^(до|в процессе)/i.test(x) ? 1 : 0, b1 = /^(до|в процессе)/i.test(y) ? 1 : 0; return a1 - b1; });
    if (R.length){ var tabs = el('div', 'ob2-tabs');
      function tab(name, L){ var b = el('button', '', name + ' · ' + L.length); b.type = 'button'; b.onclick = function(){ tabs.querySelectorAll('button').forEach(function(x){ x.classList.remove('on'); }); b.classList.add('on'); setList(L); }; tabs.appendChild(b); return b; }
      tab(EST ? 'Все помещения' : 'Все фото', all).classList.add('on');
      R.forEach(function(r){ tab(r, all.filter(function(x){ return x && x.room === r; })); });
      var rest = all.filter(function(x){ return !(x && x.room); }); if (rest.length && rest.length < all.length) tab('Другое', rest);
      gal.appendChild(tabs); }
    main.onclick = function(){ lightbox(cur, gi); };
    /* на телефоне — листать пальцем */
    var tsx = 0, tdx = 0; main.addEventListener('touchstart', function(e){ tsx = e.touches[0].clientX; tdx = 0; }, { passive:true }); main.addEventListener('touchmove', function(e){ tdx = e.touches[0].clientX - tsx; }, { passive:true });
    main.addEventListener('touchend', function(){ if (Math.abs(tdx) > 45 && cur.length > 1){ show(gi + (tdx < 0 ? 1 : -1)); main._sw = Date.now(); } });
    main.addEventListener('click', function(e){ if (main._sw && Date.now() - main._sw < 400){ e.stopImmediatePropagation(); } }, true);
    gal.appendChild(main); gal.appendChild(th); lay.appendChild(gal);
    var card = el('aside', 'ob2-card');
    var D = isDesign(p);
    if (p.price){ card.appendChild(el('small', null, D ? 'Стоимость дизайн-проекта' : EST ? 'Стоимость работ по смете' : 'Стоимость работ на этом объекте')); card.appendChild(el('div', 'ob2-price' + (p.price.length > 12 ? ' long' : ''), p.price)); }
    else card.appendChild(el('b', 'ob2-ask', D ? 'Рассчитаем стоимость вашего проекта' : 'Рассчитаем стоимость вашего ремонта'));
    if (perM) card.appendChild(el('div', 'ob2-pm', '≈ ' + rub(perM) + ' за м²' + (p.days ? ' · ' + plural(p.days, 'день', 'дня', 'дней') : '')));
    var ul = el('ul'); (D ? ['Планировка, визуализации и чертежи', 'Ведомость материалов с ценами', 'Авторский надзор на ремонте', 'При ремонте у нас — дизайн-проект в подарок'] : EST ? ['Материалы оплачиваются отдельно', 'Объёмы уточним на бесплатном замере', 'Точную цену закрепим в договоре', 'Гарантия 3 года на все работы'] : ['Цена закреплена в договоре', 'Оплата по этапам после приёмки', 'Гарантия 3 года на все работы', /kapital|dizajner/.test(p.service || '') ? 'Дизайн-проект в подарок' : 'Фото с объекта каждую неделю']).forEach(function(t){ ul.appendChild(el('li', null, t)); }); card.appendChild(ul);
    var b1 = el('button', 'btn', D ? 'Хочу такой дизайн-проект' : 'Хочу такой же ремонт'); b1.type = 'button'; b1.onclick = function(){ openLead(D ? 'Хочу такой дизайн-проект' : 'Хочу такой же ремонт', { 'Объект': p.title + (p.price ? ', ' + p.price : '') }); }; card.appendChild(b1);
    var b2 = el('button', 'btn ghost', 'Бесплатный замер'); b2.type = 'button'; b2.onclick = function(){ openLead('Бесплатный замер'); }; card.appendChild(b2);
    var tel = el('a', 'ob2-tel', PHONE); tel.href = 'tel:' + TEL; card.appendChild(tel);
    lay.appendChild(card); box.appendChild(lay); setList(all);

    /* цифры */
    var nums = el('div', 'ob2-nums');
    [['Площадь', p.area ? String(p.area).replace('.', ',') + ' м²' : ''], ['Срок ремонта', p.days ? plural(p.days, 'день', 'дня', 'дней') : ''], ['Стоимость работ', p.price], ['Цена за м²', perM ? '≈ ' + rub(perM) : '']].filter(function(r){ return r[1]; }).forEach(function(r){ var d = el('div'); d.appendChild(el('small', null, r[0])); d.appendChild(el('b', null, r[1])); nums.appendChild(d); });
    if (nums.firstChild) box.appendChild(nums);   /* неизвестное не показываем */

    /* задача и работы */
    var hasD = !!(p.done && p.done.length), s1 = p.task || p.about || hasD ? sec(box, p.task ? 'Задача и что сделали' : EST ? 'Что предусмотрено' : p.about ? 'О ремонте' : 'Что сделали') : el('div'), two = el('div', 'two');
    if (p.about){ var ab = el('div', 'ob2-quote'); ab.appendChild(el('h3', null, EST ? 'О квартире' : 'Что получилось')); ab.appendChild(el('p', null, p.about)); two.appendChild(ab); }
    if (p.task){ var q = el('div', 'ob2-quote'); q.appendChild(el('h3', null, 'С чем пришёл клиент')); q.appendChild(el('p', null, p.task)); two.appendChild(q); }
    if (p.done && p.done.length){ var dn = el('div', 'box'); dn.appendChild(el('h3', null, EST ? 'Работы в расчёте' : 'Что мы сделали')); var dl = el('ul', 'ob2-done'); p.done.forEach(function(x){ dl.appendChild(el('li', null, x)); }); dn.appendChild(dl); two.appendChild(dn); }
    s1.appendChild(two);

    /* смета */
    if (p.smeta && p.smeta.length){
      var s2 = sec(box, EST ? 'Смета на ремонт' : 'Смета по объекту', (EST ? 'Из чего складывается стоимость работ. ' : 'Из чего сложилась стоимость работ. ') + (p.smetaNote || 'Материалы оплачивались отдельно.')); s2.id = 'smeta'; s2.style.scrollMarginTop = '90px';
      var tw = el('div', 'tw'), t = el('table', 'ptbl ob2-smeta'), tot = 0, mx = 0;
      p.smeta.forEach(function(r){ tot += kop(r[1]); mx = Math.max(mx, kop(r[1])); });
      var hr = el('tr'); hr.appendChild(el('th', null, 'Работы')); hr.appendChild(el('th', null, 'Сумма')); t.appendChild(hr);
      p.smeta.forEach(function(r){ var tr = el('tr'), a = el('td'); a.appendChild(el('b', null, r[0])); var bar = el('span', 'ob2-bar'), bi = el('i'); bi.style.width = (mx ? kop(r[1]) / mx * 100 : 0) + '%'; bar.appendChild(bi); a.appendChild(bar); tr.appendChild(a); tr.appendChild(el('td', null, money(kop(r[1])))); t.appendChild(tr); });
      var tt = el('tr', 'tot'); tt.appendChild(el('td', null, 'Итого за работы')); tt.appendChild(el('td', null, money(tot))); t.appendChild(tt);
      var G = smetaRows(p);
      if (G.length){ var gb = el('div', 'smf'), gm = Math.max.apply(null, G.map(function(g){ return g.k; })) || 1; tot = 0;
        G.forEach(function(g){ tot += g.k; var d = el('details'), sm = el('summary'), sl = el('span', 'smf-t', g.t), br = el('span', 'ob2-bar'), bi = el('i'); bi.style.width = g.k / gm * 100 + '%'; br.appendChild(bi); sl.appendChild(br); sm.appendChild(sl); sm.appendChild(el('b', null, money(g.k))); d.appendChild(sm); var ul = el('ul');
          g.r.forEach(function(r){ var li = el('li'), n = el('span', null, r.n); li.id = 'smeta-' + r.i; n.appendChild(el('small', null, r.q + ' × ' + r.s)); li.appendChild(n); li.appendChild(el('b', null, money(r.k))); ul.appendChild(li); }); d.appendChild(ul); gb.appendChild(d); });
        var ft = el('p', 'smf-tot', 'Итого за работы'); ft.appendChild(el('b', null, money(tot))); gb.appendChild(ft); s2.appendChild(gb); if (EST){ var fp = el('p', 'fine'); fp.innerHTML = 'Цены за единицу собраны в <a href="' + U('ceny.html') + '#prays">прайсе по видам работ</a>.'; s2.appendChild(fp); } }
      else { tw.appendChild(t); s2.appendChild(tw); }
      if (p.smetaPdf){ var pp = el('p', 'ob2-pdf'), pa = el('a', 'btn ghost', 'Подробная смета' + (p.smetaPdfRows ? ': ' + plural(p.smetaPdfRows, 'позиция', 'позиции', 'позиций') : '') + ' (PDF)'); pa.href = U(p.smetaPdf); pa.target = '_blank'; pa.rel = 'noopener'; pp.appendChild(pa); s2.appendChild(pp); }
      var f = el('p', 'fine'); f.innerHTML = 'Хотите такую же подробную смету на свою квартиру? <a href="#" data-lead="Смета на мою квартиру">Закажите бесплатный замер</a>'; s2.appendChild(f);
      var SV = { 'remont-pod-klyuch':'Ремонт под ключ', 'kapitalnyj-remont':'Капитальный ремонт', 'remont-v-novostrojke':'Ремонт в новостройке', 'dizajnerskij-remont':'Дизайнерский ремонт', 'kosmeticheskij-remont':'Косметический ремонт', 'remont-vannoj':'Ремонт ванной под ключ' }[p.service];
      if (SV){ var bk = el('p', 'fine'), ba = el('a', null, SV + ': состав работ и цены'), bc = el('a', null, 'Рассчитать свой вариант'); ba.href = ROOT + 'uslugi/' + p.service + '.html'; bc.href = MY; bk.appendChild(ba); bk.appendChild(document.createTextNode(' · ')); bk.appendChild(bc); s2.appendChild(bk); }
    }

    if (p.notes && p.notes.length){ var sn = sec(box, 'Что учтено в расчёте'), nw = el('div', 'why notes'); p.notes.forEach(function(r){ var d = el('div'); d.appendChild(el('b', null, r[0])); d.appendChild(el('span', null, r[1])); nw.appendChild(d); }); sn.appendChild(nw); }

    /* этапы */
    if (p.stages && p.stages.length){
      var s3 = sec(box, 'Как шёл ремонт', p.days ? 'Всего ' + plural(p.days, 'день', 'дня', 'дней') + ' — точно по графику из договора.' : ''), tl = el('div', 'ob2-tl');
      p.stages.forEach(function(r){ var d = el('div'); d.appendChild(el('b', null, r[0])); d.appendChild(el('span', null, r[1])); tl.appendChild(d); });
      s3.appendChild(tl);
    }

    /* материалы */
    if (p.materials && p.materials.length){ var s4 = sec(box, EST ? 'Ориентир для закупки материалов' : 'Материалы'), m = el('div', 'ob2-mat'); p.materials.forEach(function(x){ m.appendChild(el('span', null, x)); }); s4.appendChild(m); }

    if (p.links && p.links.length){ var sl = sec(box, 'Услуги и цены'), dc = el('p', 'dchips'); p.links.forEach(function(r){ var a = el('a', null, r[0]); a.href = U(r[1]); dc.appendChild(a); }); sl.appendChild(dc); }

    /* отзыв и видео */
    [['reviews', 'Отзыв клиента'], ['videos', 'Видео с объекта']].forEach(function(k){
      var s = sec(box, k[1]); s.setAttribute('data-hide-empty', ''); var c = el('div'); c.dataset.project = p.id; s.appendChild(c);
      (k[0] === 'reviews' ? renderReviews : renderVideos)(c);
    });

    /* расчёт для своей квартиры */
    if (perM){
      var s5 = sec(box, 'Сколько будет стоить такой ремонт у вас'), cw = el('div', 'ob2-calc'), l = el('div');
      var lab = el('label'), lv = el('span'); lab.appendChild(el('span', null, 'Площадь вашей квартиры')); lab.appendChild(lv); l.appendChild(lab);
      var r = el('input'); r.type = 'range'; r.min = p.service === 'remont-vannoj' ? 2 : 20; r.max = p.service === 'remont-vannoj' ? 15 : 150; r.step = p.service === 'remont-vannoj' ? 0.01 : 1; r.value = p.area; r.setAttribute('aria-label', 'Площадь, м²'); l.appendChild(r);
      var lim = el('div', 'lim'); lim.appendChild(el('span', null, r.min + ' м²')); lim.appendChild(el('span', null, r.max + ' м²')); l.appendChild(lim);
      l.appendChild(el('p', 'fine', (EST ? 'По этой смете: ≈ ' : 'Считаем по фактической цене этого объекта: ≈ ') + rub(perM) + ' за м². Это не ставка из прайса: базовый расчёт «от» для вашей площади — в калькуляторе. Точную сумму закрепим в договоре после бесплатного замера.'));
      var res = el('div', 'ob2-res'); res.appendChild(el('small', null, p.type + ', работы')); var rv = el('b'); res.appendChild(rv);
      var rb = el('a', 'btn', ''); res.appendChild(rb);
      var my = el('a', 'btn ghost', p.service === 'remont-vannoj' ? 'Рассчитать мою ванную' : 'Рассчитать мою квартиру'); my.href = MY; res.appendChild(my);
      function rc(){ lv.textContent = r.value.replace('.', ',') + ' м²'; rv.textContent = '≈ ' + rub(Math.round(perM * r.value / 1000) * 1000); rb.textContent = 'Взять площадь ' + r.value.replace('.', ',') + ' м²'; rb.href = MY + '&a=' + r.value; }
      r.addEventListener('input', rc); rc();
      cw.appendChild(l); cw.appendChild(res); s5.appendChild(cw);
    }

    /* гарантии */
    var s6 = sec(box, 'Почему с нами спокойно'), why = el('div', 'why');
    [['Цена в договоре', 'Сумма за работы не меняется без вашего письменного согласия.'], ['Оплата по этапам', 'Платите только за то, что уже сделано и принято.'], ['Гарантия 3 года', 'На все работы, прописана в договоре.'], ['Отчёты каждую неделю', 'Фото и видео с объекта от прораба.']].forEach(function(r){ var d = el('div'); d.appendChild(el('b', null, r[0])); d.appendChild(el('span', null, r[1])); why.appendChild(d); });
    s6.appendChild(why);

    /* другие объекты */
    var o = el('div'); o.dataset.exclude = p.id; o.dataset.only = isDesign(p) ? 'design' : ''; o.dataset.title = isDesign(p) ? 'Другие дизайн-проекты' : EST ? 'Готовые объекты' : 'Другие объекты'; o.dataset.service = p.service || ''; box.appendChild(o); renderPortfolio(o);

    /* нижняя панель на телефоне */
    var bb = el('div', 'ob2-bottom'), x1 = el('a', 'a', 'Хочу так же'), x2 = el('a', 'b', 'Позвонить'); x1.href = '#'; x1.onclick = function(e){ e.preventDefault(); openLead('Хочу такой же ремонт', { 'Объект': p.title + (p.price ? ', ' + p.price : '') }); }; x2.href = 'tel:' + TEL; bb.appendChild(x1); bb.appendChild(x2); document.body.appendChild(bb);
  }

  var R = { portfolio:renderPortfolio, projects:renderProjects, reviews:renderReviews, rating:renderRating, videos:renderVideos, team:renderTeam, project:renderProject };
  /* отзывы — на каждой странице, в том же виде, что на главной: заголовок, бейджи рейтинга Яндекса и 2ГИС, карточки, «Все отзывы» */
  (function(){
    if (document.querySelector('[data-sm="reviews"]') || document.body.hasAttribute('data-no-reviews')) return;
    var main = document.querySelector('main'); var Rv = (SM.reviews || []).filter(function(r){ return r && r.text && !r.demo; }); if (!main || !Rv.length) return;
    var esc = hesc, b = mapBadges();
    var cards = Rv.slice(0, 3).map(function(r){ var pr = r.project && byId(r.project), tg = srcTag(r.source, 'src-tag'), k = starsN(r.stars);
      return '<article class="rvh-c"><div class="who"><span class="ava">' + esc((r.name || '?').trim().charAt(0).toUpperCase()) + '</span><div><b>' + esc(r.name) + '</b><small>' + esc(r.place || '') + '</small></div>' + (tg ? tg.outerHTML : '') + '</div>'
        + (k ? '<span class="st" role="img" aria-label="Оценка ' + k + ' из 5">' + '★★★★★'.slice(0, k) + '<i>' + '★★★★★'.slice(0, 5 - k) + '</i></span>' : '') + '<p>' + esc(r.text) + '</p><span class="src">' + [esc(r.work || ''), esc(r.date || '')].filter(Boolean).join(' · ') + (pr ? '<a class="rv-obj" href="' + esc(objUrl(pr)) + '">Объект: ' + esc(pr.title) + '</a>' : '') + '</span></article>'; }).join('');
    var sec = el('section', 'blk rv-auto rvh'); sec.setAttribute('aria-label', 'Отзывы клиентов');
    sec.innerHTML = '<div class="rvh-hd"><div><h2>Отзывы клиентов</h2><p>' + revNote(Rv) + '</p></div>' + (b ? '<div class="rvh-rates">' + b + '</div>' : '') + '</div><div class="rvh-grid">' + cards + '</div><div class="rvh-cta"><a class="rvh-btn" href="' + ROOT + 'otzyvy.html">Все отзывы</a></div>';
    var pf = main.querySelector('[data-sm="portfolio"]'), at = null;
    if (pf){ at = pf; var n = pf.nextElementSibling; while (n && n.matches('[data-hide-empty]') && n.querySelector('[data-sm="portfolio"]')){ at = n; n = n.nextElementSibling; } if (n && n.matches('section.cta')) at = n; }
    if (at) at.parentNode.insertBefore(sec, at.nextSibling);
    else { var ctas = main.querySelectorAll('section.cta'), last = ctas[ctas.length - 1]; if (last) main.insertBefore(sec, last); else main.appendChild(sec); }
  })();
  document.querySelectorAll('[data-sm]').forEach(function(b){ var f = R[b.dataset.sm]; if (!f || (!window.SM && b.firstElementChild)) return;   /* data.js не загрузился — готовый HTML не трогаем */
    if (f !== renderProject) b.textContent = ''; f(b); });   /* внутри блоков в HTML лежат простые ссылки для поиска — их заменяют карточки */
  /* смету рисует скрипт, поэтому к якорю #smeta докручиваем после отрисовки */
  /* ссылка из прайса на строку сметы: раскрываем раздел, подсвечиваем строку, рядом — возврат в прайс */
  function toRow(){
    var m = /^#smeta-\d+$/.test(location.hash), li = m && document.getElementById(location.hash.slice(1)), old = document.querySelector('.smf li.on'), d = li && li.closest('details');
    if (old){ old.classList.remove('on'); var ob = old.querySelector('.smf-b'); if (ob) ob.remove(); }
    if (!d) return;
    d.open = true; li.classList.add('on');
    var b = el('a', 'smf-b', '← Вернуться к прайсу'); b.href = U('ceny.html') + '#prays'; li.firstChild.appendChild(b);
      b.addEventListener('click', function(e){ if (/\/ceny\.html/.test(document.referrer) && history.length > 1 && !e.ctrlKey && !e.metaKey && !e.shiftKey){ e.preventDefault(); history.back(); } });
    li.scrollIntoView({ block:'center', behavior:'instant' });
  }
  if (/^#smeta-/.test(location.hash)){ toRow(); window.addEventListener('load', function(){ var li = document.querySelector('.smf li.on'); if (li) li.scrollIntoView({ block:'center', behavior:'instant' }); }); }
  window.addEventListener('hashchange', toRow);
  if (location.hash === '#smeta'){ var toS = function(){ var e = document.getElementById('smeta'); if (e) e.scrollIntoView({ block:'start', behavior:'instant' }); }; toS(); window.addEventListener('load', toS); }
  var n = document.querySelector('[data-sm-notice]');
  if (n) n.remove();
})();
