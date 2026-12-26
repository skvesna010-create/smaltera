#!/usr/bin/env python3
"""Проверка прайса на ceny.html: источник, повторная сборка, поиск, объёмы, сравнение, ссылки на строки смет, 320–1440 px, без JS.
Запуск из корня сайта: python3 tools/test_prays.py [папка для снимков]. Нужны playwright и Chrome. Внешние адреса заблокированы."""
import asyncio, copy, functools, http.server, json, os, re, shutil, sys, threading
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'tools'); sys.dont_write_bytecode = True; OUT = sys.argv[1] if len(sys.argv) > 1 else None
import prays
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); B = f'http://127.0.0.1:{srv.server_port}'
threading.Thread(target=srv.serve_forever, daemon=True).start()
raw = open('assets/data.js', encoding='utf-8').read(); P = json.loads(raw[raw.index('{'):raw.rindex('}') + 1])['projects']; res = []; nb = lambda t: ' '.join(re.sub('[\u00a0\u2060]', ' ', t).split())
def ok(n, c, i=''): res.append(bool(c)); print(('  ok   ' if c else '  FAIL ') + n + ('' if c else f'  → {i}'))
D = json.load(open('tools/prays.json', encoding='utf-8')); page = open('ceny.html', encoding='utf-8').read(); blk = re.search(r'<!--seo:prays-->.*?<!--/seo:prays-->', page, re.S)[0]

ok('источник без ошибок: 111 позиций, 10 разделов', not prays.check(D, P) and (len(D['rows']), len(D['sections'])) == (111, 10), prays.check(D, P))
for n, f in (('дубль ключа', lambda d: d['rows'][1].update(key=d['rows'][0]['key'])), ('пустая единица', lambda d: d['rows'][0].update(unit='')), ('нечисловая цена', lambda d: d['rows'][0].update(rate='4 200')),
             ('цена не как в смете', lambda d: d['rows'][0].update(rate=4300)), ('битая ссылка на пример', lambda d: d['rows'][0]['examples'][0].__setitem__(1, 'Нет такой строки')), ('единица не как в смете', lambda d: d['rows'][0].update(unit='шт.'))):
    d = copy.deepcopy(D); f(d); ok('сборка ловит: ' + n, prays.check(d, P))
ok("на странице цен нет «от 600 ₽/м²»", "от 600" not in nb(page)); ok('блок, стили и скрипт подключены по одному разу', all(page.count(x) == 1 for x in ('id="prays"', '<!--seo:prays-->', '<!--seo:praysj-->', 'assets/prays.min.css', 'assets/prays.min.js', 'id="smety"', 'id="pcCalc"')))
ok('в HTML все позиции, внутренних кодов нет', blk.count('<tr id="pr-') == 111 and not re.search(r'\b[A-Z]{2,4}\d?-\d{3}\b', blk))
ok('id на странице не повторяются', len(re.findall(r'\sid="([^"]+)"', page)) == len(set(re.findall(r'\sid="([^"]+)"', page))))
bad = []
for k, pid, n, txt in re.findall(r'<tr id="pr-([\w-]+)".*?href="obekty/([\w-]+)/#smeta-(\d+)"[^>]*>([^<]+)', blk):
    r = next(x for x in D['rows'] if x['key'] == k); h = open(f'obekty/{pid}/index.html', encoding='utf-8').read(); m = re.search(rf'<li id="smeta-{n}"><span>(.*?)<small>(.*?)</small>', h)
    if not m or nb(m[1]) != nb(r['examples'][0][1]) or ('rate' in r and not nb(m[2]).endswith('× ' + prays.rub(r['rate'] * 100))): bad.append((k, m and m.groups()))
ok('каждая ссылка ведёт к своей строке сметы с той же ставкой', not bad and blk.count('#smeta-') == 111, bad[:3])

