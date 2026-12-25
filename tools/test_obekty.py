#!/usr/bin/env python3
"""Проверка портфолио в браузере: фильтры /obekty.html, страницы объектов, галерея, смета, работа без JS и без data.js.
Запуск из корня сайта:  python3 tools/test_obekty.py            — текущие файлы
                        python3 tools/test_obekty.py origin/main — другая версия, например чтобы увидеть исходную ошибку
Нужны playwright и Chrome. Внешние запросы и отправка форм закрыты. Ожидания считаются из data.js."""
import asyncio, functools, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
ref = sys.argv[1] if len(sys.argv) > 1 else None; site = ROOT; tmp = None
if ref:
    tmp = site = tempfile.mkdtemp(); subprocess.run(f'git archive {ref} | tar -x -C {tmp}', shell=True, check=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=site)); B = f'http://127.0.0.1:{srv.server_port}'
threading.Thread(target=srv.serve_forever, daemon=True).start()
t = open(site + '/assets/data.js', encoding='utf-8').read()
GRID = [p for p in json.loads(t[t.index('{'):t.rindex('}') + 1])['projects'] if not p.get('demo') and p['service'] != 'dizajn-proekt']
P = [p for p in GRID if not p.get('estimate')]
FLAT = 'kapitalnyj-remont-v-zhk-klubnyj-dom-na-o'
SVC = {'pod-klyuch': 'remont-pod-klyuch', 'kapitalnyj': 'kapitalnyj-remont', 'novostrojki': 'remont-v-novostrojke', 'vannye': 'remont-vannoj', 'dizajnerskij': 'dizajnerskij-remont', 'kosmeticheskij': 'kosmeticheskij-remont'}
want = lambda c: sorted(p['id'] for p in GRID if not c or p['service'] == SVC[c] or c in p.get('cats', []) or (c == 'pod-klyuch' and p['id'] == FLAT))
res = []
def kop(v): v = re.sub(r'[^\d,]', '', str(v).replace('.', ',')); a, _, b = v.partition(','); return int(a or 0) * 100 + int((b + '00')[:2])   # целые копейки
def ok(name, cond, info=''):
    res.append(bool(cond)); print(('  ok   ' if cond else '  FAIL ') + name + ('' if cond else f'  → {info}'))
