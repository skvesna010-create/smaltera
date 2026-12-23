#!/usr/bin/env python3
"""Ставит в sitemap.xml дату только тем страницам, текст которых отличается от main (общие блоки не в счёт).
Запуск из корня сайта перед коммитом: python3 tools/seo_sitemap.py"""
import datetime, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo_pages import REPL
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = 'origin/main'; day = datetime.date.today().isoformat()
def body(t):
    """Заголовок и текст без общих для сайта блоков: их правка датой страницы не считается."""
    for a, b in REPL['*']: t = t.replace(a, b)
    t = re.sub(r'<p class="dchips">.*?</p>', '', t, flags=re.S)
    m = re.search(r'<title>(.*?)</title>.*?<main[^>]*>(.*?)</main>', t, re.S)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', m[1] + m[2])) if m else t
sm = open('sitemap.xml', encoding='utf-8').read(); old = subprocess.run(['git', 'show', f'{BASE}:sitemap.xml'], capture_output=True, text=True).stdout; n = 0
for loc in re.findall(r'<loc>https://domilia\.ru/([^<]*)</loc>', sm):
    p = loc + 'index.html' if loc == '' or loc.endswith('/') else loc
    was = subprocess.run(['git', 'show', f'{BASE}:{p}'], capture_output=True, text=True).stdout
    new = body(open(p, encoding='utf-8').read()) != body(was)
    prev = re.search(rf'<loc>https://domilia\.ru/{re.escape(loc)}</loc>\s*<lastmod>([^<]*)', old)
    d = day if new or not prev else prev[1]; n += new
    sm = re.sub(rf'(<loc>https://domilia\.ru/{re.escape(loc)}</loc>\s*<lastmod>)[^<]*', lambda m: m[1] + d, sm)
open('sitemap.xml', 'w', encoding='utf-8').write(sm); print('страниц с новой датой:', n)