FIND = {'елочка': ['laminat-elochka'], 'ЁЛОЧКА': ['laminat-elochka'], 'запил 45': ['zapil-45'], 'заусовка': ['zapil-45'], 'стык без порожка': ['styk-bez-porozhka', 'styk-germetik'], 'душевой подиум': ['podium'], '60х120': ['stena-60x120', 'pol-60x120'], '600×1200': ['stena-60x120', 'pol-60x120'],
        '60 на 120': ['stena-60x120', 'pol-60x120'], '1200x600': ['stena-60x120', 'pol-60x120'], '60х60': ['stena-60x60', 'pol-60x60'], 'плитка на стену 60x60': ['stena-60x60'], 'натяжной потолок': ['potolok-polotno'], 'шпатлевка': ['podgotovka-q3'], 'инсталляция': ['installyaciya'], 'поклейка обоев': ['oboi'], 'обои': ['oboi', 'grunt-oboi'], 'смеситель для кухни': ['smesitel-rakoviny'], 'монтаж натяжного потолка': ['potolok-polotno'], 'розеток': ['rozetka'], 'ремонт откосов': ['otkos-okno'], 'фартук': ['fartuk-pogonnyj', 'fartuk-krupnyj'], 'т-профиль': ['styk-profil'], 'розетка': ['rozetka'], 'укладка ламината': ['laminat-pryamo', 'laminat-elochka']}
