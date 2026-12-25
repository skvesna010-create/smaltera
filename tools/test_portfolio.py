#!/usr/bin/env python3
"""Проверка портфолио: копейки в смете и цене, режим «Фото по помещениям», «Показать ещё», объекты без цены и срока,
пакетная публикация из админки (GitHub подменён, наружу ничего не уходит).
Запуск из корня сайта: python3 tools/test_portfolio.py [папка для снимков]. Нужны playwright и Chrome."""
import asyncio, base64, copy, functools, http.server, json, os, re, shutil, sys, threading
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); OUT = sys.argv[1] if len(sys.argv) > 1 else None
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); B = f'http://127.0.0.1:{srv.server_port}'
threading.Thread(target=srv.serve_forever, daemon=True).start()
raw = open('assets/data.js', encoding='utf-8').read(); head = raw[:raw.index('{')]; D = json.loads(raw[raw.index('{'):raw.rindex('}') + 1])
pub = lambda d: [p for p in d['projects'] if not p.get('demo') and p['service'] != 'dizajn-proekt']
ID = 'remont-vannoj-v-zhk-dom-na-yasnoj'; O = next(p for p in D['projects'] if p['id'] == ID)
res = []; nb = lambda t: t.replace('\u00a0', ' ')
def ok(name, cond, info=''): res.append(bool(cond)); print(('  ok   ' if cond else '  FAIL ') + name + ('' if cond else f'  → {info}'))
FIT = "()=>document.documentElement.scrollWidth-document.documentElement.clientWidth"
async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path=shutil.which('google-chrome') or None, args=['--no-sandbox'])
        async def ctx(w, data=None, js=True):
            m = w < 800; c = await br.new_context(viewport={'width': w, 'height': 800 if m else 900}, is_mobile=m, has_touch=m, java_script_enabled=js, locale='ru-RU'); c.errs = []; c.posts = []
            async def route(r):
                u = r.request.url
                if r.request.method == 'POST': c.posts.append(u)
                if data and '/assets/data.js' in u: return await r.fulfill(body=head + json.dumps(data, ensure_ascii=False) + ';', content_type='application/javascript; charset=utf-8')
                await (r.continue_() if u.startswith((B, 'blob:', 'data:')) else r.abort())
            await c.route('**/*', route); p = await c.new_page(); p.on('pageerror', lambda e: c.errs.append(str(e)))
            if js: await p.add_init_script("try{localStorage.setItem('sm-ck','1')}catch(e){}")
            return c, p
        async def shot(p, n, **k):
            if OUT: os.makedirs(OUT, exist_ok=True); await p.screenshot(path=f'{OUT}/{n}.png', **k)
        grid = pub(D); P = [p for p in grid if not p.get('estimate')]; PH = [x for p in P for x in p['photos']]
        for w in (360, 390, 430, 1440):
            print(f'— объект, {w} px'); c, p = await ctx(w); await p.goto(f'{B}/obekty/{ID}/'); await p.wait_for_timeout(500); t = nb(await p.inner_text('main'))
            ok('заголовок страницы', await p.title() == O['seoTitle'], await p.title())
            ok('цена и итог с копейками', t.count('263 363,60 ₽') >= 3 and '22 645,10 ₽' in t and '34 770,50 ₽' in t, t.count('263 363,60 ₽'))
            ok('цена за м²', '71 957 ₽' in t and not re.search(r'7 195 \d{3}', t))
            r = nb(await p.inner_text('.ob2-res b')); ok('расчёт на ту же площадь', r == '≈ 263 000 ₽', r)
            ok('срок и этапы не показаны', 'Срок ремонта' not in t and 'Как шёл ремонт' not in t and '0 дней' not in t and '—\n' not in t)
            ok('обложка — душевая целиком', await p.evaluate("()=>{const i=document.querySelector('.ob2-main img');return i.src.includes('dushevaya')&&getComputedStyle(i).objectFit==='contain'&&i.naturalWidth===859}"))
            a = p.locator('#smeta a[href$=".pdf"]'); rq = await c.request.get(await a.evaluate('e=>e.href')); ok('подробная смета открывается', rq.status == 200 and (await rq.body())[:4] == b'%PDF' and '34 позиции' in await a.inner_text())
            ok('страница не шире экрана', await p.evaluate(FIT) <= 0); ok('без ошибок JS и отправок', not c.errs and not c.posts, c.errs)
            await shot(p, f'obekt-{w}'); await p.locator('#smeta').scroll_into_view_if_needed(); await shot(p, f'smeta-{w}'); await c.close()
            print(f'— фото по помещениям, {w} px'); c, p = await ctx(w); await p.goto(f'{B}/obekty.html'); await p.wait_for_timeout(300)
            m = await p.locator('.pj-mode button').all_inner_texts(); ok('счётчики вида', m == [f'Объекты · {len(grid)}', f'Фото по помещениям · {len(PH)}'], m)
            ok('по умолчанию — список объектов', await p.locator('.pj:visible').count() == min(12, len(grid)) and await p.locator('.rm:visible').count() == 0); await shot(p, f'spisok-{w}', full_page=True)
            await p.locator('.pj-mode button').nth(1).click(); chips = {x.rsplit(' · ', 1)[0]: int(x.rsplit(' · ', 1)[1]) for x in await p.locator('.rm-chips button').all_inner_texts()}
            ok('помещения считаются по данным', chips.pop('Все помещения') == len(PH) and chips == {r: sum(x['room'] == r for x in PH) for r in {x['room'] for x in PH}}, chips)
            ok('список скрыт, 12 фото', await p.locator('.pj:visible').count() == 0 and await p.locator('.rm').count() == 12); await shot(p, f'pomescheniya-{w}')
            while await p.locator('.pj-more:visible').count(): await p.locator('.pj-more:visible').click()
            ok('«Показать ещё» открывает все фото', await p.locator('.rm').count() == len(PH))
            await p.locator('.rm-chips button[data-room="Санузел"]').click(); ok('фильтр и адрес', await p.locator('.rm').count() == min(12, chips['Санузел']) and '#foto=' in p.url)
            await p.locator('.rm-ph').nth(1).click(); await p.wait_for_timeout(200); lb = await p.evaluate("()=>[document.querySelector('.lbx-st img').src,document.querySelector('.lbx-st img').alt,document.querySelector('.lbx-c').textContent,document.querySelector('.lbx-a').href]")
            x = [(q['src'], q['alt'], o['id']) for o in P for q in o['photos'] if q['room'] == 'Санузел'][1]; ok('увеличение: фото, номер, ссылка на объект', lb[0].endswith(x[0]) and lb[1] == x[1].strip() or lb[1] == x[1], lb); ok('ссылка ведёт на исходный объект', lb[2] == f'2 / {chips["Санузел"]}' and lb[3] == f'{B}/obekty/{x[2]}/', lb); await shot(p, f'uvelichenie-{w}')
            await p.keyboard.press('Escape'); await p.reload(); await p.wait_for_timeout(200); ok('перезагрузка сохраняет помещение', await p.locator('.rm-chips button.on').get_attribute('data-room') == 'Санузел')
            ok('страница не шире экрана', await p.evaluate(FIT) <= 0); await p.locator('.rm-obj').last.click(); await p.wait_for_load_state(); ok('подпись открывает объект', '/obekty/' in p.url and not c.errs, (p.url, c.errs)); await c.close()
        print('— 13 карточек, пример и дизайн-проект'); d = copy.deepcopy(D)
        d['projects'] = copy.deepcopy(grid[:12])
        for k in range(13 - len(d['projects'])): q = copy.deepcopy(P[0]); q['id'] = f'test-{k}'; d['projects'].append(q)
        q = copy.deepcopy(P[0]); q['id'] = 'demo'; q['demo'] = True; d['projects'].append(q); q = copy.deepcopy(P[0]); q['id'] = 'design'; q['service'] = 'dizajn-proekt'; d['projects'].append(q)
        q = d['projects'][12]; q['photos'][0]['room'] = 'Санузел кв. 45'; q['photos'][1].pop('room')
        for w in (390, 1440):
            c, p = await ctx(w, d); await p.goto(f'{B}/obekty.html'); await p.wait_for_timeout(300)
            ok(f'{w}: 12 из 13, кнопка «ещё 1»', await p.locator('.pj:visible').count() == 12 and await p.inner_text('.pj-more:visible') == 'Показать ещё 1 из 1', await p.locator('.pj:visible').count()); await p.click('.pj-more:visible')
            ok(f'{w}: все 13, без примера и дизайн-проекта', await p.locator('.pj:visible').count() == 13 and await p.locator('.pj-more:visible').count() == 0 and not await p.locator('.pj[href*="demo"],.pj[href*="design"]').count())
            await p.locator('.pj-mode button').nth(1).click(); ch = await p.locator('.rm-chips button').all_inner_texts(); ok(f'{w}: «Санузел кв. 45» — в санузлах, без помещения — отдельно', not any('45' in x for x in ch) and ch[-1] == 'Без помещения · 1', ch); await c.close()
        print('— объект без цены, срока и года'); d = copy.deepcopy(D); q = next(x for x in d['projects'] if x['id'] == ID); q.update(price='', days=0, year='', smeta=[], area=0, seoTitle='')
        for w in (360, 1440):
            c, p = await ctx(w, d); await p.goto(f'{B}/obekty/{ID}/'); await p.wait_for_timeout(400); t = nb(await p.evaluate("()=>document.querySelector('[data-sm=project]').innerText.split('Другие объекты')[0]")); h = await p.inner_text('.pg-hero')
            ok(f'{w}: пустого нет', not re.search(r'по запросу|undefined|null|NaN|Срок ремонта|Цена за м²|—\s*$|0 м²', t + h) and await p.locator('.ob2-nums,#smeta,.ob2-calc').count() == 0 and not c.errs, (t[:300], c.errs)); await shot(p, f'bez-ceny-{w}')
            for u, sel in (('/obekty.html', '.pj'), ('/uslugi/remont-vannoj.html', '.pf-card'), ('/', '#objGrid .ob')):
                await p.goto(B + u); await p.wait_for_timeout(400); t = await p.locator(f'{sel}[href*="{ID}"]').first.inner_text(); ok(f'{w}: карточка {u}', not re.search(r'undefined|null|Стоимость работ|0 дн|0 м²|₽', t), t)
            await c.close()
        c, p = await ctx(390, js=False); await p.goto(f'{B}/obekty/{ID}/'); ok('без JS: заголовок, обложка, фото, #smeta, PDF', await p.locator('h1').is_visible() and await p.locator('.ob2-main img').is_visible() and await p.locator('.ob2-th a img').count() == 5 and await p.locator('#smeta a[href$=".pdf"]').is_visible() and await p.evaluate(FIT) <= 0); await shot(p, 'bez-js'); await c.close()
        # ---------- админка: GitHub подменён, коммит остаётся в памяти ----------
        print('— админка: два объекта одной публикацией'); c = await br.new_context(viewport={'width': 1300, 'height': 900}, locale='ru-RU'); p = await c.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); G = {'blobs': 0, 'commits': []}
        paths = [os.path.relpath(os.path.join(a, f), '.') for a, ds, fs in os.walk('.') if '/.git' not in a for f in fs]
        async def gh(r):
            u = r.request.url; m = r.request.method; j = lambda o: r.fulfill(json=o, headers={'access-control-allow-origin': '*'})
            if m == 'OPTIONS': return await r.fulfill(status=204, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'})
            k = u.split('/repos/x/y')[1].split('?')[0]
            if k.startswith('/contents/'): return await r.fulfill(body=open(k[10:], encoding='utf-8').read(), content_type='text/plain; charset=utf-8', headers={'access-control-allow-origin': '*'})
            if k.startswith('/git/trees') and m == 'GET': return await j({'tree': [{'type': 'blob', 'path': x} for x in paths]})
            if k == '/git/trees': G['tree'] = r.request.post_data_json; return await j({'sha': 't'})
            if k == '/git/blobs': G['blobs'] += 1; return await j({'sha': 'b%d' % G['blobs']})
            if k == '/git/commits': G['commits'].append(r.request.post_data_json); return await j({'sha': 'c'})
            if k.startswith('/git/commits/'): return await j({'tree': {'sha': 't0'}})
            if k.startswith('/git/ref'): return await j({'object': {'sha': 's0'}})
            await j({'default_branch': 'main', 'permissions': {'push': True}})
        async def other(r): await (gh(r) if 'api.github.com' in r.request.url else r.continue_() if r.request.url.startswith((B, 'blob:', 'data:')) else r.abort())
        await c.route('**/*', other); await p.add_init_script("localStorage.setItem('sm-admin',JSON.stringify({repo:'x/y',token:'test'}))"); await p.goto(f'{B}/admin/'); await p.click('.side button[data-v="projects"]')
        fld = lambda t: p.locator('#dBody label.f', has_text=t).locator('input,textarea').first
        await p.click('text=+ Добавить объект'); ok('год не подставлен', await fld('Год').input_value() == '')
        await fld('Название объекта').fill('Ремонт ванной без точных данных в новом жилом комплексе на Юго-Западном'); await fld('Что получилось').fill('Обновили ванную.'); await p.locator('#dBody input[type=file][multiple]').set_input_files([O['photos'][0]['src'], O['photos'][1]['src']]); await p.wait_for_selector('text=Готово: 2 фото'); await p.click('#dMore')
        await p.wait_for_timeout(200); ok('сразу открыта новая пустая карточка', await fld('Название объекта').input_value() == '')
        await fld('Название объекта').fill('Кухня с копейками'); pr = fld('Стоимость работ'); await pr.fill('100500,5'); await pr.blur(); ok('цена с копейками', await pr.input_value() == '100 500,50 ₽', await pr.input_value())
        await p.locator('#dBody .rows').first.get_by_text('+ Строка').click(); rw = p.locator('#dBody .rows').first.locator('.row').nth(1).locator('input'); await rw.nth(0).fill('Работы'); await rw.nth(1).fill('100500.5'); ok('итог с копейками', '100 500,50' in nb(await p.locator('#dBody .sum').first.inner_text())); await p.click('#dSave')
        i = p.locator('.it', has_text='Ремонт ванной без точных').first; ids = await i.locator('a[href*="obekty/"]').get_attribute('href'); await i.get_by_text('Изменить').click(); await p.click('#dSave'); ok('адрес не меняется при повторном сохранении', await p.locator('.it', has_text='Ремонт ванной без точных').locator('a[href*="obekty/"]').get_attribute('href') == ids, ids)
        i = p.locator('.it', has_text='Дом на Ясной').first; await i.get_by_text('Изменить').click(); await p.locator('#dBody input').first.focus(); pr = fld('Стоимость работ'); await pr.focus(); await pr.blur(); await p.click('#dSave')
        await p.click('#publish'); await p.wait_for_selector('#ovOk:visible', timeout=30000); ok('публикация прошла', await p.inner_text('#ovT') == 'Опубликовано', await p.inner_text('#ovL')); T = {e['path']: e.get('content', '') for e in G['tree']['tree']}; N = json.loads(T['assets/data.js'][T['assets/data.js'].index('{'):T['assets/data.js'].rindex('}') + 1])['projects']
        ok('один коммит, два объекта, 4 файла фото', len(G['commits']) == 1 and len(N) == len(D['projects']) + 2 and G['blobs'] == 4, (len(G['commits']), len(N), G['blobs']))
        ok('прежние объекты не изменились, копейки на месте', N[:len(D['projects'])] == D['projects'], [(a['id'], k, a.get(k), b.get(k)) for a, b in zip(D['projects'], N) for k in {**a, **b} if a.get(k) != b.get(k)])
        a = next(x for x in N if x['title'].startswith('Ремонт ванной без')); h = T[f'obekty/{a["id"]}/index.html']; ok('страница без цены и срока', not re.search(r'по запросу|undefined|NaN|0 дн', h) and 'Рассчитаем стоимость вашего ремонта' in h and h.count('obekty/' + a['id'] + '/') >= 2)
        ok('страницы и карта сайта', T['sitemap.xml'].count('/obekty/') >= len(N) and '100\u00a0500,50\u00a0₽' in next(v for k, v in T.items() if 'kuhnya-s-kop' in k)); ok('страница «Дом на Ясной» из админки совпадает со сборкой', f'obekty/{ID}/index.html' not in T); ok('без ошибок JS', not errs, errs)
        await br.close()
    print(f'\n{sum(res)} из {len(res)}')
asyncio.run(main()); sys.exit(0 if all(res) else 1)
