#!/usr/bin/env python3
"""Собирает страницы объектов /obekty/<id>/index.html ТЕМ ЖЕ кодом, что и админка (objPageHtml из admin/index.html),
чтобы результат не отличался. Запуск из корня сайта: python3 tools/build_objects.py"""
import json, re, os, subprocess, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
adm = open('admin/index.html', encoding='utf-8').read()
js = adm[adm.index('function escA('):adm.index('function objPagesJob(')]
s = open('assets/data.js', encoding='utf-8').read()
projects = [p for p in json.loads(s[s.index('{'):s.rindex('}') + 1]).get('projects', []) if p.get('id') and re.fullmatch(r'[a-z0-9-]+', p['id'])]
tpl = open('obekt.html', encoding='utf-8').read()
run = js + '\nconst I=JSON.parse(require("fs").readFileSync(0,"utf8"));process.stdout.write(JSON.stringify(I.P.map(p=>objPageHtml(I.T,p))));'
out = json.loads(subprocess.run(['node', '-e', run], input=json.dumps({'P': projects, 'T': tpl}), capture_output=True, text=True, check=True).stdout)
for p, h in zip(projects, out):
    os.makedirs(f'obekty/{p["id"]}', exist_ok=True)
    open(f'obekty/{p["id"]}/index.html', 'w', encoding='utf-8').write(h)
sm = open('sitemap.xml', encoding='utf-8').read()
sm = re.sub(r'\s*<url><loc>https://domilia\.ru/obekty/[^<]*</loc>.*?</url>', '', sm, flags=re.S)
d = datetime.date.today().isoformat()
add = '\n'.join(f'<url><loc>https://domilia.ru/obekty/{p["id"]}/</loc><lastmod>{d}</lastmod></url>' for p in projects if not p.get('demo'))
if add: sm = sm.replace('</urlset>', add + '\n</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('страниц объектов:', len(projects))
subprocess.run(['python3', os.path.join(ROOT, 'tools', 'build_landing.py')])
