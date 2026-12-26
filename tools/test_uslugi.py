#!/usr/bin/env python3
"""Страницы услуг: расчёт по площади против калькуляторов на главной и в прайсе, ошибки ввода, перенос площади, сметы, цели, работа без JS.
Запуск из корня сайта: python3 tools/test_uslugi.py. Нужны playwright и Chrome. Заявки не отправляются: внешние запросы закрыты."""
import asyncio, functools, http.server, os, re, shutil, sys, threading, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); B = f'http://127.0.0.1:{srv.server_port}'
threading.Thread(target=srv.serve_forever, daemon=True).start()
VAN, SAN, KEY = 'uslugi/remont-vannoj.html', 'uslugi/remont-sanuzla.html', 'uslugi/remont-pod-klyuch.html'
ALL = [VAN, SAN, KEY, '', 'ceny.html', 'remont-odnokomnatnoj-kvartiry.html', 'uslugi/kapitalnyj-remont.html', 'uslugi/']
n = bad = 0
def ok(t, c, x=''):
    global n, bad; n += 1; bad += not c; print(('  ok   ' if c else '  FAIL ') + t + ('' if c else f' — {x}'))
nb = lambda t: re.sub(r'[\u00a0\u202f\u2060]', lambda m: '' if m[0] == '\u2060' else ' ', t or '')
num = lambda t: (re.search(r'от ([\d ]+) ₽', nb(t)) or [0, ''])[1].replace(' ', '')
async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path=shutil.which('google-chrome') or None, args=['--no-sandbox'])
        async def ctx(w=390, h=844, **k):
            c = await br.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 800, has_touch=w < 800, **k)
            async def rt(r):
                if r.request.url.startswith(B) and r.request.method == 'GET': await r.continue_()
                else: c.out.append(r.request.method + ' ' + r.request.url); await r.abort()
            c.out = []; await c.route('**/*', rt)
            await c.add_init_script("try{localStorage.setItem('sm-ck','1')}catch(e){};window.__g=[];window.ym=function(i,k,n){if(k==='reachGoal')__g.push(n)};window.__cls=0;try{new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)__cls+=e.value})).observe({type:'layout-shift',buffered:true})}catch(e){}")
            return c
        # --- вид на разных экранах ---
        for w in (360, 390, 768, 1440):
            c = await ctx(w, 900)
            for u in ALL:
                p = await c.new_page(); er = []; miss = []
                p.on('pageerror', lambda e: er.append(str(e))); p.on('response', lambda r: miss.append(r.url) if r.status >= 400 else None)
                await p.goto(f'{B}/{u}'); await p.wait_for_timeout(350); cls = await p.evaluate('__cls')
                o = await p.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth')
                ok(f'{w} /{u}: прокрутки вбок нет, ошибок нет, один h1', o <= 0 and not er and not miss and await p.locator('h1').count() == 1, (o, er, miss))
                if u in (VAN, SAN, KEY):
                    ok(f'{w} /{u}: сдвиг вёрстки {cls:.3f}', cls < .1)
                    im = p.locator('a.sv-img img'); bx = await p.locator('a.sv-img').bounding_box()
                    ok(f'{w} /{u}: фото объекта загружено и видно на первом экране', await im.evaluate('i=>i.complete&&i.naturalWidth>0') and bx['y'] < 700, bx)
                await p.close()
            await c.close()
        # --- одинаковые суммы на странице услуги, в прайсе и на главной ---
        c = await ctx(); s = await c.new_page(); h = await c.new_page(); q = await c.new_page(); await q.goto(f'{B}/ceny.html')
        for u, k, cases in ((VAN, 'bath', {'3,60': 149000, '3.96': 158004, '3,96': 158004, '4': 159600, '5': 199500, '1': 149000, '50': 1995000}), (SAN, 'bath', {'3,73': 149000, '3,74': 149226, '6': 239400}),
                            (KEY, 'turnkey', {'56': 778400, '21': 300000, '21,58': 300000, '21.59': 300101, '67': 931300, '56,4': 783960, '2000': 27800000})):
            await s.goto(f'{B}/{u}')
            for a, want in cases.items():
                await s.fill('#rc [data-a]', a); v = num(await s.inner_text('#rc [data-r]'))
                await q.select_option('#pcT', await q.evaluate(f"[...pcT.options].find(o=>o.value.startsWith('{k}|')).value")); await q.fill('#pcA', a); x = num(await q.inner_text('#pcR'))
                await h.goto(f'{B}/404.html'); await h.goto(f'{B}/#calc={k}&a={a.replace(",", ".")}'); await h.wait_for_timeout(80); y = num(await h.inner_text('#cRes'))
                ok(f'{k} {a} м²: {want}', v == x == y == str(want), (v, x, y))
        for a in ('', '0', '-4', 'abc', '3,9,6', '4 м', '3,123', '51', '0,5'):
            await s.goto(f'{B}/{VAN}'); await s.fill('#rc [data-a]', '4'); await s.fill('#rc [data-a]', a)
            ok(f'ошибка «{a}»: сумма убрана, подсказка видна, перехода нет', await s.inner_text('#rc [data-r]') == '—' and await s.is_visible('#rc [data-e]') and not await s.is_visible('#rc [data-f]') and '₽' not in await s.get_attribute('#rc [data-lead]', 'data-lead'))
        await s.goto(f'{B}/{KEY}'); await s.fill('#rc [data-a]', '2001'); ok('под ключ 2001 м²: ошибка', await s.inner_text('#rc [data-r]') == '—')
        await c.close()
        # --- два помещения, перенос площади, скачивание, цели ---
        c = await ctx(accept_downloads=True); p = await c.new_page(); await p.goto(f'{B}/{VAN}')
        await p.click('.sv-hero .row a.btn'); await p.wait_for_timeout(500); ok('«Рассчитать стоимость» ведёт к расчёту на этой странице', p.url.endswith('#raschet') and 0 <= (await p.locator('#raschet').bounding_box())['y'] < 200)
        ok('до ввода целей нет', await p.evaluate('__g') == [], await p.evaluate('__g'))
        await p.check('#rc [value=tbath]'); ok('два помещения: 229 000 ₽, площадь не спрашиваем', num(await p.inner_text('#rc [data-r]')) == '229000' and not await p.is_visible('#rc [data-a]'))
        await p.click('#rc [data-f]'); await p.wait_for_timeout(300); ok('подробный расчёт двух помещений', num(await p.inner_text('#cRes')) == '229000')
        await p.goto(f'{B}/{SAN}'); ok('выбор сохраняется на соседней странице', await p.is_checked('#rc [value=tbath]'))
        await p.check('#rc [value=bath]'); await p.fill('#rc [data-a]', '3,96'); await p.fill('#rc [data-a]', '4,2')
        g = await p.evaluate('__g'); ok('цель «calc» ушла один раз', g == ['calc'], g)
        await p.click('#rc [data-lead]'); await p.wait_for_timeout(400); g = await p.evaluate('__g'); ok('открытие формы — «open_form», не «lead»', g.count('open_form') == 1 and 'lead' not in g, g)
        t = nb(await p.inner_text('body')); ok('в форме видна сумма расчёта', '167 580 ₽' in t)
        await p.goto(f'{B}/{SAN}'); ok('площадь остаётся после перезагрузки', await p.input_value('#rc [data-a]') == '4,2')
        await p.click('#rc [data-f]'); await p.wait_for_timeout(400)
        ok('подробный расчёт открыт с той же площадью и суммой', await p.input_value('#cAreaIn') == '4,2' and num(await p.inner_text('#cRes')) == '167580', p.url)
        async with p.expect_download() as d: await p.click('#cDl')
        f = open(await (await d.value).path(), encoding='utf-8').read(); ok('скачанный расчёт: 4,2 м², 167 580 ₽', '4,2' in f and '167 580' in nb(f))
        await p.goto(f'{B}/{KEY}'); ok('площадь ванной не попала в расчёт квартиры', await p.input_value('#rc [data-a]') == '56')
        await p.fill('#rc [data-a]', '61.5'); await p.click('#rc [data-f]'); await p.wait_for_timeout(300); r = nb(await p.inner_text('#cRes'))
        ok('под ключ 61,5 м²: сумма и «санузел включён» без доплаты', num(r) == '854850' and 'санузел включён' in r and not await p.is_visible('#cSan'), r[:200])
        await p.goto(f'{B}/#calc=bath'); await p.wait_for_timeout(200); ok('старая ссылка /#calc=bath', 'ванная' in nb(await p.inner_text('#cRes')).lower())
        ok('наружу ничего не отправлено', not [x for x in c.out if x.startswith('POST')], c.out[:4]); await c.close()
        c = await ctx(); await c.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>false})"); p = await c.new_page()     # счётчик телефона не считает автоматические браузеры; запросы наружу закрыты
        await p.goto(f'{B}/{VAN}?notrack'); await p.evaluate("document.addEventListener('click',e=>e.preventDefault())"); t = p.locator('.cta a[href^="tel:"]'); await t.click(); await t.click(); g = await p.evaluate('__g'); ok('клик по телефону — «phone», один раз', g == ['phone'], g); await c.close()
        # --- сметы и ссылки ---
        c = await ctx(); p = await c.new_page(); await p.goto(f'{B}/{SAN}')
        ok('4 строки сметы закрыты', not await p.is_visible('.sm-m li')); await p.click('.sm-m summary'); v = [int(re.sub(r'\D', '', x)) for x in await p.locator('.box:has(.sm-m) .sm-l b').all_inner_texts()]
        ok('девять строк дают 242 000 ₽, раскрытые — 47 000 ₽', len(v) == 9 and sum(v) == 242000 and sum(v[5:]) == 47000 and await p.is_visible('.sm-m li'), v)
        seen = set()
        for u in ALL:
            await p.goto(f'{B}/{u}')
            for x in await p.evaluate("[...document.querySelectorAll('main a[href]')].map(a=>a.href)"):
                if x.startswith(B): seen.add(x)
        for x in sorted(seen):
            u, _, a = x.partition('#'); r = await c.request.get(u); t = await r.text()
            if r.status != 200 or a and '=' not in a and f'id="{a}"' not in t and a != 'smeta': ok('ссылка ' + x, False, r.status)
        ok(f'внутренние ссылки: {len(seen)}', len(seen) > 60)
        for x in sorted(y for y in seen if y.endswith('#smeta')):
            await p.goto(x); await p.wait_for_timeout(400); ok('смета открывается: ' + x.split('/')[-2], await p.locator('#smeta').count() == 1 and (await p.locator('#smeta').bounding_box())['y'] < 500)
        await c.close()
        # --- без JavaScript ---
        c = await ctx(java_script_enabled=False); p = await c.new_page()
        for u, t in ((VAN, ('149 000', '229 000', '89 000', '265 000', '263 363,60')), (SAN, ('149 000', '229 000', '242 000', 'Ещё 4 работы на 47 000')), (KEY, ('13 900', '1 468 000')), ('ceny.html', ('613 869,90', '706 696,10', '1 081 227,60', '1 555 292,65'))):
            await p.goto(f'{B}/{u}'); x = nb(await p.inner_text('main')); ok(f'без JS /{u}: цены и примеры на месте', all(y in x for y in t), [y for y in t if y not in x])
            if u != 'ceny.html': ok(f'без JS /{u}: неработающее поле скрыто, телефон есть', not await p.is_visible('#rc') and await p.locator('main a[href^="tel:"]').count() > 0)
        await br.close()
    print(f'{n - bad} из {n}'); sys.exit(bool(bad))
asyncio.run(main())
