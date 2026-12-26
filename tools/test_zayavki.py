#!/usr/bin/env python3
"""Приём заявок: все формы сайта, автозаполнение, ошибки сервера, нет связи, повторное нажатие, цель lead. Сервер, почта и капча — заглушки, наружу ничего не уходит.
Запуск из корня сайта: python3 tools/test_zayavki.py"""
import asyncio, functools, glob, http.server, json, os, re, shutil, sys, threading, urllib.parse
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); B = f'http://127.0.0.1:{srv.server_port}'
threading.Thread(target=srv.serve_forever, daemon=True).start(); res = []
def ok(n, c, i=''): res.append(bool(c)); print(('  ok   ' if c else '  FAIL ') + n + ('' if c else f'  → {i}'), flush=True)
def sig(d, t):
    h = 0x811c9dc5
    for c in f'{d}|{t}|dm26': h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    a = '0123456789abcdefghijklmnopqrstuvwxyz'; s = ''
    while h: h, r = divmod(h, 36); s = a[r] + s
    return s
INIT = "try{localStorage.setItem('sm-ck','1');if(!sessionStorage.__g)sessionStorage.__g='[]'}catch(e){};Object.defineProperty(navigator,'webdriver',{get:()=>WD});window.ym=function(){if(arguments[1]==='reachGoal'){var g=JSON.parse(sessionStorage.__g);g.push(arguments[2]);sessionStorage.__g=JSON.stringify(g)}}"
CAP = "window.smartCaptcha={render:function(e,o){setTimeout(function(){o.callback('good')},20)}};window.dmCapOnload&&dmCapOnload()"
CORS = {'Access-Control-Allow-Origin': '*'}
class S:
    """Сценарий одного визита: crm — ответы по очереди, последний повторяется."""
    def __init__(s, crm=('ok',), mail='false', cap=True, wd='false'): s.crm, s.mail, s.cap, s.wd, s.got, s.mails, s.saved = list(crm), mail, cap, wd, [], [], {}
    async def open(s, br, W=390):
        m = W < 800; s.c = await br.new_context(viewport={'width': W, 'height': 844}, is_mobile=m, has_touch=m); await s.c.add_init_script(INIT.replace('WD', s.wd)); s.errs = []
        async def gate(r):
            u = r.request.url
            if u.startswith(B): return await r.continue_()
            if '/lead/' in u:
                b = dict(urllib.parse.parse_qsl(r.request.post_data or '')); s.got.append(b); a = s.crm.pop(0) if len(s.crm) > 1 else s.crm[0]
                if a == 'drop': return await r.abort()
                if a == 'hang': return
                if isinstance(a, tuple): await asyncio.sleep(a[0]); a = a[1]      # медленный ответ: (секунды, ответ)
                if a == 'nosaved': return await r.fulfill(status=200, headers=CORS, content_type='application/json', body='{"ok":true}')
                if a == 'strsaved': return await r.fulfill(status=200, headers=CORS, content_type='application/json', body='{"ok":true,"saved":"true"}')
                if a in (429, 500, 404): return await r.fulfill(status=a, headers=CORS, content_type='application/json', body='{"error":"x"}')
                if a == 'html': return await r.fulfill(status=200, headers=CORS, content_type='text/html', body='<html>ok</html>')
                s.saved[b.get('_id')] = b; return await r.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps({'ok': True, 'saved': a != 'unsaved', **({'review': True} if a == 'review' else {}), **({'again': True} if a == 'again' else {})}))
            if 'formsubmit' in u: s.mails.append(json.loads(r.request.post_data or '{}')); return await r.fulfill(status=200, headers={**CORS, 'Access-Control-Allow-Headers': '*'}, content_type='application/json', body=json.dumps({'success': s.mail}))
            if 'captcha.js' in u and s.cap: return await r.fulfill(status=200, content_type='text/javascript', body=CAP)
            await r.abort()
        await s.c.route('**/*', gate); s.p = await s.c.new_page(); s.p.on('pageerror', lambda e: s.errs.append(str(e))); return s.p
    async def goals(s): return json.loads(await s.p.evaluate('sessionStorage.__g'))
