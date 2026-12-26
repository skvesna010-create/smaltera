"""Прайс «Цены по видам работ» на ceny.html (#prays). Источник — tools/prays.json, расценки те же, что в построчных сметах из data.js.
Каждая позиция привязана к строкам смет: если ставка, единица или название в смете изменились, сборка остановится. Скрипт страницы — assets/prays.js."""
import html, json, os, re
from fractions import Fraction as F
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prays.json'), encoding='utf-8'))
ROWS, SECS, CMP = _D['rows'], _D['sections'], _D['compare']
UNIT = {'м²': 'за м²', 'пог. м': 'за пог. м', 'шт.': 'за шт.', 'компл.': 'за комплект', 'точка': 'за точку', 'изделие': 'за изделие', 'помещение': 'за помещение'}
WHOLE = {'шт.', 'компл.', 'точка', 'изделие', 'помещение'}      # дробными не бывают
e = lambda t: html.escape(t, quote=False)
ea = lambda t: html.escape(t, quote=True)
def rub(k):
    r, c = divmod(k, 100); return f'{r:,}'.replace(',', ' ') + (f',{c:02d}' if c else '') + ' ₽'
def kop(q, rate): return int(F(q.replace(',', '.')) * rate * 100 + F(1, 2))

def check(d, projects):
    """Ошибки источника: дубли ключей, пустые единицы, нечисловые цены, ссылки на примеры, которых нет или где другая ставка."""
    bad, P, seen = [], {p['id']: p for p in projects}, set(); ids = {s['id'] for s in d['sections']}
    for r in d['rows']:
        k = r.get('key', ''); ex = r.get('examples') or []
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', k): bad.append(f'{k or r.get("name")}: неверный ключ')
        if k in seen: bad.append(f'{k}: ключ повторяется')
        seen.add(k)
        if r.get('sec') not in ids: bad.append(f'{k}: нет раздела {r.get("sec")}')
        if not r.get('name', '').strip(): bad.append(f'{k}: нет названия')
        if r.get('unit') not in UNIT: bad.append(f'{k}: единица «{r.get("unit", "")}»')
        rate = r.get('rate')
        if r.get('ask'):
            if rate is not None: bad.append(f'{k}: ставка у позиции «уточняется»')
            rate = r.get('seen')        # ставка из примеров, названная в пояснении: сверяем её со сметами, но в расчёт не даём
            if rate and rub(rate * 100) not in r.get('note', ''): bad.append(f'{k}: в пояснении нет ставки {rate}')
        elif type(rate) is not int or rate <= 0: bad.append(f'{k}: цена «{rate}» — не целое число рублей')
        if not ex: bad.append(f'{k}: нет примера в смете')
        for pid, name in ex:
            row = next((x for x in lines(P[pid]) if x[0] == name), None) if pid in P else None
            if not row: bad.append(f'{k}: в {pid} нет строки «{name}»')
            elif rate is not None and int(row[3].replace(' ', '')) != rate: bad.append(f'{k}: в прайсе {rate}, в смете {pid} — {row[3]}')
            elif norm(row[1]) != norm(r.get('unit', '')): bad.append(f'{k}: единица в смете — {row[1]}')
    for c in d['compare']:
        x = [next((r for r in d['rows'] if r['key'] == k), {}) for s in 'ab' for k in c[s][0].split('+')]
        if not all(r.get('rate') for r in x) or len({r['unit'] for r in x}) != 1: bad.append(f'сравнение {c["id"]}: позиции не найдены или единицы разные')
    return bad
def norm(u): return {'точ': 'точка', 'изд': 'изделие', 'пом': 'помещение'}.get(u.strip().rstrip('.'), u.strip().rstrip('.'))
def lines(p): return [[y.strip() for y in x.split('|')] for x in p.get('smetaFull', []) if not x.startswith('#')]

