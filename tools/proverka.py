"""Страница «Проверить смету на ремонт» (proverka-smety.html). Вопросы — tools/proverka.json, цены — из прайса (tools/prays.json).
Шапка, подвал и стили берутся с garantiya.html, поэтому меню и версии файлов совпадают с остальным сайтом. Скрипт — assets/proverka.js."""
import html, json, os, re
import prays
FILE = 'proverka-smety.html'
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'proverka.json'), encoding='utf-8'))
TITLE, DESC = 'Проверить смету на ремонт квартиры и ванной онлайн | Домилия', 'Отметьте, что есть в смете другой компании, и получите список вопросов подрядчику: демонтаж, гидроизоляция, материалы, приёмка. Бесплатно и без телефона.'
H1 = 'Проверить смету на ремонт'
e, ea = prays.e, prays.ea
def check():
    R = {r['key']: r for r in prays.ROWS}; ids = [i['id'] for i in D['items']]; bad = [x for x in ids if ids.count(x) > 1]
    for i in D['items']:
        bad += [f'{i["id"]}: в прайсе нет {k}' for k in i.get('p', []) if 'rate' not in R.get(k, {})]
        if i['g'] not in dict(D['groups']) or not i['q'].endswith('?'): bad.append(i['id'])
        if set(i.get('st', [])) - set(dict(D['states'])) or set(i.get('w', [])) - set(dict(D['works'])): bad.append(i['id'])
    if bad: raise SystemExit(f'proverka.json: {bad}')
