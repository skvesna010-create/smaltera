/* Под результатом расчёта: ближайшая по площади смета с пояснением отличий и ориентир с материалами. Данные кладёт в разметку сборка (tools/vosem.py). */
(function(){
  var B = document.querySelector('[data-primer]'); if (!B) return;
  var D = JSON.parse(B.getAttribute('data-primer')), pre = B.getAttribute('data-pre'), rc = document.getElementById('rc'), pc = document.getElementById('pcCalc');
  var $ = function(s, r){ return (r || B).querySelector(s); }, pm = $('[data-pm]'), pe = $('[data-pe]'), chk = $('[data-pc]');
  function fm(n){ return Math.round(n).toLocaleString('ru-RU').replace(/\s/g, '\u00a0') + '\u00a0₽'; }
  function read(){
    var t, i, out;
    if (rc){ var k = $('[name="rc-k"]:checked', rc); t = k ? k.value : rc.dataset.rc; i = $('[data-a]', rc); out = $('[data-r]', rc); }
    else { t = document.getElementById('pcT').value.split('|')[0]; i = document.getElementById('pcA'); out = document.getElementById('pcR'); }
    var sum = parseInt(out.textContent.replace(/\D/g, ''), 10) || 0;
    return { t:t, a:sum ? parseFloat(i.value.replace(',', '.')) || 0 : 0, sum:sum };
  }
  function upd(){
    var r = read(), t = r.t, bath = t.indexOf('bath') >= 0, ok = r.a > 0 && t !== 'tbath' && t !== 'bath2', L, d;
    if (chk) chk.href = chk.href.replace(/#.*$/, '') + (bath ? '#vannaya' : '#kvartira');
    pe.hidden = !ok; pm.hidden = !ok || bath; if (!ok) return;
    if (bath){ L = D.ex.bath; d = 'bath'; } else if (t === 'capital' || t === 'design'){ L = D.ex.done; d = 'old'; } else { L = D.ex.flat.concat(t === 'turnkey' ? D.ex.done : []); d = t; }
    var e = L.reduce(function(p, x){ return Math.abs(x[0] - r.a) < Math.abs(p[0] - r.a) ? x : p; }); if (t === 'turnkey' && e[0] === 67) d = 'done';
    var a = $('a', pe); a.href = pre + e[2]; a.textContent = String(e[0]).replace('.', ',') + '\u00a0м², ' + e[1] + ' за работы'; $('small', pe).textContent = D.diff[d] || '';
    pm.textContent = 'С материалами, ориентир: эконом — от\u00a0' + fm(r.sum + r.a * D.econ) + ', стандарт — от\u00a0' + fm(r.sum + r.a * D.std);
  }
  var later = function(){ setTimeout(upd, 0); };
  (rc || pc).addEventListener('input', later); (rc || pc).addEventListener('change', later); (rc || pc).addEventListener('click', later);
  document.addEventListener('DOMContentLoaded', later); window.addEventListener('pageshow', later); later();
})();
