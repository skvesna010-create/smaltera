#!/usr/bin/env python3
"""Текст не выходит за кнопки, ссылки-кнопки, плашки и карточки. Все страницы, девять ширин. Внешние адреса заблокированы.
Запуск из корня сайта: python3 tools/test_knopki.py"""
import asyncio, functools, glob, http.server, os, shutil, sys, threading
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); B = f'http://127.0.0.1:{srv.server_port}'
threading.Thread(target=srv.serve_forever, daemon=True).start()
JS = """()=>{const out=[],seen=new Set();document.querySelectorAll('details').forEach(d=>d.open=true);
 const S='button,.btn,a[class*="btn"],.chip,.dchips a,.pr-j,.ck-o span,.ck-a span,.mn-cta,.ob2-bottom a,.kick,.sv-facts div,.calc>div,.cmp-b a,.mbar a,.mbar button,input[type=submit],.tag,summary,.box,.card';
 document.querySelectorAll(S).forEach(e=>{if(!e.checkVisibility()||e.closest('[hidden]'))return;const b=e.getBoundingClientRect();if(b.width<8||b.height<8)return;
  const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.textContent.trim()||!n.parentElement.checkVisibility())continue;const ps=getComputedStyle(n.parentElement);if(ps.position==='absolute'&&ps.clip!=='auto')continue;
   const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects()){if(q.width<1)continue;if(q.left<b.left-1.5||q.right>b.right+1.5||q.top<b.top-4||q.bottom>b.bottom+4){const k=e.className+'|'+e.textContent.trim().slice(0,45);if(!seen.has(k)){seen.add(k);out.push(k+' | текст '+Math.round(q.width)+', блок '+Math.round(b.width)+'×'+Math.round(b.height))}break}}}});return out}"""
async def main():
    P = [p for p in sorted(glob.glob('*.html') + glob.glob('uslugi/*.html') + glob.glob('blog/*.html') + glob.glob('obekty/*/index.html')) if not p.startswith('zen_') and p not in ('obekt.html', 'spasibo.html')]; bad = {}; n = 0
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path=shutil.which('google-chrome') or None, args=['--no-sandbox'])
        for m in (True, False):
            c = await br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=m, has_touch=m); await c.route('**/*', lambda r: r.continue_() if r.request.url.startswith(B) else r.abort()); await c.add_init_script("try{localStorage.setItem('sm-ck','1')}catch(e){}"); p = await c.new_page()
            for u in P:
                await p.goto(f'{B}/{u}?notrack'); await p.wait_for_timeout(200)
                if u == 'proverka-smety.html': await p.evaluate("()=>{for(const [n,v] of [['t','kv'],['s','old'],['x','both']])document.querySelector(`input[name=${n}][value=${v}]`).click();document.querySelector('input[name=q-gidro]').click();document.querySelector('input[name=q-trap][value=no]').click();document.querySelector('[data-show]').click()}")
                for w in ((320, 360, 390, 430) if m else (768, 1024, 1100, 1280, 1440)):
                    await p.set_viewport_size({'width': w, 'height': 844}); await p.wait_for_timeout(40); n += 1
                    for x in await p.evaluate(JS): bad.setdefault(x.split(' | ')[0], []).append(f'{u} {w}: {x.split(" | ")[1]}')
            await c.close()
        await br.close()
    for k, v in bad.items(): print('  FAIL', k, '→', len(v), 'мест, например', v[0], '…', v[-1])
    print(f'страниц {len(P)}, проверок {n}, кнопок с ошибкой {len(bad)}'); sys.exit(1 if bad else 0)
asyncio.run(main())
