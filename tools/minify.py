#!/usr/bin/env python3
"""Сжимает CSS и JS сайта в *.min.* (исходники остаются для правки) и переключает страницы на сжатые файлы.
Запуск из корня сайта после правки любого CSS/JS: python3 tools/minify.py"""
import os, re, glob, subprocess, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
ESB = '/opt/npm-tools/node_modules/.bin/esbuild'
SRC = ['assets/header.css', 'assets/home.css', 'assets/nav.css', 'assets/pages.css', 'assets/pf.css', 'assets/site.css',
       'blog/blog.css', 'uslugi/uslugi.css', 'assets/prays.css', 'assets/home.js', 'assets/nav.js', 'assets/pages.js', 'assets/raschet.js', 'assets/prays.js']
ver = {}
for f in SRC:
    out = re.sub(r'\.(css|js)$', r'.min.\1', f)
    subprocess.run([ESB, f, '--minify-whitespace', '--minify-syntax', '--log-level=warning', '--charset=utf8', f'--outfile={out}'], check=True)
    ver[f] = hashlib.md5(open(out, 'rb').read()).hexdigest()[:6]
    print(f'{f}: {os.path.getsize(f)} → {os.path.getsize(out)}')
n = 0
for p in glob.glob('**/*.html', recursive=True):
    if p.startswith(('admin/', 'app/')): continue
    s = open(p, encoding='utf-8').read(); o = s
    for f in SRC:
        base, ext = f.rsplit('.', 1)
        s = re.sub(r'((?:href|src)="(?:[./]*/)?)' + re.escape(base) + r'(?:\.min)?\.' + ext + r'(?:\?[^"]*)?"', lambda m: f'{m.group(1)}{base}.min.{ext}?v={ver[f]}"', s)
    if p.startswith('uslugi/'): s = re.sub(r'href="uslugi(?:\.min)?\.css(?:\?[^"]*)?"', f'href="uslugi.min.css?v={ver["uslugi/uslugi.css"]}"', s)
    if s != o: open(p, 'w', encoding='utf-8').write(s); n += 1
print('страниц обновлено:', n)
