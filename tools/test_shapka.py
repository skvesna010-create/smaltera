#!/usr/bin/env python3
"""Шапка на телефоне: ничего не шире экрана, логотип, звонок и меню видны целиком. Запуск из корня: python3 tools/test_shapka.py"""
import asyncio, functools, glob, http.server, os, threading
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
W = (320, 360, 390, 400, 401, 414, 430, 440, 460, 461, 480, 620, 1440)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_port}/'
P = [p for p in sorted(glob.glob('**/*.html', recursive=True)) if 'mn-bar' in open(p, encoding='utf-8').read() and p != 'obekt.html' and not p.startswith('admin/')]
JS = """()=>{const W=document.documentElement.clientWidth,g=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return {l:b.left,r:b.right,w:b.width,h:b.height,t:b.top,b:b.bottom}};
const a=g('.mn-logo'),p=g('.mn-phone'),m=g('.mn-burger'),e=[];const seen=(n,b)=>{if(!b||b.w<1||b.l<0||b.r>W+.5)e.push(n+' не помещается')};seen('логотип',a);seen('звонок',p);
if(W<=1140){seen('меню',m);if(m&&(m.w<44||m.h<44))e.push('меню мельче 44');if(p&&m&&p.r>m.l)e.push('звонок на меню')}
if(a&&p&&a.r>p.l)e.push('логотип на звонке');if(W<=460&&p&&(p.w<44||p.h<44))e.push('звонок мельче 44');
if(!/^tel:\\+79920014388$/.test(document.querySelector('.mn-phone').getAttribute('href')))e.push('номер');
if(document.documentElement.scrollWidth>screen.width&&screen.width<700&&screen.width>=360)e.push('страница шире экрана на '+(document.documentElement.scrollWidth-screen.width));return e}"""
async def main():
    n = bad = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        async def one(w):
            nonlocal n, bad
            c = await b.new_context(viewport={'width': w, 'height': 800}, is_mobile=w < 700, has_touch=w < 700); p = await c.new_page()
            await p.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url and r.request.resource_type != 'image' else r.abort())
            for u in P:
                await p.goto(U + u); await p.wait_for_timeout(60); e = await p.evaluate(JS); n += 1
                if e: bad += 1; print('ОШИБКА', w, u, e)
            if w < 700:
                await p.goto(U + 'obekty.html'); await p.click('.mn-burger'); await p.wait_for_timeout(250)
                if not await p.is_visible('#mnMob') or await p.evaluate(JS): bad += 1; print('ОШИБКА', w, 'меню открыто', await p.evaluate(JS))
            await c.close()
        for i in range(0, len(W), 3): await asyncio.gather(*(one(w) for w in W[i:i + 3]))
        await b.close()
    print(f'страниц {len(P)}, ширин {len(W)}, проверок {n}, с ошибками {bad}'); return bad
raise SystemExit(bool(asyncio.run(main())))
