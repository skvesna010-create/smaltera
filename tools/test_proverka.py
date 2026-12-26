#!/usr/bin/env python3
"""Проверка сметы, примеры под расчётом, связи между страницами и три пути до заявки. Внешние адреса заблокированы, заявки уходят в заглушку.
Запуск из корня сайта: python3 tools/test_proverka.py [папка для снимков]"""
import asyncio, functools, http.server, json, os, re, shutil, sys, threading
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'tools'); sys.dont_write_bytecode = True; OUT = sys.argv[1] if len(sys.argv) > 1 else None
import prays, proverka
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); B = f'http://127.0.0.1:{srv.server_port}'
threading.Thread(target=srv.serve_forever, daemon=True).start()
res = []; nb = lambda t: ' '.join(re.sub('\u2060', '', t).replace('\u00a0', ' ').split())
def ok(n, c, i=''): res.append(bool(c)); print(('  ok   ' if c else '  FAIL ') + n + ('' if c else f'  → {i}'))
page = open(proverka.FILE, encoding='utf-8').read(); proverka.check()
ok('описание, canonical, карта сайта', 'canonical" href="https://domilia.ru/proverka-smety.html"' in page and open('sitemap.xml').read().count('proverka-smety.html') == 1 and len(re.search('<title>(.*?)</title>', page)[1]) <= 70 and 'noindex' not in page)
ok('цены в проверке — из прайса', all(prays.rub(r['rate'] * 100) in nb(page) for r in prays.ROWS if any(r['key'] in i.get('p', []) for i in proverka.D['items'])))
LINK = ['ceny.html', 'index.html', 'garantiya.html', 'uslugi/index.html'] + [f'uslugi/{x}.html' for x in ('remont-pod-klyuch', 'remont-vannoj', 'remont-sanuzla', 'kapitalnyj-remont')]
ok('вход в проверку со страниц цен и услуг', all('proverka-smety.html' in open(p, encoding='utf-8').read().split('<main')[1].split('<footer')[0] for p in LINK))
INIT = "try{localStorage.setItem('sm-ck','1')}catch(e){};Object.defineProperty(navigator,'webdriver',{get:()=>false});window.__p=0;window.print=()=>{__p++};window.__g=[];window.ym=function(){if(arguments[1]==='reachGoal')__g.push([arguments[2],arguments[3]||null])}"
async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path=shutil.which('google-chrome') or None, args=['--no-sandbox'])
        async def ctx(W, js=True, mail='true'):
            m = W < 800; c = await br.new_context(viewport={'width': W, 'height': 844}, is_mobile=m, has_touch=m, java_script_enabled=js, permissions=['clipboard-read', 'clipboard-write']); sent = []; errs = []
            async def gate(r):
                u = r.request.url
                if u.startswith(B): await r.continue_()
                elif '/lead/' in u: await r.fulfill(status=200 if mail == 'true' else 500, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body=json.dumps({'ok': mail == 'true', 'saved': True}))
                elif 'formsubmit.co' in u: sent.append(r.request.post_data or ''); await asyncio.sleep(.3); await r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body=json.dumps({'success': mail}))
                else: await r.abort()
            await c.route('**/*', gate); await c.add_init_script(INIT) if js else None; p = await c.new_page(); p.on('pageerror', lambda e: errs.append(str(e))); return c, p, sent, errs
        pick = lambda p, n, v: p.locator(f'input[name="{n}"][value="{v}"]').check(force=True)
        ids = lambda p: p.eval_on_selector_all('#ckQ fieldset', "a=>a.map(f=>f.querySelector('input').name.slice(2))")
        for W in (320, 390, 768, 1440):
            c, p, sent, errs = await ctx(W); n = f'{W}: '; await p.goto(f'{B}/proverka-smety.html?notrack'); await p.wait_for_timeout(300); R = p.locator('#ckR'); txt = lambda: R.inner_text()
            ok(n + 'сначала только выбор', not await ids(p) and not await p.locator('#ckGo').is_visible() and await p.locator('#ckW').is_hidden())
            await pick(p, 't', 'van'); await pick(p, 's', 'old'); await pick(p, 'x', 'vanna'); v = await ids(p); ok(n + 'с ванной не спрашиваем трап и подиум', 'vanna' in v and not {'trap', 'podium', 'steklo', 'unitaz', 'kuhnya', 'steny'} & set(v), v)
            await pick(p, 'x', 'dush'); v = await ids(p); ok(n + 'с душем спрашиваем трап, подиум и стекло', {'trap', 'podium', 'steklo', 'demontazh'} <= set(v) and 'vanna' not in v, v)
            await p.click('#ckGo .btn'); t = nb(await txt()); ok(n + 'пустая проверка без вывода', 'пока не ответили' in t and 'порядке' not in t and 'вопросов нет' not in t and not await p.locator('[data-copy]').count(), t)
            await pick(p, 'q-gidro', 'no'); await pick(p, 'q-trap', 'idk'); await pick(p, 'q-vyvoz', 'sep'); await pick(p, 'q-plitka', 'in'); await pick(p, 'q-podium', 'nn'); await p.click('#ckGo .btn'); t = nb(await txt())
            ok(n + 'частичная проверка', 'Отвечено 5 из' in t and 'Гидроизоляция входит в цену плиточных работ?' in t and 'Вывоз строительного мусора: сколько это стоит' in t and 'укладка плитки и затирка' in t and 'ненужное: подиум' in t and 'Пропущенные' in t, t)
            ok(n + 'ссылки на прайс совпадают по единице', await p.eval_on_selector_all('#ckR small a', "a=>a.length>0&&a.every(x=>/ceny\\.html#pr-/.test(x.href))") and '280 ₽ за м²' in t, t)
            await p.click('[data-copy]'); await p.wait_for_timeout(100); clip = await p.evaluate('navigator.clipboard.readText()'); ok(n + 'вопросы скопированы', clip.count('?') >= 3 and 'Гидроизоляция' in clip and 'Скопировано' in await txt(), clip)
            async with p.expect_download() as d: await p.click('[data-file]')
            ok(n + 'файл сохраняется', (await d.value).suggested_filename == 'voprosy-po-smete.txt')
            await p.click('[data-print]'); await p.emulate_media(media='print'); vis = await p.evaluate("[...document.querySelectorAll('.mn,.mf,#ckF,.ck-b,.cta')].filter(e=>e.checkVisibility()).length"); ok(n + 'печать: только результат', await p.evaluate('__p') == 1 and vis == 0 and await R.is_visible(), vis); await p.emulate_media(media='screen'); await p.evaluate("window.dispatchEvent(new Event('afterprint'))")
            await p.evaluate("()=>{navigator.clipboard.writeText=()=>Promise.reject()}"); await p.click('[data-copy]'); await p.wait_for_timeout(100); ok(n + 'нет доступа к буферу — текст можно выделить', 'Гидроизоляция' in await p.input_value('#ckTxt'))
            if OUT: await R.scroll_into_view_if_needed(); await p.screenshot(path=f'{OUT}/proverka-{W}.png')
            await p.locator('#ckR [data-lead]').click(); ok(n + 'форма открывается, результат цел', await p.locator('.ld form').is_visible() and 'Гидроизоляция' in await txt()); await p.keyboard.press('Escape')
            await pick(p, 'x', 'vanna'); await p.click('#ckGo .btn'); t = nb(await txt()); ok(n + 'смена варианта убирает скрытые ответы', 'трап' not in t.lower() and 'подиум' not in t.lower() and 'Отвечено 3 из' in t, t)
            await p.reload(); await p.wait_for_timeout(300); ok(n + 'после обновления ответы на месте', await p.locator('input[name="q-gidro"][value="no"]').is_checked())
            await p.locator('[data-clear="gidro"]').click(); ok(n + 'ответ можно убрать', not await p.locator('input[name="q-gidro"]:checked').count())
            for b in await p.locator('[data-all]').all(): await b.click()
            await pick(p, 'q-vyvoz', 'in'); await p.click('#ckGo .btn'); t = nb(await txt()); ok(n + 'всё включено: без замечаний и без гарантии полноты', 'вопросов нет' in t and 'не гарантия полноты' in t and 'Спросите' not in t, t)
            await p.locator('#ckR [data-reset]').click(); ok(n + 'начать заново', not await ids(p) and await R.is_hidden() and not await p.locator('input[name=t]:checked').count())
            await pick(p, 't', 'kv'); await pick(p, 's', 'pre'); await pick(p, 'x', 'both'); v = await ids(p); ok(n + 'квартира с предчистовой: без демонтажа и стяжки', {'steny', 'kuhnya', 'dveri', 'vanna', 'trap', 'unitaz'} <= set(v) and not {'demontazh', 'styazhka', 'kabel'} & set(v), v)
            await p.locator('input[name=w][value=su]').uncheck(force=True); v = await ids(p); ok(n + 'без санузла мокрых работ нет', 'gidro' not in v and 'kuhnya' in v and await p.locator('#ckX').is_hidden())
            g = await p.evaluate('__g'); names = [x[0] for x in g]; ok(n + 'событие начала — одно за открытие, без ответов', names.count('check_start') == 1 and all(x[1] in (None, {'mesto': 'proverka'}) for x in g), g)
            ok(n + 'адрес чистый, прокрутки вбок нет', p.url == f'{B}/proverka-smety.html?notrack' and await p.evaluate('document.documentElement.scrollWidth-innerWidth') <= 0, p.url)
            small = await p.evaluate("[...document.querySelectorAll('#proverka label,#proverka button')].filter(e=>e.checkVisibility()&&e.getBoundingClientRect().height<40).length"); ok(n + 'кнопки удобно нажимать', not small)
            if W == 1440:
                await p.focus('input[name=t]:checked'); await p.keyboard.press('ArrowRight'); ok(n + 'выбор с клавиатуры', await p.locator('input[name=t][value=van]').is_checked())
            ok(n + 'без ошибок JS', not errs, errs); await c.close()
        c, p, _, _ = await ctx(390, js=False); await p.goto(f'{B}/proverka-smety.html'); t = nb(await p.inner_text('main')); ok('без JS: вопросы, прайс и телефон доступны', await p.locator('.ck-all details').count() == 5 and 'Какой демонтаж входит' in t and await p.locator('main a[href="ceny.html#prays"]').count() and await p.locator('main a[href^="tel:"]').count() and not await p.locator('#proverka').is_visible()); await c.close()

        # ---------- примеры под расчётом ----------
        c, p, _, errs = await ctx(390)
        for u, sel, L in (('ceny.html', '#pcA', ((('newb', '45'), '42 м²', '715 500 ₽'), (('turnkey', '66'), '67 м²', '1 313 400 ₽'), (('capital', '40'), '67 м²', '836 000 ₽'), (('bath', '3,6'), '3,6 м²', None))),
                          ('uslugi/remont-pod-klyuch.html', '[data-a]', ((None, '30', '28 м²', '597 000 ₽'), (None, '80', '78 м²', None))), ('uslugi/kapitalnyj-remont.html', '[data-a]', ((None, '56', '67 м²', '1 506 400 ₽'),)), ('uslugi/remont-vannoj.html', '[data-a]', ((None, '3,6', '3,6 м²', None), (None, '4', '3,96 м²', None)))):
            await p.goto(f'{B}/{u}?notrack'); await p.wait_for_timeout(400)
            for x in L:
                if u == 'ceny.html': (ty, a), ex, mt = x; await p.select_option('#pcT', index=[y.startswith(ty + '|') for y in await p.eval_on_selector_all('#pcT option', 'o=>o.map(x=>x.value)')].index(True))
                else: _, a, ex, mt = x
                await p.fill(sel, a); await p.wait_for_timeout(60); t = nb(await p.inner_text('.pm')); ok(f'{u}, {a} м²: пример {ex}', f'{ex}, ' in t and (mt is None or mt in t), t)
            await p.fill(sel, 'абв'); await p.wait_for_timeout(60); ok(f'{u}: при ошибке примера нет', not await p.locator('[data-pe]').is_visible())
        await p.goto(f'{B}/uslugi/kapitalnyj-remont.html?notrack'); await p.fill('[data-a]', '20'); ok('капитальный 20 м²: минимум 330 000 ₽', '330 000' in nb(await p.inner_text('[data-r]'))); await p.fill('[data-a]', '56'); ok('капитальный 56 м²: 834 400 ₽', '834 400' in nb(await p.inner_text('[data-r]')) and 'calc=my&t=capital&a=56' in await p.get_attribute('[data-f]', 'href'), await p.get_attribute('[data-f]', 'href'))
        ok('расчёты без ошибок JS', not errs, errs); await c.close()

        # ---------- пути до заявки: успех, ошибка, повторное нажатие ----------
        async def send(p, wait, twice=True):
            f = p.locator('.ld form'); await f.locator('[name=phone]').fill('9120000000'); await f.locator('[name=consent]').check(); await p.evaluate("()=>{window.dmCap={token:()=>Promise.resolve('test')};}")
            await f.locator('button').click()
            if twice:
                try: await f.locator('button').click(timeout=250)
                except Exception: pass
            await p.wait_for_timeout(wait)
        for name, u, steps, lead in (('квартира → стоимость → пример → заявка', 'uslugi/remont-pod-klyuch.html', (('fill', '[data-a]', '60'), ('see', '.pm-e a', '58 м²'), ('click', '.rc-b [data-lead]', None)), '60 м²'),
                                     ('ванная → расчёт → замер', 'uslugi/remont-vannoj.html', (('fill', '[data-a]', '3,6'), ('see', '[data-r]', '149 000 ₽'), ('click', '.rc-b [data-lead]', None)), '3,6 м²'),
                                     ('прайс → проверка → вопросы → заявка', 'ceny.html', (('click', '.ckl .btn', None), ('radio', 's', 'old'), ('radio', 'x', 'dush'), ('radio', 'q-gidro', 'no'), ('click', '#ckGo .btn', None), ('see', '#ckR', 'Гидроизоляция входит'), ('click', '#ckR [data-lead]', None)), 'после проверки сметы')):
            for mail in ('true', 'false'):
                c, p, sent, errs = await ctx(390, mail=mail); await p.goto(f'{B}/{u}?notrack'); await p.wait_for_timeout(400)
                for k, s, v in steps:
                    if k == 'fill': await p.fill(s, v)
                    elif k == 'radio': await pick(p, s, v)
                    elif k == 'click': await p.locator(s).first.click(); await p.wait_for_timeout(400)
                    else: await p.wait_for_timeout(80); ok(f'{name}: виден результат', v in nb(await p.locator(s).first.inner_text()))
                await send(p, 900 if mail == 'true' else 2900); g = [x[0] for x in await p.evaluate('__g')]; body = ' '.join(json.loads(x).get('Источник', '') for x in sent)
                if mail == 'true': ok(f'{name}: заявка одна, цель lead одна', len(sent) == 1 and g.count('lead') == 1 and g.count('open_form') == 1 and lead in nb(body) and 'заявка у нас' in nb(await p.inner_text('.ld')), (len(sent), g, body))
                else: ok(f'{name}: при ошибке телефон для звонка, lead нет', g.count('lead') == 0 and 'Не получилось' in await p.inner_text('.ld'), g)
                ok(f'{name}: ответы не уходят в заявку', 'гидроизоляц' not in ' '.join(sent).lower()); await c.close()
        await br.close()
asyncio.run(main()); print(f'итого: {sum(res)} из {len(res)}'); sys.exit(0 if all(res) else 1)