NO = {'стык без порожка': ['styk-profil'], 'смеситель для кухни': ['smesitel-vanny'], '60х60': ['stena-60x120'], '60х120': ['stena-60x60'], 'елочка': ['laminat-pryamo'], 'плитка на стену 60x60': ['pol-60x60']}
async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path=shutil.which('google-chrome') or None, args=['--no-sandbox'])
        for w in (320, 390, 768, 1440, 0):
            js = w > 0; W = w or 390; m = W < 800; c = await br.new_context(viewport={'width': W, 'height': 844 if m else 900}, is_mobile=m, has_touch=m, java_script_enabled=js); p = await c.new_page(); errs = []; out = []; p.on('pageerror', lambda e: errs.append(str(e)))
            async def gate(r):
                if r.request.url.startswith(B): await r.continue_()
                else: out.append(r.request.url + ' ' + (r.request.post_data or '')); await r.abort()
            await c.route('**/*', gate); n = f'{W}{"" if js else " без JS"}: '
            if js: await p.add_init_script("try{localStorage.setItem('sm-ck','1')}catch(e){};Object.defineProperty(navigator,'webdriver',{get:()=>false});window.__g=[]")
            await p.goto(f'{B}/ceny.html?notrack'); await p.wait_for_timeout(500)
            wide = lambda: p.evaluate('document.documentElement.scrollWidth-innerWidth') if js else asyncio.sleep(0, 0)
            vis = lambda: p.evaluate("[...document.querySelectorAll('#prays tr[data-w]')].filter(x=>x.checkVisibility({contentVisibilityAuto:true})).map(x=>x.id.slice(3))")
            if not js:
                ok(n + 'разделы раскрываются, поиска и пустых кнопок нет', not await p.locator('#prF').is_visible() and not await p.locator('.pr-b').count() and await p.locator('.pr-s').count() == 10)
                await p.locator('#prays-poly summary').click(); ok(n + 'цена и пример видны', await p.locator('#pr-laminat-elochka .pr-c').is_visible() and '36 000 ₽' in nb(await p.locator('.pr-k[data-id=laminat]').inner_text()))
                await p.locator('#pr-laminat-elochka a').click(); await p.wait_for_timeout(400); ok(n + 'ссылка открывает страницу сметы', '/obekty/' in p.url and '#smeta-' in p.url)
                if OUT: await p.goto(f'{B}/ceny.html#prays'); await p.screenshot(path=f'{OUT}/nojs.png')
                await c.close(); continue
            await p.evaluate("void(window.smGoal=n=>{__g.push(n)})")
            await p.locator('.pr-j').click(); await p.wait_for_timeout(700); ok(n + 'переход сверху ведёт к прайсу', p.url.endswith('#prays') and 0 <= (await p.locator('#prays h2').bounding_box())['y'] < 500)
            if OUT: await p.screenshot(path=f'{OUT}/prays-{W}.png')
            for q, want in FIND.items():
                await p.fill('#prQ', q); v = await vis(); ok(n + f'поиск «{q}»', set(want) <= set(v) and not set(NO.get(q, [])) & set(v) and len(v) < 20, v)
            if OUT: await p.fill('#prQ', '60х120'); await p.locator('#prF').scroll_into_view_if_needed(); await p.screenshot(path=f'{OUT}/poisk-{W}.png')
            await p.fill('#prQ', 'бассейн'); ok(n + 'нет результата — подсказка и кнопка', not await vis() and await p.locator('#pr0').is_visible() and await wide() <= 0)
            await p.click('#prX'); ok(n + 'сброс возвращает прайс и раскрытый раздел', len(await vis()) == sum(r['sec'] == 'plitka' for r in D['rows']), len(await vis())); ok(n + 'сброс убран, адрес без параметров поиска', not await p.locator('#prX').is_visible() and p.url.endswith('ceny.html?notrack#prays'))
            await p.fill('#prQ', 'елочка'); await p.fill('#prQ', ''); ok(n + 'стирание запроса тоже возвращает всё', await p.locator('.pr-s:visible').count() == 10 and await p.locator('.pr-s[open]').count() == 1)
            await p.select_option('#prS', 'poly'); v = await vis(); ok(n + 'фильтр раздела', set(v) == {r['key'] for r in D['rows'] if r['sec'] == 'poly'})
            b = p.locator('#pr-laminat-elochka .pr-b'); await b.click(); i = p.locator('#q-pr-laminat-elochka'); o = p.locator('#r-pr-laminat-elochka')
            for t, want in (('20', '36 000 ₽'), ('3,6', '6 480 ₽'), ('3.6', '6 480 ₽'), ('0,333', '599,40 ₽'), ('', 'Введите свой объём'), ('12,5', '22 500 ₽'), ('1,2345', 'не больше трёх цифр'), ('абв', 'Введите число'), ('-5', 'Введите число'), ('0', 'больше нуля'), ('1 000', '1 800 000 ₽')):
                await i.fill(t); x = nb(await o.inner_text()); ok(n + f'ламинат ёлочкой, «{t}»', want in x and (await i.get_attribute('aria-invalid') == 'true') == (want[0] in 'ВнБб' and t != ''), x)
            await i.fill('20')
            if OUT: await b.scroll_into_view_if_needed(); await p.screenshot(path=f'{OUT}/raschet-{W}.png')
            await b.click(); ok(n + 'строка расчёта закрывается', not await i.count())
            await p.select_option('#prS', 'elektrika'); await p.click('#pr-rozetka .pr-b'); i = p.locator('#q-pr-rozetka'); o = p.locator('#r-pr-rozetka'); r = next(x['rate'] for x in D['rows'] if x['key'] == 'rozetka')
            await i.fill('2,5'); a = nb(await o.inner_text()); await i.fill('7'); ok(n + 'штуки — только целые', 'целое число' in a and nb(prays.rub(r * 700)) in nb(await o.inner_text()), a)
            await p.click('#prX')
            await p.select_option('#prS', 'potolki'); ok(n + 'полотно потолка: без цены и расчёта, со ссылкой', not await p.locator('#pr-potolok-polotno .pr-b').count() and await p.locator('#pr-potolok-polotno a').count() == 1 and 'По составу работ' in await p.locator('#pr-potolok-polotno').inner_text() and 'по 900 ₽' in nb(await p.locator('#pr-potolok-polotno').inner_text())); await p.click('#prX')
            for k, a, y, d in (('laminat', '18 000 ₽', '36 000 ₽', '18 000 ₽'), ('stena', '50 400 ₽', '55 200 ₽', '4 800 ₽'), ('styk', '3 100 ₽', '1 300 ₽', '1 800 ₽')):
                x = p.locator(f'.pr-k[data-id={k}]'); t = nb(await x.inner_text()); ok(n + f'сравнение «{k}» по умолчанию', a in t and y in t and 'Разница — ' + d in t, t)
            for v, w1 in (('1', ('1 550 ₽', '650 ₽', '900 ₽')), ('1,6', ('2 480 ₽', '1 040 ₽', '1 440 ₽')), ('0,333', ('516,15 ₽', '216,45 ₽', '299,70 ₽'))):
                await p.fill('#c-styk', v); t = nb(await p.locator('.pr-k[data-id=styk]').inner_text()); ok(n + f'стык, {v} пог. м', all(x in t for x in w1), t)
            x = p.locator('#c-laminat'); k = p.locator('.pr-k[data-id=laminat]'); await x.fill('10,5'); t = nb(await k.inner_text()); await x.fill(''); e = nb(await k.inner_text()); await x.fill('1..2'); z = nb(await k.inner_text()); await x.fill('20'); ok(n + 'сравнение: дробь, пусто, ошибка, снова число', '9 450 ₽' in t and '18 900 ₽' in t and '—' in e and '₽ за' in e and 'Введите число' in z and '36 000 ₽' in nb(await k.inner_text()), (t, e, z))
            if OUT: await k.scroll_into_view_if_needed(); await p.screenshot(path=f'{OUT}/sravnenie-{W}.png')
            await p.fill('#prQ', 'ламинат'); await p.wait_for_timeout(1400); await p.fill('#prQ', 'плитка'); await p.wait_for_timeout(1400); g = await p.evaluate('__g'); ok(n + 'события по одному разу и без значений', sorted(g) == ['price_calc', 'price_compare', 'price_search'], g)
            ok(n + 'введённое не уходит во внешние запросы', not [u for u in out if re.search(r'%D0%BB%D0%B0%D0%BC|ламинат|price_|10,5', u)], out[:3]); await p.click('#prX')
            await p.evaluate("document.querySelectorAll('.pr-s').forEach(d=>d.open=true)"); ok(n + 'нет горизонтальной прокрутки', await wide() <= 0, await wide())
            small = await p.evaluate("[...document.querySelectorAll('#prays button,#prays input,#prays select,#prays .pr-x a,#prays summary')].filter(e=>e.checkVisibility()&&e.getBoundingClientRect().height<(innerWidth<700?40:30)).map(e=>e.className+e.textContent).slice(0,3)"); ok(n + 'элементы удобно нажимать', not small, small)
            cut = await p.evaluate("[...document.querySelectorAll('#prays td,#prays th,#prays .pr-v b,#prays .pr-v div')].filter(e=>e.checkVisibility()&&e.scrollWidth>e.clientWidth+1&&e.clientWidth>1&&!e.closest('thead')).map(e=>e.textContent).slice(0,3)"); ok(n + 'текст не обрезан', not cut, cut)
            if OUT: await p.locator('#prays').screenshot(path=f'{OUT}/ves-{W}.png')
            a = p.locator('#pr-laminat-elochka .pr-x a'); await a.click(); await p.wait_for_timeout(700); L = p.locator('.smf li.on'); ok(n + 'строка сметы раскрыта, видна и выделена', await L.count() == 1 and await L.is_visible() and 'лочк' in await L.inner_text() and '1 800 ₽' in nb(await L.inner_text()) and 0 < (await L.bounding_box())['y'] < 800, p.url)
            if OUT: await p.screenshot(path=f'{OUT}/stroka-{W}.png')
            await p.click('.smf-b'); await p.wait_for_timeout(700); q = p.locator('#pr-laminat-elochka'); ok(n + 'возврат к той же строке прайса', p.url.endswith('#pr-laminat-elochka') and await q.is_visible() and 0 < (await q.bounding_box())['y'] < 800, (p.url, await q.bounding_box(), await p.evaluate('[scrollY,document.body.scrollHeight]')))
            for a, s in (('3,6', '149 000'), ('4', '159 600'), ('5', '199 500')):
                await p.select_option('#pcT', index=[x.startswith('bath') for x in await p.eval_on_selector_all('#pcT option', 'o=>o.map(x=>x.value)')].index(True)); await p.fill('#pcA', a); ok(n + f'калькулятор ванной {a} м² → {s} ₽', s in nb(await p.inner_text('#pcR')), await p.inner_text('#pcR'))
            await p.goto(f'{B}/ceny.html?notrack#prays-dveri'); await p.wait_for_timeout(500); ok(n + 'якорь раздела раскрывает его', await p.locator('#prays-dveri[open]').count() == 1)
            await p.focus('#prays-dush summary'); await p.keyboard.press('Enter'); ok(n + 'разделы открываются с клавиатуры', await p.locator('#prays-dush[open]').count() == 1)
            ok(n + 'без ошибок JS', not errs, errs); await c.close()
        await br.close()
asyncio.run(main()); print(f'итого: {sum(res)} из {len(res)}'); sys.exit(0 if all(res) else 1)