def build(projects):
    bad = check(_D, projects)
    if bad: raise SystemExit('Прайс не собран:\n  ' + '\n  '.join(bad))
    P = {p['id']: p for p in projects}; R = {r['key']: r for r in ROWS}; n = sum('rate' in r for r in ROWS)
    def link(r):
        pid, name = r['examples'][0]; i = [x[0] for x in lines(P[pid])].index(name) + 1; a = str(P[pid]['area']).replace('.', ',')
        return f'<a href="obekty/{pid}/#smeta-{i}" aria-label="{ea("Пример в смете " + a + " м²: " + r["name"])}">Пример в смете {a} м²</a>'
    def row(r):
        note = f'<small>{e(r["note"])}</small>' if r.get('note') else ''
        d = (f' data-r="{r["rate"]}" data-u="{r["unit"]}"' if 'rate' in r else '') + (f' data-no="{ea(r["not"])}"' if 'not' in r else '')
        price = f'<td class="pr-c">{rub(r["rate"] * 100)}</td><td class="pr-u">{UNIT[r["unit"]]}</td>' if 'rate' in r else '<td class="pr-c pr-ask" colspan="2">По составу работ</td>'
        return f'<tr id="pr-{r["key"]}"{d} data-w="{ea(r["words"])}"><th scope="row">{e(r["name"])}{note}</th>{price}<td class="pr-x">{link(r)}</td></tr>'
    def sect(s, first):
        rows = [r for r in ROWS if r['sec'] == s['id']]
        return (f'<details class="pr-s" id="prays-{s["id"]}"{" open" if first else ""}><summary><h3>{e(s["name"])}</h3><span>{len(rows)}</span></summary><p>{e(s["text"])}</p>'
                '<table class="pr-t"><thead><tr><th scope="col">Работа</th><th scope="col">Цена работ</th><th scope="col">Единица</th><th scope="col">Состав и объём</th></tr></thead><tbody>'
                + ''.join(map(row, rows)) + '</tbody></table></details>')
    def cmp(c):
        ra, rb = ([R[k]['rate'] for k in c[s][0].split('+')] for s in 'ab'); x, y = kop(c['qty'], sum(ra)), kop(c['qty'], sum(rb)); u = R[c['a'][0].split('+')[0]]['unit']
        side = lambda k, r, v: f'<div><span>{e(c[k][1])}</span><b data-{k}="{sum(r)}">{rub(v)}</b><small>{" + ".join(rub(i * 100) for i in r)} {UNIT[u]}</small></div>'
        note = re.sub(r'\{([\w-]+)\}', lambda m: rub(R[m[1]]['rate'] * 100), c['note'])
        return (f'<div class="pr-k rr-block ym-hide-content" data-id="{c["id"]}" data-u="{u}"><h4>{e(c["name"])}</h4><p class="pr-q">{e(c["field"])}: <span>{c["qty"]}</span> {u}</p>'
                f'<div class="pr-v">{side("a", ra, x)}{side("b", rb, y)}</div><p class="pr-d" aria-live="polite">Разница — {rub(abs(x - y))}</p><p class="pr-o">{e(note)}</p></div>')
    main = ('<section class="blk pr" id="prays">'
            f'<h2>Цены по видам работ</h2><p class="sub">{n} расценок из наших построчных смет. Цены за работы без материалов. Это ориентир: объём и условия уточняем на бесплатном замере.</p>'
            '<div class="pr-f rr-block ym-hide-content" id="prF" hidden><label class="pr-i">Найти работу<input type="search" id="prQ" autocomplete="off" enterkeyhint="search" placeholder="Например, ёлочка или запил 45"></label>'
            '<label>Раздел<select id="prS" autocomplete="off"><option value="">Все разделы</option>' + ''.join(f'<option value="{s["id"]}">{e(s["name"])}</option>' for s in SECS) + '</select></label>'
            '<button type="button" id="prX">Сбросить</button><p id="prN" role="status"></p></div>'
            '<div class="pr-0" id="pr0" hidden><p><b>Такой работы в прайсе нет.</b> Попробуйте короче: «плитка», «душ», «розетка». Или спросите цену у нас.</p><button type="button" class="btn" data-lead="Цена на работу, которой нет в прайсе">Узнать цену</button></div>'
            + ''.join(sect(s, i == 0) for i, s in enumerate(SECS))
            + '<div class="pr-g"><h3>Как выбор меняет цену</h3><p class="sub">Два варианта на одном и том же объёме.</p><div class="pr-m">' + ''.join(map(cmp, CMP)) + '</div></div>'
            '<div class="pr-e"><h3>Как пользоваться прайсом</h3><ul><li>Отдельные строки не показывают цену всего ремонта. Для квартиры считайте по <a href="#pcCalc">тарифу</a> или откройте <a href="#smety">подробную смету</a>.</li>'
            '<li>К тарифу за м² эти цены не прибавляются: многие работы в него уже входят.</li><li>Цена одной работы не означает, что мы приедем только ради неё. Минимальный заказ указан в таблице тарифов.</li></ul></div></section>\n')
    jump = f'<a class="pr-j" href="#prays"><b>Цены по видам работ</b><span>Плитка, ламинат, электрика, сантехника — {n} расценок</span></a>'
    return [('praysj', 'before', '<div class="pc-wrap">', jump), ('prays', 'before', '<section class="blk"><h2>Как устроена оплата</h2>', main)]
def assets(s):
    """Стили и скрипт подключаются один раз; на сжатые файлы их переключает tools/minify.py."""
    if 'assets/prays.min.css' not in s and 'assets/prays.css' not in s: s = s.replace('</head>', '<link rel="stylesheet" href="assets/prays.css">\n</head>', 1)
    if 'assets/prays.min.js' not in s and 'assets/prays.js' not in s: s = s.replace('</body>', '<script src="assets/prays.js" defer></script>\n</body>', 1)
    return s
