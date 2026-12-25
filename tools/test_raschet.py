#!/usr/bin/env python3
"""Проверка страниц предварительных расчётов (estimate в data.js): смета, галерея, ссылки, вид ремонта, участие в сетке и отделение от готовых работ.
Запуск из корня сайта: python3 tools/test_raschet.py [папка для снимков]. Нужны playwright и Chrome."""
import asyncio, functools, http.server, json, os, re, shutil, sys, threading
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); OUT = sys.argv[1] if len(sys.argv) > 1 else None
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); B = f'http://127.0.0.1:{srv.server_port}'
threading.Thread(target=srv.serve_forever, daemon=True).start()
raw = open('assets/data.js', encoding='utf-8').read(); P = json.loads(raw[raw.index('{'):raw.rindex('}') + 1])['projects']; res = []; nb = lambda t: re.sub('[\u00a0\u2060]', ' ', t)
def ok(n, c, i=''): res.append(bool(c)); print(('  ok   ' if c else '  FAIL ') + n + ('' if c else f'  → {i}'))
kop = lambda t: int(re.sub(r'\D', '', t.split(',')[0]) or 0) * 100 + int((t.split(',')[1] + '00')[:2] if ',' in t else 0)
BAD = r'Что мы сделали|Как шёл ремонт|фактической цене|на этом объекте|Срок ремонта|undefined|NaN'
async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path=shutil.which('google-chrome') or None, args=['--no-sandbox'])
        for o in [p for p in P if p.get('estimate') and not p.get('demo')]:
            rows = [r for r in o['smetaFull'] if not r.startswith('#')]; sec = {}; cur = ''
            for r in o['smetaFull']:
                if r.startswith('#'): cur = r[1:].strip(); sec[cur] = 0
                else: a = [x.strip() for x in r.split('|')]; sec[cur] += round(float(a[2].replace(',', '.')) * int(a[3]) * 100)
            ok(f'{o["id"]}: разделы и итог сходятся до копейки', sec == {t: round(v * 100) for t, v in o['smeta']} and sum(sec.values()) == kop(o['price']), sec)
            ph = o['photos']; ok('ALT уникальны', len({x['alt'] for x in ph}) == len(ph))
            h = open(f'obekty/{o["id"]}/index.html', encoding='utf-8').read(); g = lambda r: re.search(r, h)[1]
            ok('Title, Description, canonical, og', len(g('<title>(.*?)</title>')) <= 70 and 100 < len(g('name="description" content="(.*?)"')) <= 165 and f'canonical" href="https://domilia.ru/obekty/{o["id"]}/"' in h and h.count('property="og:image"') == 1, (len(g('<title>(.*?)</title>')), len(g('name="description" content="(.*?)"'))))
            for w in (320, 360, 390, 430, 1440, 0):
                js = w > 0; W = w or 390; m = W < 800; c = await br.new_context(viewport={'width': W, 'height': 800 if m else 900}, is_mobile=m, has_touch=m, java_script_enabled=js); p = await c.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
                await c.route('**/*', lambda r: r.continue_() if r.request.url.startswith(B) else r.abort())
                if js: await p.add_init_script("try{localStorage.setItem('sm-ck','1')}catch(e){}")
                await p.goto(f'{B}/obekty/{o["id"]}/'); await p.wait_for_timeout(400); n = f'{W}{"" if js else " без JS"}: '; t = nb(await p.inner_text('main'))
                if not js: await p.evaluate("document.querySelectorAll('.smf details').forEach(d=>d.open=true)")
                ok(n + 'тип ремонта, цена, без слов о выполненных работах', o['type'] in t and 'Предварительный расчёт' not in t and o['price'] in t and not re.search(BAD, t), re.findall(BAD, t))
                ok(n + 'все позиции и разделы', await p.locator('.smf li').count() == len(rows) and await p.locator('.smf details').count() == len(sec) and kop(await p.inner_text('.smf-tot b')) == kop(o['price'])); ok(n + 'страница не шире экрана', await p.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth") <= 0)
                L = await p.eval_on_selector_all('main .dchips a, main .ob2-th a', 'a=>a.map(x=>x.href)'); ok(n + 'внутренние ссылки открываются', len(L) >= len(o['links']) and all([(await c.request.get(u)).status == 200 for u in L]), L)
                if js:
                    tabs = {x.rsplit(' · ', 1)[0]: int(x.rsplit(' · ', 1)[1]) for x in await p.locator('.ob2-tabs button').all_inner_texts()}; want = {r: sum(x['room'] == r for x in ph) for r in {x['room'] for x in ph}}; al = tabs.pop('Все помещения'); ok(n + 'помещения', al == len(ph) and tabs == want, tabs)
                    good = True
                    for r, k in want.items():
                        await p.locator('.ob2-tabs button', has_text=r).click(); Q = [x for x in ph if x['room'] == r]
                        for i in range(k):
                            s = await p.evaluate("()=>{const i=document.querySelector('.ob2-main img');return [i.src,i.alt,document.querySelector('.ob2-count').textContent]}"); good &= s[0].endswith(Q[i]['src']) and s[1] == Q[i]['alt'] and s[2] == f'{i + 1} / {k}'
                            if k > 1: await p.click('.ob2-nav.n')
                    ok(n + 'переключение помещений и кадров', good); await p.locator('.ob2-tabs button').first.click()
                    if OUT: os.makedirs(OUT, exist_ok=True); await p.screenshot(path=f'{OUT}/r{W}.png')
                    await p.locator('.smf summary').first.click(); ok(n + 'раздел раскрывается', await p.locator('.smf li').first.is_visible() and not await p.locator('.smf li').last.is_visible())
                    if OUT: await p.screenshot(path=f'{OUT}/r{W}-full.png', full_page=True)
                    ok(n + 'без ошибок JS', not errs, errs)
                await c.close()
            c = await br.new_context(viewport={'width': 1440, 'height': 900}); p = await c.new_page(); await c.route('**/*', lambda r: r.continue_() if r.request.url.startswith(B) else r.abort())
            for u, sel in (('/', '#objGrid .ob'), ('/obekty.html#foto', '.rm'), ('/uslugi/remont-v-novostrojke.html', '.pf-card'), ('/uslugi/remont-pod-klyuch.html', '.pf-card')):
                await p.goto('about:blank'); await p.goto(B + u); await p.wait_for_timeout(300)
                while await p.locator('.pj-more:visible').count(): await p.locator('.pj-more:visible').click()
                ok(f'{u}: в готовых объектах расчёта нет', await p.locator(sel).count() > 0 and await p.locator(f'{sel}[href*="{o["id"]}"], {sel} a[href*="{o["id"]}"], #mnObj a[href*="{o["id"]}"]').count() == 0)
            await p.goto(B + '/obekty.html')
            await p.locator('.pj-grid').wait_for()
            while await p.locator('.pj-more:visible').count(): await p.locator('.pj-more:visible').click()
            card = p.locator(f'.pj-grid .pj[href$="obekty/{o["id"]}/"]')
            shown = await card.count() == 1 and await card.is_visible()
            caption = ' '.join(nb(await card.inner_text()).lower().split()) if shown else ''
            ok('Карточка в общей сетке с типом ремонта и суммой без подписи', shown and 'pj-estimate' in (await card.get_attribute('class') or '').split() and nb(await card.locator('.pj-type').inner_text()).strip() == ' · '.join(nb(x) for x in (o.get('type'),o.get('district')) if x) and ' '.join(nb(await card.locator('.pj-price').inner_text()).split()) == ' '.join(nb(o['price']).split()), caption)
            ok('Карточка не дублируется отдельным блоком', not await p.locator(f'[data-fobj="{o["id"]}"]').count())
            G = [x for x in P if not x.get('demo') and x['service'] != 'dizajn-proekt']; nw = [x for x in G if x['service'] == 'remont-v-novostrojke']
            mn = await p.evaluate("()=>[...document.querySelectorAll('#mnObj a')].map(a=>[a.getAttribute('href').split('#')[1]||'',a.querySelector('em')?+a.querySelector('em').textContent:0])"); ok('счётчики меню равны сетке', ['', len(G)] in mn and ['novostrojki', len(nw)] in mn, mn)
            await p.click('.pj-filter button[data-cat="novostrojki"]'); ok('фильтр «В новостройках»: каждая квартира один раз', sorted(await p.eval_on_selector_all('.pj', "a=>a.filter(e=>e.offsetParent).map(e=>e.getAttribute('href').split('/').slice(-2)[0])")) == sorted(x['id'] for x in nw))
            u = '/uslugi/remont-v-novostrojke.html'
            await p.goto(B + u); await p.wait_for_timeout(300); f = p.locator(f'[data-fobj="{o["id"]}"]'); ok(f'{u}: отдельная карточка расчёта', await f.count() == 1 and nb(await f.locator('small').first.inner_text()).strip() == nb(o['type'])); await f.scroll_into_view_if_needed(); await p.wait_for_timeout(300)
            if OUT: await p.screenshot(path=f'{OUT}/k-{u.split("/")[-1]}.png')
            await c.close()
        await br.close()
    print(f'\n{sum(res)} из {len(res)}')
asyncio.run(main()); sys.exit(0 if all(res) else 1)