CARDS = "()=>({ids:[...document.querySelectorAll('.pj')].filter(e=>e.offsetParent).map(e=>decodeURIComponent(e.getAttribute('href').split('obekty/')[1].replace('/',''))).sort(),on:[...document.querySelectorAll('.pj-filter button.on')].map(b=>b.dataset.cat),chips:Object.fromEntries([...document.querySelectorAll('.pj-filter button')].map(b=>[b.dataset.cat,+b.textContent.split('·')[1]]))})"
async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path=shutil.which('google-chrome') or None, args=['--no-sandbox'])
        async def ctx(w=360, js=True, data=True):
            m = w < 800; c = await br.new_context(viewport={'width': w, 'height': 780 if m else 900}, is_mobile=m, has_touch=m, java_script_enabled=js, locale='ru-RU'); c.reqs = []; c.posts = []; c.errs = []
            async def route(r):
                u = r.request.url
                if r.request.method == 'POST': c.posts.append(u)
                if not u.startswith(B) or (not data and '/assets/data.js' in u): return await r.abort()
                c.reqs.append(u); await r.continue_()
            await c.route('**/*', route); p = await c.new_page(); p.on('pageerror', lambda e: c.errs.append(str(e)))
            if js: await p.add_init_script("try{localStorage.setItem('sm-ck','1')}catch(e){};window.__cls=0;try{new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)window.__cls+=e.value})).observe({type:'layout-shift',buffered:true})}catch(e){}")
            return c, p
        async def cat(p, name, c):
            await p.wait_for_timeout(150)
            while await p.locator('.pj-more:visible').count(): await p.locator('.pj-more:visible').click()
            s = await p.evaluate(CARDS); ok(name, s['ids'] == want(c) and s['on'] == [c] and len(set(s['ids'])) == len(s['ids']), s); return s
        for w in (360, 1440):
            print(f'— фильтры, {w} px'); c, p = await ctx(w)
            for h in ('', 'vannye', 'novostrojki', 'pod-klyuch', 'chuzhoj-yakor'):
                await p.goto('about:blank'); await p.goto(f'{B}/obekty.html' + (f'#{h}' if h else '')); s = await cat(p, f'прямой вход #{h}', h if h in SVC else '')
            ok('счётчики равны числу карточек', all(n == len(want(k)) for k, n in s['chips'].items()) and 'pod-klyuch' in s['chips'], s['chips'])
            await p.goto('about:blank'); await p.goto(f'{B}/obekty.html#vannye'); await p.wait_for_timeout(200)
            # пункт живёт в меню «Объекты»: на телефоне оно скрыто, поэтому нажимаем саму ссылку скриптом
            hit = await p.evaluate("()=>{const a=document.querySelector('header a[href$=\"obekty.html#pod-klyuch\"]');if(a)a.click();return !!a}"); ok('пункт «Квартиры под ключ» есть в меню', hit)
            if not hit: await p.evaluate("location.hash='pod-klyuch'")
            await cat(p, 'с #vannye пункт меню «Квартиры под ключ»', 'pod-klyuch')
            await p.go_back(); await cat(p, 'Назад возвращает #vannye', 'vannye'); await p.go_forward(); await cat(p, 'Вперёд возвращает #pod-klyuch', 'pod-klyuch')
            await p.click('.pj-filter button[data-cat="novostrojki"]'); await cat(p, 'кнопка «В новостройках»', 'novostrojki'); ok('адрес следует за кнопкой', p.url.endswith('#novostrojki'), p.url)
            await p.reload(); await cat(p, 'перезагрузка сохраняет фильтр', 'novostrojki'); await p.click('.pj-filter button[data-cat=""]'); await cat(p, 'кнопка «Все»', '')
            await p.evaluate("location.hash='dizajnerskij'"); s = await cat(p, 'пустая категория показывает все объекты', '' if not want('dizajnerskij') else 'dizajnerskij')
            await p.click(f'.pj[href*="{FLAT}"]'); await p.wait_for_load_state(); ok('карточка открывает свой объект', p.url.endswith(f'/obekty/{FLAT}/'), p.url); await p.go_back(); ok('возврат к списку', '/obekty.html' in p.url)
            ok('без ошибок JS и отправок', not c.errs and not c.posts, (c.errs, c.posts))
            for o in P:
                u = f'{B}/obekty/{o["id"]}/'; ph = o['photos']; tot = sum(round(r[1] * 100) for r in o['smeta']); print(f'— {o["id"]}, {w} px')
                raw = open(f'{site}/obekty/{o["id"]}/index.html', encoding='utf-8').read(); og = re.findall(r'property="og:image" content="([^"]*)"', raw)
                ok('один og:image, обложка объекта', og == ['https://domilia.ru/' + ph[0]['src']] and raw.count('og:image:alt') == 1 and os.path.exists(site + '/' + ph[0]['src']), og)
                c, p = await ctx(w); await p.goto(u); await p.wait_for_timeout(500)
                g = await p.evaluate("()=>{const i=document.querySelector('.ob2-main img');return {n:document.querySelectorAll('.ob2-main').length,src:i.getAttribute('src'),alt:i.alt,w:i.naturalWidth,cnt:document.querySelector('.ob2-count').textContent,th:document.querySelectorAll('.ob2-th button').length,sm:document.querySelectorAll('#smeta').length,cls:window.__cls,o:document.documentElement.scrollWidth-document.documentElement.clientWidth}}")
                ok('обложка первая, галерея одна', g['n'] == 1 and g['src'].endswith(ph[0]['src']) and g['alt'].strip() == ph[0]['alt'].strip() and g['w'] > 0 and g['cnt'] == f'1 / {len(ph)}' and g['th'] == len(ph) and g['sm'] == 1 and g['o'] <= 0, g)
                ok('вёрстка не прыгает', g['cls'] < .05, g['cls'])
                full = {x['src'] for x in ph}; got = [r.split('?')[0][len(B) + 1:] for r in c.reqs]; ok('полный размер — только обложка, один раз', [x for x in got if x in full] == [ph[0]['src']], [x for x in got if x in full])
                for k in range(1, len(ph)):
                    await p.click('.ob2-nav.n'); a = await p.evaluate("()=>{const i=document.querySelector('.ob2-main img');return [i.getAttribute('src'),i.alt]}")
                    if not (a[0].endswith(ph[k]['src']) and a[1] == ph[k]['alt']): ok(f'кадр {k + 1}', False, a)
                ok('перелистывание: src и alt каждого кадра', True); await p.click('.ob2-nav.n')
                rooms = {}
                for x in ph: rooms[x.get('room')] = rooms.get(x.get('room'), 0) + 1
                tabs = [x.replace('\xa0', ' ') for x in await p.locator('.ob2-tabs button').all_inner_texts()]; ok('вкладки комнат', sorted(tabs[1:]) == sorted(f'{r} · {n}' for r, n in rooms.items() if r), tabs)
                if len(rooms) > 1:
                    await p.locator('.ob2-tabs button', has_text='Санузел').click(); ok('фильтр «Санузел»', (await p.inner_text('.ob2-count')).endswith(f'/ {rooms["Санузел"]}')); await p.locator('.ob2-tabs button').first.click()
                await p.click('.ob2-main img'); lb = "()=>{const i=document.querySelector('.lbx-st img');return [i.src,i.alt]}"; a = await p.evaluate(lb); await p.keyboard.press('ArrowRight'); b = await p.evaluate(lb)
                ok('увеличение: src и alt', a[0].endswith(ph[0]['src']) and a[1] == ph[0]['alt'] and b[0].endswith(ph[1]['src']) and b[1] == ph[1]['alt'], (a, b)); await p.keyboard.press('Escape'); ok('увеличение закрывается', await p.locator('.lbx').count() == 0)
                await p.goto('about:blank'); await p.goto(u + '#smeta'); await p.wait_for_timeout(900)
                s = await p.evaluate("()=>{const e=document.querySelector('#smeta h2').getBoundingClientRect(),h=document.querySelector('#mn, header').getBoundingClientRect(),r=document.elementFromPoint(e.left+5,e.top+5);return {y:e.top,vis:!!r&&!!r.closest('#smeta'),rows:document.querySelectorAll('#smeta tr:not(.tot)').length-1,t:document.querySelector('#smeta .tot').innerText}}")
                ok('#smeta: заголовок виден, строки и итог', s['vis'] and 0 < s['y'] < 300 and s['rows'] == len(o['smeta']) and kop(s['t']) == tot == kop(o['price']), s)
                await p.click('#smeta a[href*="#calc=my"]'); await p.wait_for_load_state(); ok('переход к расчёту', '#calc=my' in p.url and await p.locator('#quiz').count() == 1, p.url); ok('без ошибок JS и отправок', not c.errs and not c.posts, (c.errs, c.posts)); await c.close()
                for name, kw in (('без JS', dict(js=False)), ('data.js не загрузился', dict(data=False))):
                    c, p = await ctx(w, **kw); await p.goto(u); await p.wait_for_timeout(400); im = p.locator('.ob2-main img'); n = await im.count(); tx = (await p.inner_text('main')).replace('\xa0', ' ')
                    bx = await im.bounding_box() if n else None
                    ok(f'{name}: фото, описание, цена, смета', n == 1 and bx and bx['width'] > 200 and bx['height'] > 100 and (await im.get_attribute('src')) == '../../' + ph[0]['src'] and (o['task'] or o['about'])[:40] in tx and o['price'].replace('\xa0', ' ') in tx and await p.locator('#smeta').count() == 1 and o['title'].strip() in tx, (n, bx, tx[:200])); await c.close()
    print(f'\n{sum(res)} из {len(res)}')
try: asyncio.run(main())
finally:
    if tmp: shutil.rmtree(tmp)
sys.exit(0 if all(res) else 1)