async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path=shutil.which('google-chrome') or None, args=['--no-sandbox'])
        async def home(s, W=390, i=0, auto=False, clicks=1, wait=1100, honey=False):
            p = await s.open(br, W); await p.goto(B + '/?notrack'); await p.wait_for_timeout(250); f = p.locator('form[data-lead]').nth(i)
            if not await f.is_visible(): await p.evaluate("document.querySelector('#cbModal')&&document.querySelector('#cbModal').classList.add('open')")
            c = f.locator('[name=consent]')
            if auto: await f.evaluate("f=>{f.querySelector('[type=tel]').value='89120000000'}")      # браузер подставил номер без события ввода
            else: await f.locator('[type=tel]').fill('9120000000')
            if honey: await f.evaluate("f=>{f.querySelector('[name=_honey]').value='x'}")
            if await c.count(): await c.check()
            b = f.locator('button[type=submit]')
            for k in range(clicks):
                try: await b.click(timeout=2000 if not k else 200)
                except Exception: pass
            await p.wait_for_timeout(wait); return p, f
        CONV = {'lead', 'lead_mail', 'spasibo', 'thanks'}
        async def alone(s, want, page=False):
            # итог через переход на «Спасибо», перезагрузку страницы и кнопку «Назад»: каждая цель один раз и только своя
            await s.p.wait_for_timeout(2600); u = s.p.url; await s.p.reload(); await s.p.wait_for_timeout(700)
            if page: await s.p.go_back(); await s.p.wait_for_timeout(500); await s.p.goto(B + '/spasibo.html?notrack'); await s.p.wait_for_timeout(700)
            g = sorted(x for x in await s.goals() if x in CONV); w = {'lead': ['lead', 'spasibo', 'thanks'], 'lead_mail': ['lead_mail'], '': []}[want]
            ok(f'  цели: {", ".join(w) or "нет"}; страница «Спасибо»: {"да" if page else "нет"}', g == w and ('spasibo' in u) == page, (g, u))
        async def msg(f): return await f.locator('.res').inner_text() if await f.locator('.res').count() else ''
        s = S(); p = await s.open(br); await p.goto(B + '/?notrack'); N = await p.locator('form[data-lead]').count(); await s.c.close()
        for W in (390, 1440):
            for i in range(N):
                s = S(); p, f = await home(s, W, i); b = s.got[0] if s.got else {}; g = await s.goals(); d = '79120000000'
                ok(f'главная {W}, форма {i + 1} из {N}: принята, lead один', len(s.got) == 1 and g.count('lead') == 1 and b.get('phone') == '+7 (912) 000-00-00' and b.get('_k') == sig(d, b['_t']) and b.get('_cap') == 'good' and b.get('_id') and 'Источник' in b['comment'], (len(s.got), g, b)); ok(f'  письмо ушло параллельно', len(s.mails) == 1 and s.mails[0]['Телефон'] == '+7 (912) 000-00-00'); ok('  без ошибок JS', not s.errs, s.errs); await s.c.close()
        s = S(); p, f = await home(s, auto=True); ok('автозаполнение и отправка за доли секунды: заявка принята, номер исправлен', len(s.got) == 1 and s.got[0]['phone'] == '+7 (912) 000-00-00' and 'fast' in s.got[0]['_f'] and 'lead' in await s.goals(), (s.got, await msg(f))); await s.c.close()
        s = S(); p, f = await home(s, clicks=3); ok('три нажатия — одна заявка', len(s.got) == 1 and (await s.goals()).count('lead') == 1, len(s.got)); await p.wait_for_timeout(900); ok('после приёма открывается «Спасибо»', p.url.endswith('/spasibo.html'), p.url); await s.c.close()
        s = S(('review',)); p, f = await home(s); ok('сервер сохранил с пометкой «спам»: человеку спасибо, lead нет', 'Заявка отправлена' in await msg(f) and 'lead' not in await s.goals()); await alone(s, ''); await s.c.close()
        s = S(('review',)); p, f = await home(s, honey=True); ok('скрытое поле заполнено: признак ушёл на сервер, письма и lead нет', s.got and 'honey' in s.got[0]['_f'] and not s.mails and 'lead' not in await s.goals(), s.got); await s.c.close()
        s = S(wd='true'); p, f = await home(s); ok('автоматический браузер: не отправляем и не говорим «принято»', not s.got and not s.mails and 'Не получилось' in await msg(f)); await s.c.close()
        for nm, crm, w in (('500', (500,), 2600), ('429', (429,), 900), ('404', (404,), 900), ('ответ не JSON', ('html',), 900), ('сервер не сохранил', ('unsaved',), 900), ('в ответе нет saved', ('nosaved',), 900), ('saved строкой', ('strsaved',), 900)):
            s = S(crm); p, f = await home(s, wait=w); t = await msg(f); v = await f.locator('[type=tel]').input_value()
            ok(f'ошибка «{nm}»: сообщение, телефон на месте, lead нет', 'отправ' in t and '992' in t and 'Заявка отправлена' not in t and v == '+7 (912) 000-00-00' and not {'lead', 'spasibo'} & set(await s.goals()) and await f.locator('button[type=submit]').is_enabled(), (t, v, await s.goals()))
            if nm == '500': n = len(s.got); s.crm = ['ok']; await f.locator('button[type=submit]').click(); await p.wait_for_timeout(900); ok('  повтор после ошибки: тот же номер заявки, lead один', len({x['_id'] for x in s.got}) == 1 and n == 2 and (await s.goals()).count('lead') == 1, (n, await s.goals()))
            await s.c.close()
        s = S(('drop', 'ok')); p, f = await home(s, wait=2600); ok('обрыв связи: тихий повтор с тем же номером, заявка одна', len(s.got) == 2 and len(s.saved) == 1 and (await s.goals()).count('lead') == 1, (len(s.got), await msg(f))); await s.c.close()
        s = S((500,), mail='true'); p, f = await home(s, wait=2600); ok('CRM недоступна, почта приняла: заявка не потеряна', 'Заявка отправлена' in await msg(f), await msg(f)); await alone(s, 'lead_mail'); await s.c.close()
        s = S(('hang',), mail='true'); p, f = await home(s, wait=8900); ok('CRM молчит, почта приняла: ответ через 8 секунд, целей пока нет', 'Заявка отправлена' in await msg(f) and not CONV & set(await s.goals()), (await msg(f), await s.goals())); await p.wait_for_timeout(18500); ok('  CRM так и не ответила: один lead_mail, один номер отправки', len(s.got) == 2 and len({x['_id'] for x in s.got}) == 1); await alone(s, 'lead_mail'); await s.c.close()
        for nm, a, want in (('принята', 'ok', 'lead'), ('подозрительная', 'review', ''), ('ошибка 429', 429, 'lead_mail'), ('не сохранена', 'unsaved', 'lead_mail'), ('повтор прежней', 'again', '')):
            s = S(((9.5, a),), mail='true'); p, f = await home(s, wait=8600); ok(f'CRM ответила после 8 секунд, {nm}: человеку спасибо, до ответа целей нет', 'Заявка отправлена' in await msg(f) and not CONV & set(await s.goals()) and p.url.endswith('notrack'), await s.goals()); await p.wait_for_timeout(1300); await alone(s, want, a in ('ok', 'again')); await s.c.close()
        s = S(((13, 'ok'), 'ok'), mail='true'); p, f = await home(s, wait=14800); await alone(s, 'lead', True); ok('CRM ответила на вторую попытку, почта раньше: без двойного учёта', len({x['_id'] for x in s.got}) == 1); await s.c.close()
        s = S(('again',)); p, f = await home(s); ok('повтор той же заявки: человеку спасибо', 'Заявка отправлена' in await msg(f)); await alone(s, '', True); await s.c.close()
        # своя статистика и «Спасибо»
        for nm, a, m, L in (('принята', 'ok', 'false', 1), ('подозрительная', 'review', 'false', 0), ('только почта', 429, 'true', 0)):
            s = S((a,), mail=m); p = await s.open(br); await p.goto(B + '/'); await p.wait_for_timeout(300); f = p.locator('form[data-lead]').first; await f.locator('[type=tel]').fill('9120000000'); await f.locator('[name=consent]').check(); await f.locator('button[type=submit]').click(); await p.wait_for_timeout(1000); ev = await p.evaluate("JSON.parse(sessionStorage.dm_v||'{\"ev\":[]}').ev"); await p.wait_for_timeout(4000); ev = await p.evaluate("JSON.parse(sessionStorage.dm_v||'{\"ev\":[]}').ev"); ok(f'своя статистика, {nm}: отметок заявки {L}', len([e for e in ev if e[1] == 'L']) == L and len([e for e in ev if e[2] == 'lp_thanks']) == L and len([e for e in ev if e[2] == 'lead_mail']) == (m == 'true'), ev); await s.c.close()
        s = S(('hang',)); p, f = await home(s, wait=5000); ok('CRM молчит: пока ждём, успеха не показываем', 'Отправляем' in await msg(f) and 'lead' not in await s.goals()); await p.wait_for_timeout(21500); ok('  дальше ошибка и телефон', 'Не получилось' in await msg(f) and 'lead' not in await s.goals(), await msg(f)); await s.c.close()
        s = S(); p = await s.open(br); await p.goto(B + '/?notrack'); await p.wait_for_timeout(250); await s.c.set_offline(True); f = p.locator('form[data-lead]').first; await f.locator('[type=tel]').fill('9120000000'); await f.locator('[name=consent]').check(); await f.locator('button[type=submit]').click(); await p.wait_for_timeout(300)
        ok('нет интернета: сразу понятное сообщение', 'Нет связи' in await msg(f) and 'lead' not in await s.goals(), await msg(f)); await s.c.set_offline(False); await f.locator('button[type=submit]').click(); await p.wait_for_timeout(900); ok('  связь вернулась — повтор проходит', len(s.saved) == 1 and (await s.goals()).count('lead') == 1, await msg(f)); await s.c.close()
        s = S(cap=False); p, f = await home(s, wait=1200); ok('капча не загрузилась: заявка всё равно уходит', len(s.got) == 1 and s.got[0].get('_cap') == 'x' and 'Заявка отправлена' in await msg(f), (s.got, await msg(f))); await s.c.close()
        # окно на внутренних страницах
        async def dlg(s, u, W=390, auto=False):
            p = await s.open(br, W); await p.goto(f'{B}/{u}?notrack'); await p.wait_for_timeout(250); n = await p.evaluate("()=>{const b=[...document.querySelectorAll('main [data-lead],.ob2-bottom .a,.mf [data-lead]')].find(e=>!e.closest('#prays')||e.offsetParent);if(b){b.click();return 1}if(!window.smOpenLead)return 0;window.smOpenLead('Замер');return 2}"); f = p.locator('.ld form')
            if not n: return p, None
            if auto: await f.evaluate("f=>{f.phone.value='89120000000'}")
            else: await f.locator('[name=phone]').fill('9120000000')
            await f.locator('[name=consent]').check(); await f.locator('button').click(); return p, f
        L = [x for x in re.findall(r'<loc>https://domilia\.ru/([^<]*)', open('sitemap.xml').read()) if x]; bad = []; nolead = []
        for u in L:
            s = S(); p, f = await dlg(s, u)
            if not f: nolead.append(u); await s.c.close(); continue
            await p.wait_for_timeout(450); g = await s.goals()
            if not (len(s.got) == 1 and g.count('lead') == 1 and 'заявка у нас' in await p.inner_text('.ld') and not s.errs): bad.append((u, len(s.got), g, s.errs))
            await s.c.close()
        ok(f'окно заявки работает на всех страницах карты сайта: {len(L) - len(nolead)}', not bad, bad[:4]); ok('страницы без окна заявки ведут на звонок или главную', all('tel:' in open(u + 'index.html' if u.endswith('/') else u, encoding='utf-8').read() for u in nolead), nolead); print('       без окна:', nolead)
        for W in (320, 1440):
            s = S(); p, f = await dlg(s, 'ceny.html', W, auto=True); await p.wait_for_timeout(500); ok(f'окно {W}: автозаполнение', len(s.got) == 1 and s.got[0]['phone'] == '+7 (912) 000-00-00'); await s.c.close()
        for nm, crm, w in (('500', (500,), 2600), ('429', (429,), 600), ('обрыв связи', ('drop',), 2600)):
            s = S(crm); p, f = await dlg(s, 'uslugi/remont-vannoj.html'); await p.wait_for_timeout(w); t = await p.inner_text('.ld'); ok(f'окно, ошибка «{nm}»: телефон для звонка, lead нет', '992' in t and 'заявка у нас' not in t and 'lead' not in await s.goals() and await p.locator('.ld a[href^="tel:"]').count() and await f.locator('button').is_enabled(), t); await s.c.close()
        for nm, crm, m, want, pg in (('подозрительная', ('review',), 'false', '', False), ('только почта', (429,), 'true', 'lead_mail', False), ('принята', ('ok',), 'true', 'lead', True)):
            s = S(crm, mail=m); p, f = await dlg(s, 'uslugi/remont-vannoj.html', 1440); await p.wait_for_timeout(700); ok(f'окно, {nm}: человеку спасибо', 'заявка у нас' in await p.inner_text('.ld')); await alone(s, want, pg); await s.c.close()
        # две разные формы за один визит, прямой заход на «Спасибо»
        s = S(('ok',)); p, f = await home(s); await p.wait_for_timeout(1500); await p.goto(B + '/ceny.html?notrack'); await p.evaluate("smOpenLead('Замер')"); f = p.locator('.ld form'); await f.locator('[name=phone]').fill('9120000000'); await f.locator('[name=consent]').check(); await f.locator('button').click(); await p.wait_for_timeout(700); await alone(s, 'lead', True); await s.c.close()
        s = S(); p = await s.open(br); await p.goto(B + '/spasibo.html?notrack'); await p.wait_for_timeout(900); ok('прямой заход на «Спасибо»: целей нет', not CONV & set(await s.goals()), p.url); await s.c.close()
        # площадь из калькулятора доходит в заявке
        s = S(); p = await s.open(br); await p.goto(B + '/uslugi/remont-pod-klyuch.html'); await p.fill('[data-a]', '60'); await p.click('.rc-b [data-lead]'); f = p.locator('.ld form'); await f.locator('[name=phone]').fill('9120000000'); await f.locator('[name=consent]').check(); await f.locator('button').click(); await p.wait_for_timeout(500); ok('площадь и сумма из калькулятора — в заявке', '60 м²' in s.got[0]['comment'].replace('\u00a0', ' ') and '834 000' in s.got[0]['comment'].replace('\u00a0', ' '), s.got); await s.c.close()
        await br.close()
asyncio.run(main()); print(f'итого: {sum(res)} из {len(res)}'); sys.exit(0 if all(res) else 1)
