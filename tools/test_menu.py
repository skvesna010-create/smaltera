#!/usr/bin/env python3
"""Цены услуг в меню на всех страницах совпадают с прайсом калькулятора. Запуск из корня: python3 tools/test_menu.py"""
import glob, html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from seo_pages import OFFERS, MENU, menu_price
norm = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t)).replace('\u2060', '')).strip()
bad, pages, n = [], 0, 0
for k, v in OFFERS.items():      # микроразметка и меню — из одного прайса
    if MENU[k.split('/')[-1][:-5]][0] != v[0]: bad.append(f'{k}: в микроразметке {v[0]}, в калькуляторе {MENU[k.split("/")[-1][:-5]][0]}')
for k in MENU:                   # та же цена написана на самой странице услуги
    if menu_price(k)[3:].replace('/м²', '') not in norm(open(f'uslugi/{k}.html', encoding='utf-8').read().split('<main', 1)[1]): bad.append(f'uslugi/{k}.html: на странице нет цены {menu_price(k)}')
for p in sorted(glob.glob('**/*.html', recursive=True)):
    s = open(p, encoding='utf-8').read()
    if 'mn-mob-svc' not in s or p.startswith('admin/'): continue
    pages += 1; head = s[s.index('<header'):s.index('</header>')]
    L = re.findall(r'<a (class="mn-svc" )?href="[^"]*uslugi/([\w-]+)\.html">((?:(?!</a>).)*?)<em>([^<]*)</em></a>', head, re.S)
    if sum(bool(x[0]) for x in L) != 6 or sum(not x[0] for x in L) != 12: bad.append(f'{p}: пунктов с ценой {len(L)}, ждали 6 + 12')
    for d, u, _, t in L:
        n += 1
        if norm(t) != menu_price(u): bad.append(f'{p}: {"компьютер" if d else "телефон"}, {u}: {norm(t)}, нужно {menu_price(u)}')
print(f'страниц с меню: {pages}, цен проверено: {n}, ошибок: {len(bad)}'); [print('  ', b) for b in bad]; sys.exit(bool(bad))