def main():
    check(); R = {r['key']: r for r in prays.ROWS}
    P = {k: [R[k]['name'], prays.rub(R[k]['rate'] * 100).replace(' ', '\u00a0') + ' ' + prays.UNIT[R[k]['unit']]] for i in D['items'] for k in i.get('p', [])}
    data = json.dumps({**{k: D[k] for k in ('groups', 'items')}, 'price': P}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    opt = lambda name, L, kind, sel: ''.join(f'<label><input type="{kind}" name="{name}" value="{v}"{" checked" if v in sel else ""} autocomplete="off"><span>{t}</span></label>' for v, t in L)
    allq = ''.join(f'<details{" open" if n == 0 else ""}><summary>{t}</summary><ul>' + ''.join(f'<li><b>{e(i["n"])}.</b> {e(i["q"])}</li>' for i in D['items'] if i['g'] == g) + '</ul></details>' for n, (g, t) in enumerate(D['groups']))
    return (f'<main class="wrap">\n<div class="crumbs"><a href="./">Главная</a> / <a href="ceny.html">Цены</a> / Проверка сметы</div>\n'
      f'<section class="pg-hero"><div><h1>{H1}</h1><p class="lead">Отметьте, что написано в смете другой компании. Мы подберём вопросы, которые стоит задать до подписания договора. Телефон и сама смета не нужны.</p></div></section>\n'
      '<span id="kvartira"></span><span id="vannaya"></span><span id="sanuzel"></span>'
      '<section class="ck-s rr-block ym-hide-content" id="proverka" hidden><form id="ckF" novalidate>'
      '<div class="ck-p"><h2>Что ремонтируете</h2>'
      f'<fieldset><legend>Помещение</legend><div class="ck-o">{opt("t", D["types"], "radio", "")}</div></fieldset>'
      f'<fieldset><legend>Состояние сейчас</legend><div class="ck-o">{opt("s", D["states"], "radio", "")}</div></fieldset>'
      f'<fieldset id="ckW" hidden><legend>Какие работы нужны</legend><div class="ck-o">{opt("w", D["works"], "checkbox", [x[0] for x in D["works"]])}</div></fieldset>'
      f'<fieldset id="ckX" hidden><legend>Что будет в санузле</legend><div class="ck-o">{opt("x", D["fix"], "radio", "")}</div></fieldset>'
      '<p class="ck-h" id="ckH" role="status">Выберите помещение и его состояние — ниже появятся вопросы.</p></div>'
      '<div id="ckQ"></div>'
      '<div class="ck-go" id="ckGo" hidden><button type="button" class="btn" data-show>Показать, что уточнить</button><button type="button" class="ck-r" data-reset>Начать заново</button></div></form>'
      '<section class="ck-res" id="ckR" tabindex="-1" aria-labelledby="ckT" hidden></section>'
      f'<script type="application/json" id="ckD">{data}</script></section>\n'
      '<section class="blk faq ck-all" id="voprosy"><h2>Все вопросы к смете списком</h2><p class="sub">Можно распечатать страницу или прочитать вопросы на встрече с подрядчиком. Лишние для вашего ремонта пункты пропустите.</p>'
      f'{allq}<p style="margin-top:18px">Цены на отдельные работы есть в <a href="ceny.html#prays">нашем прайсе</a>, а пример полной сметы — в <a href="ceny.html#smety">расчётах для квартир 28, 42, 58 и 78 м²</a>.</p></section>\n'
      '<section class="blk"><h2>Что проверка показывает, а чего нет</h2><div class="two"><div class="box"><h3>Показывает</h3><ul><li>Какие работы вы нашли в смете</li><li>Что оплачивается отдельно</li><li>О чём спросить до подписания</li></ul></div>'
      '<div class="box"><h3>Не показывает</h3><ul><li>Дорогая смета или дешёвая: для этого нужны объёмы и условия</li><li>Обязательную доплату: пункта могло не быть, потому что работа не нужна</li><li>Юридическую оценку договора</li></ul></div></div>'
      '<p style="margin-top:16px">Ответы остаются в вашем браузере и никуда не отправляются.</p></section>\n'
      '<section class="cta"><h3>Нужен расчёт по вашей квартире</h3><p>Приедем на бесплатный замер и составим смету по позициям. Объёмы и цены будут видны до начала работ.</p><div class="row"><button type="button" class="btn" data-lead="Расчёт по моей квартире">Получить расчёт</button><a class="btn ghost" href="tel:+79920014388">+7 (992) 001-43-88</a></div></section>\n')
def build(warn):
    s = open('garantiya.html', encoding='utf-8').read(); a, b = s.index('<main'), s.index('</main>'); url = 'https://domilia.ru/' + FILE
    s = s[:a] + main() + s[b:]
    s = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', s, count=1)
    for rx, v in ((r'(<meta name="description" content=")[^"]*', DESC), (r'(<link rel="canonical" href=")[^"]*', url), (r'(<meta property="og:title" content=")[^"]*', TITLE.split(' | ')[0]), (r'(<meta property="og:description" content=")[^"]*', DESC)):
        s, n = re.subn(rx, lambda m: m[1] + ea(v), s, count=1)
        if n != 1: warn.append(f'{FILE}: нет {rx[:40]}')
    g = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate((('Главная', 'https://domilia.ru/'), ('Цены', 'https://domilia.ru/ceny.html'), ('Проверка сметы', url)))]}]}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(g, ensure_ascii=False) + '</script>', s, count=1, flags=re.S)
    s = re.sub(r'<link rel="stylesheet" href="assets/proverka[^>]*>\n?|<script src="assets/proverka[^>]*></script>\n?', '', s)
    old = open(FILE, encoding='utf-8').read() if os.path.exists(FILE) else ''
    v = lambda ext, tag: (re.search(tag, old) or [None])[0]
    s = s.replace('</head>', (v('css', r'<link rel="stylesheet" href="assets/proverka[^>]*>') or '<link rel="stylesheet" href="assets/proverka.css">') + '\n</head>', 1).replace('</body>', (v('js', r'<script src="assets/proverka[^>]*></script>') or '<script src="assets/proverka.js" defer></script>') + '\n</body>', 1)
    s = re.sub(r'\u00a0?(?<=\d) ₽', '\u00a0₽', s)
    if s != old: open(FILE, 'w', encoding='utf-8').write(s)
    sm = open('sitemap.xml', encoding='utf-8').read()
    if url not in sm:
        i = sm.index('<url><loc>https://domilia.ru/ceny.html</loc>') if '<url><loc>https://domilia.ru/ceny.html</loc>' in sm else sm.index('</urlset>')
        import datetime; open('sitemap.xml', 'w', encoding='utf-8').write(sm[:i] + f'<url><loc>{url}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n' + sm[i:])
