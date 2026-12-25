#!/usr/bin/env python3
"""Отзывы: источник, оценка и объект показываются только когда они есть в данных. Данные подменяются в браузере, файлы не меняются.
Запуск из корня: python3 tools/test_otzyvy.py [папка для снимков]"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); SHOT = sys.argv[1] if len(sys.argv) > 1 else ''
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_port}/'; GIS = 'https://2gis.ru/ekaterinburg/firm/70000001118789671/tab/reviews'
raw = open('assets/data.js', encoding='utf-8').read(); head = raw[:raw.index('{')]; D = json.loads(raw[raw.index('{'):raw.rindex('}') + 1]); PID = D['projects'][0]['id']
T = lambda **k: dict({'name': 'Тест', 'place': '', 'work': '', 'date': '', 'stars': 5, 'source': '2gis', 'text': 'Тестовый отзыв', 'project': '', 'photo': ''}, **k)
SETS = {'рабочие': None, 'без проекта': [T()], 'с объектом': [T(project=PID, work='Работа')], 'чужой объект': [T(project='net-takogo')], 'без оценки': [T(stars='')], 'оценка 3': [T(stars=3)],
        'без источника': [T(source=''), T()], 'Яндекс без адреса': [T(source='yandex')], 'пусто': []}
PAGES = {'index.html': ('#revGrid .rev', '.st', '#reviews'), 'otzyvy.html': ('.rv-grid .rv', '.rv-stars', None), 'uslugi/remont-vannoj.html': ('.rvh-c', '.st', '.rv-auto')}
BAD = ('Яндекс Карт', 'нельзя подделать', 'привязан к объекту', 'на картах', 'Настоящие отзывы')
N = [0, 0]
def ok(name, c, x=''):
    N[0] += 1; N[1] += bool(c)
    if not c: print('ОШИБКА', name, x)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for w in (360, 1440):
            for sn, rv in SETS.items():
                c = await b.new_context(viewport={'width': w, 'height': 900}, is_mobile=w < 700); d = dict(D, reviews=D['reviews'] if rv is None else rv); body = head + json.dumps(d, ensure_ascii=False) + ';'; posts, errs = [], []
                async def r(x):
                    u = x.request.url
                    if x.request.method != 'GET': posts.append(u)
                    if '/assets/data' in u and '.js' in u: return await x.fulfill(body=body, content_type='text/javascript; charset=utf-8')
                    await (x.continue_() if '127.0.0.1' in u else x.abort())
                await c.route('**/*', r)
                for pg, (card, star, sec) in PAGES.items():
                    n = f'{w} {sn} {pg}:'; p = await c.new_page(); p.on('pageerror', lambda e: errs.append(str(e))); await p.goto(U + pg); await p.wait_for_timeout(250)
                    L = p.locator(card); k = len(d['reviews']); ok(n + ' карточек', await L.count() == k, await L.count())
                    if sec and not k: ok(n + ' блок скрыт', not await p.locator(sec).count() or not await p.locator(sec).is_visible())
                    if not sec and not k: ok(n + ' сообщение', await p.locator('.rv-none').is_visible())
                    for i, v in enumerate(d['reviews']):
                        t = L.nth(i); s = t.locator('.src-tag,.rv-src'); st = t.locator(star); o = t.locator('.rv-obj')
                        ok(n + ' источник', await s.count() == bool(v['source'])); 
                        if v['source'] == '2gis': ok(n + ' ссылка 2ГИС', await s.get_attribute('href') == GIS and await s.inner_text() == '2ГИС')
                        if v['source'] == 'yandex': ok(n + ' Яндекс без ссылки', await s.get_attribute('href') is None)
                        ok(n + ' звёзды', await st.count() == bool(v['stars'])); 
                        if v['stars']: ok(n + ' число звёзд', (await st.get_attribute('aria-label')) == f'Оценка {v["stars"]} из 5')
                        ok(n + ' объект', await o.count() == (v['project'] == PID))
                        if await o.count(): ok(n + ' адрес объекта', (await o.get_attribute('href')).endswith(f'/obekty/{PID}/') and os.path.exists(f'obekty/{PID}/index.html'))
                    tx = (await p.locator('main').inner_text()) + (await p.content()).split('</head>')[0]; ok(n + ' обещания', not [z for z in BAD if z in tx and not (z == 'Яндекс Карт' and sn == 'Яндекс без адреса')], [z for z in BAD if z in tx])
                    ok(n + ' без своего рейтинга', not await p.locator('.hr-score,.rv-score').count()); ok(n + ' виджет 2ГИС', await p.locator('iframe[src*="widget.2gis.ru"]').count() >= (1 if k or pg != 'uslugi/remont-vannoj.html' else 0))
                    ok(n + ' ширина', await p.evaluate('document.documentElement.scrollWidth<=screen.width'))
                    if pg == 'otzyvy.html': ok(n + ' фраза об источнике', ('У каждой публикации указан источник' in await p.locator('.lead').inner_text()) == all(v['source'] for v in d['reviews'])); ok(n + ' ссылка в тексте одна', await p.locator(f'.two a[href="{GIS}"]').count() == 1)
                    if pg == 'index.html': ok(n + ' переходы PR 16', await p.locator('.hero-links a[href$="/#smeta"]').is_visible() and await p.locator('.hl-calc').count() == 1 and await p.locator('.seo-l p a').count() == 2)
                    if SHOT and sn in ('рабочие', 'с объектом'):
                        e = p.locator(sec or 'main'); await p.add_style_tag(content='.ck,.mbar{display:none!important}'); await e.screenshot(path=f'{SHOT}/otz_{w}_{"r" if rv is None else "o"}_{pg.split("/")[-1][:-5]}.png')
                    await p.close()
                ok(f'{w} {sn} без ошибок и отправок', not posts and not errs, (posts, errs)); await c.close()
            c = await b.new_context(viewport={'width': w, 'height': 900}, java_script_enabled=False); p = await c.new_page(); await p.route('**/*', lambda x: x.continue_() if '127.0.0.1' in x.request.url else x.abort()); await p.goto(U + 'otzyvy.html')
            ok(f'{w} без JS: 2ГИС и портфолио', await p.locator(f'.two a[href="{GIS}"]').is_visible() and await p.locator('.lead a[href="/obekty.html"]').is_visible()); await c.close()
        await b.close()
    print(N[1], 'из', N[0]); return N[1] != N[0]
raise SystemExit(asyncio.run(main()))
