#!/usr/bin/env python3
"""SEO-правки поверх готовых страниц: метатеги, H1, блоки, ссылки в калькулятор, микроразметка, sitemap.
Запуск из корня сайта: python3 tools/seo_apply.py   (повторный запуск ничего не портит)
После tools/build_seo.py запускать обязательно: та собирает часть страниц заново. Затем — tools/minify.py.
Метатеги и тексты — tools/seo_pages.py. Блоки на страницах стоят между <!--seo:имя--> и <!--/seo:имя-->."""
import glob, html, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from seo_pages import META, REPL, BLOCKS, PRESET, LAYOUT_PAGES, OFFERS, MODIFIED, FEATURE, FEATURE_PHOTOS, LIST_TITLE, MENU, menu_price, FLAT_TERM, FAQ_TERM, CARD_TERM, CARD_FLAT, ROW_TERM, FAQ_KEY, ROW_NAME, term, term_cell, term_text
import goroda, office, otdelka, prays, proverka, rajony, uslugi43, vosem
SITE = 'https://domilia.ru/'
ea = lambda t: html.escape(t, quote=True)
e = lambda t: html.escape(t, quote=False)
rd = lambda p: open(p, encoding='utf-8').read()
PAGES = [p for p in sorted(glob.glob('*.html') + glob.glob('uslugi/*.html') + glob.glob('blog/*.html')) if p != 'obekt.html' and not p.startswith('zen_') and p != proverka.FILE]   # шаблон объектов трогаем только общими заменами; zen_*.html — файлы подтверждения Дзена, их не меняем
warn = []

def rep(p, s, old, new, done=None):
    """Замена; пробел в образце совпадает и с неразрывным. done — признак, что замена уже сделана."""
    sp = lambda t: t.replace('&nbsp;', ' ').replace('\u00a0', ' ')     # неразрывные пробелы не должны мешать увидеть, что замена уже сделана
    if sp(done or new) in sp(s): return s
    rx = re.compile(re.sub(r'(?:\\ )', '(?:\\\\s|\u00a0|&nbsp;)', re.escape(old.replace('&nbsp;', ' ').replace('\n', ' '))))
    if not rx.search(s): warn.append(f'{p}: не найдено «{old[:70]}»'); return s
    return rx.sub(lambda m: new, s)

def meta(s, title=None, desc=None, h1=None):
    if title:
        s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{e(title)}</title>', s, count=1, flags=re.S)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + ea(title.split(' | ')[0]), s, count=1)
    if desc:
        s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + ea(desc), s, count=1)
        s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + ea(desc), s, count=1)
    if h1: s = re.sub(r'(<h1[^>]*>).*?</h1>', lambda m: m[1] + e(h1) + '</h1>', s, count=1, flags=re.S)
    return s

def block(p, s, name, where, anchor, body):
    s = re.sub(rf'<!--seo:{name}-->.*?<!--/seo:{name}-->\n?', '', s, flags=re.S)
    if anchor not in s: warn.append(f'{p}: нет места для блока {name}'); return s
    # цена не должна рваться по строкам: неразрывные пробелы и запрет переноса после «/»
    body = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', '\u00a0', body).replace(' ₽', '\u00a0₽').replace('₽/м²', '₽/\u2060м²').replace(' м²', '\u00a0м²')
    b = f'<!--seo:{name}-->{body}<!--/seo:{name}-->\n'
    i = s.index(anchor)
    return s[:i] + b + s[i:] if where == 'before' else s[:i + len(anchor)] + '\n' + b + s[i + len(anchor):]

# ---------- суммы в таблицах ведут в калькулятор с тем же тарифом и площадью ----------
CID = {'kosmeticheskij-remont': 'cosm', 'remont-v-novostrojke': 'newb', 'remont-pod-klyuch': 'turnkey', 'kapitalnyj-remont': 'capital', 'dizajnerskij-remont': 'design'}
LAY = {'студия': 'st', '1-ком': '1k', '2-ком': '2k', '3-ком': '3k', 'евротр': 'e3'}
def lnk(p, cid, lay, area, txt):
    pre = '../' if '/' in p else './'
    q = f'calc={cid}' + (f'&amp;l={lay}' if lay else '') + f'&amp;a={area}'
    return f'<td><a href="{pre}#{q}">{txt}</a></td>'
NUM = re.compile(r'\d+(?:,\d+)?(?=\s*м²)')
def cells(p, s):
    def table(m):
        t = m[0]
        if '#calc=' in t: return t
        rows = re.findall(r'<tr[^>]*>.*?</tr>', t, re.S)
        td = lambda r: re.findall(r'<t[dh][^>]*>.*?</t[dh]>', r, re.S)
        tx = lambda c: html.unescape(re.sub(r'<[^>]+>', '', c)).strip()
        hd = [tx(c) for c in td(rows[0])]
        lay0 = LAYOUT_PAGES.get(p)
        NAME = {'новостройка': 'newb', 'новостройка с нуля': 'newb', 'под ключ': 'turnkey', 'капитальный': 'capital', 'дизайнерский': 'design', 'косметический': 'cosm'}
        out = t
        for r in rows[1:]:
            c = td(r); new = list(c); first = tx(c[0]).lower()
            if lay0 and NUM.search(hd[1] if len(hd) > 1 else ''):        # строки — вид ремонта, столбцы — площадь
                k = NAME.get(first)
                if not k: continue
                for i in range(1, len(c)):
                    a = NUM.search(hd[i]) if i < len(hd) else None
                    if a and '₽' in tx(c[i]): new[i] = lnk(p, k, lay0, a[0], re.sub(r'^<td[^>]*>|</td>$', '', c[i]))
            else:                                                       # строки — квартира, столбцы — вид ремонта
                a = NUM.search(first) or (NUM.search(tx(c[1])) if len(c) > 1 else None)
                if not a or '–' in first: continue
                lay = next((v for k, v in LAY.items() if first.startswith(k)), lay0 or '')
                for i in range(1, len(c)):
                    k = NAME.get(hd[i].lower()) if i < len(hd) else None
                    if k and re.fullmatch(r'[\d\s\u00a0]+₽', tx(c[i])): new[i] = lnk(p, k, lay, a[0], re.sub(r'^<td[^>]*>|</td>$', '', c[i]))
            if new != c:
                r2 = r
                for x, y in zip(c, new):
                    if x != y: r2 = r2.replace(x, y, 1)
                out = out.replace(r, r2, 1)
        return out
    return re.sub(r'<table class="ptbl[^"]*">.*?</table>', table, s, flags=re.S)

# ---------- сроки на страницах планировок: колонка таблицы и ответ о сроках из одного расчёта ----------
def terms(p, s):
    l, a = FLAT_TERM[p]; m = re.search(r'<table class="ptbl mx">.*?</table>', s, re.S); t = m[0]
    if '<th>Срок' in t:
        t = re.sub(r'<th>Срок[^<]*</th>', f'<th>Срок для {a}\u00a0м²</th>', t)
        for name, k in {'Косметический': 'cosm', 'Новостройка': 'newb', 'Под ключ': 'turnkey', 'Капитальный': 'capital', 'Дизайнерский': 'design'}.items():
            t, n = re.subn(rf'(<b>{name}</b>(?:(?!</tr>).)*<td>)[^<]*(</td></tr>)', lambda x: x[1] + term_cell(k, l, a) + x[2], t, flags=re.S)
            if n != 1: warn.append(f'{p}: срок «{name}» — строк {n}')
        s = s[:m.start()] + t + s[m.end():]
    q, ans = FAQ_TERM[p]
    s, n = re.subn(rf'(<summary>{re.escape(q)}</summary><p>).*?(</p>)', lambda x: x[1] + ans + x[2], s, flags=re.S)
    if n != 1: warn.append(f'{p}: ответ «{q}» — найдено {n}')
    return s

# ---------- сроки в ценовых карточках услуг и в таблицах цен на главной и в прайсе ----------
def price_terms(p, s):
    def sub(rx, f, s, what, need=1):
        s, n = re.subn(rx, f, s, flags=re.S)
        if n != need: warn.append(f'{p}: срок, {what} — найдено {n}')
        return s
    if p in CARD_TERM:
        k = CARD_TERM[p]
        for a, l in CARD_FLAT.items(): s = sub(rf'(<span>около {a}(?:\s|&nbsp;)м² · )[^<]*(</span>)', lambda m: m[1] + term_text(k, l, a) + m[2], s, f'карточка {a} м²')
        s = sub(r'<span><b>(?:от|около) \d+ недель</b>срок[^<]*</span>', lambda m: f'<span><b>{term_text(k, "1k", 38)}</b>срок, 1-комн. 38 м²</span>', s, 'плашка')
        if k == 'turnkey':
            q, old, new = FAQ_KEY; s = sub(rf'(<summary>{re.escape(q)}</summary><p>)(?:{re.escape(old)}|{re.escape(new)})', lambda m: m[1] + new, s, 'ответ')
    else:
        for u, k in ROW_TERM.items():       # строка таблицы цен: ссылка на услугу, срок — в последней ячейке
            s = sub(rf'(<tr[^>]*><td[^>]*>(?:<a href="uslugi/{u}\.html">|<b>{ROW_NAME[k]}</b><span>)(?:(?!</tr>).)*<td[^>]*>)[^<]*недел[^<]*(</td></tr>)', lambda m: m[1] + term_text(k, '2k', 56).replace(' недел', '\u00a0недел') + m[2], s, f'строка {u}')
        if p == 'index.html':               # «Сколько длится ремонт»: числа без слова «недель», единица — в заголовке таблицы
            for a, l in CARD_FLAT.items():
                for k in ('cosm', 'turnkey', 'capital'): s = sub(rf'(<span>{a} м²</span></td>(?:(?!</tr>).)*<td data-l="{ROW_NAME[k]}">)[^<]*(</td>)', lambda m: m[1] + ' '.join(map(str, term(k, l, a))) + m[2], s, f'{ROW_NAME[k]}, {a} м²')
    return s

# ---------- под таблицами цен: в каких тарифах санузел под ключ не входит ----------
def san(p, s):
    s = re.sub(r'<!--seo:san-->.*?<!--/seo:san-->', '', s, flags=re.S)
    if p in ('index.html', 'uslugi/remont-white-box.html', 'uslugi/remont-v-novostrojke.html', 'uslugi/kosmeticheskij-remont.html'): return s     # там условие уже написано рядом с ценой
    for m in re.finditer(r'<table class="ptbl[^"]*">.*?</table></div>', s, re.S):
        c = {html.unescape(re.sub(r'<small>.*?</small>|<[^>]+>', '', x)).strip().lower() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', m[0], re.S)}
        n = bool(c & {'новостройка', 'новостройка с нуля', 'новостройка без отделки'}); k = bool(c & {'косметический', 'косметический ремонт'}); w = any(x.startswith('white box') for x in c); key = bool(c & {'под ключ', 'ремонт под ключ'})
        if '₽' not in m[0] or not (n or k) or 'Санузел</b></td><td>' in m[0] or '>Санузел</td>' in m[0]: continue
        names = [x for x, y in (('«Новостройка»', n), ('«Косметический»', k), ('White box', w)) if y]
        t = (', '.join(names[:-1]) + ' и ' + names[-1] if len(names) > 1 else names[0]) + ' — без санузла под ключ: он считается отдельно, от 149\u00a0000\u00a0₽ за работы.' + (' В «Под ключ» санузел уже включён.' if key else '')
        s = s[:m.end()] + '<!--seo:san--><p class="fine">' + t + '</p><!--/seo:san-->' + s[m.end():]
        break
    return s

# ---------- ссылки на объекты прямо в HTML ----------
d = rd('assets/data.js'); SM = json.loads(d[d.index('{'):d.rindex('}') + 1])
vosem.merge(uslugi43.BLOCKS, BLOCKS)       # выбор, примеры и вход в проверку сметы на основных страницах
BLOCKS['ceny.html'] = BLOCKS.get('ceny.html', []) + prays.build(SM['projects'])      # прайс по видам работ: tools/prays.json
EST = [x for x in SM['projects'] if x.get('estimate') and not x.get('demo') and x.get('photos') and x.get('price') and x.get('smeta')]   # предварительные расчёты: своя страница, но не «готовые объекты»
PROJ = [x for x in SM['projects'] if not x.get('demo') and not x.get('estimate') and x.get('service') != 'dizajn-proekt' and x.get('photos')]
ar = lambda x: str(x['area']).replace('.', ',')
def kop(v):
    """Сумма в целых копейках: «263 363,60 ₽» → 26336360, 22645.1 → 2264510 (как kop() в assets/pages.js)."""
    if isinstance(v, (int, float)): return round(v * 100)
    t = re.sub(r'[^\d.,]', '', str(v or '')).strip('.,'); m = re.search(r'[.,](\d{1,2})$', t)
    return int(re.sub(r'\D', '', t[:m.start()] if m else t) or 0) * 100 + (int(m[1].ljust(2, '0')) if m else 0)
def facts(x, pr='работы '):
    """Площадь, срок и цена объекта; чего нет в данных, то пропускаем."""
    return [t for t in (x.get('area') and ar(x) + ' м²', x.get('days') and days(x['days']), x.get('price') and pr + x['price']) if t]
def days(n): return f'{n} ' + ('день' if n % 10 == 1 and n % 100 != 11 else 'дня' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'дней')
def rank(x, sv='', fst=''): return 0 if x['id'] == fst else 1 if sv and x['service'] == sv else 2 if x['service'] != 'remont-vannoj' and (x.get('area') or 0) >= 20 else 3
for x in PROJ + EST:      # итог сметы обязан сходиться со стоимостью объекта; сами цифры не правим
    t = sum(kop(r[1]) for r in x.get('smeta', [])); pr = kop(x.get('price'))
    if t and t != pr: warn.append(f"{x['id']}: строки сметы дают {t / 100}, в карточке {pr / 100}")
# большая карточка: первая целая квартира со сметой. Все цифры — из data.js
BIG = next((x for x in PROJ if rank(x) == 2 and x.get('smeta') and x.get('price') and x.get('days') and x.get('year')), None)
BIG_AT = {'index.html': ('before', '<div class="obj-grid" id="objGrid">'), 'uslugi/remont-pod-klyuch.html': ('before', '<div data-sm="portfolio"')}
# на большой карточке — общий вид комнаты, а не ванная; фото того же объекта, порядок фото в админке не меняем
COVER = ('klyu-zlj44', 'Кухня-гостиная после ремонта в ЖК «Клубный дом на Октябрьской», Екатеринбург')
def big(p):
    x, home = BIG, p == 'index.html'; pre = '/' if home else '../'; n = len(x['smeta']); u = f'{pre}obekty/{x["id"]}/'; ph = next((q for q in x['photos'] if COVER[0] in q['src']), None); alt = COVER[1] if ph else ''; ph = ph or x['photos'][0]; f = lambda k, v: f'<span data-f="{k}">{e(str(v))}</span>'
    b1, b2 = ('btn btn-main', 'btn btn-line') if home else ('btn', 'btn ghost')
    c = (f'<div class="fobj" data-fobj="{x["id"]}"><a class="fobj-im" href="{u}" tabindex="-1" aria-hidden="true"><img src="/{ph["src"].lstrip("/")}" alt="{ea(alt or ph.get("alt") or x["title"])}" loading="lazy"></a>'
         f'<div class="fobj-t"><small>{e(x["type"])} · Екатеринбург, {e(x["district"])}</small><h3><a href="{u}" data-f="title">{e(x["title"].strip())}</a></h3>'
         f'<p class="fobj-m">{f("area", ar(x) + " м²")}{f("days", days(x["days"]))}{f("year", str(x["year"]) + " год")}</p>'
         f'<p class="fobj-p"><b data-f="price">{e(x["price"])}</b> за работы. Материалы отдельно.</p>'
         f'<div class="fobj-b"><a class="{b1}" href="{u}#smeta" data-f="smeta">Посмотреть смету из {n} {"раздела" if n % 10 == 1 and n % 100 != 11 else "разделов"}</a><a class="{b2}" href="{"" if home else pre}#calc=my&amp;t=flat">Рассчитать мою квартиру</a></div></div></div>')
    return c if home else '<section class="blk"><h2>Пример: сколько стоил ремонт целой квартиры</h2><p class="sub">Посмотрите, сколько стоили работы и сколько времени занял ремонт. В смете видно, за что платил заказчик.</p>' + c + '</section>'
EST_AT = {'uslugi/remont-v-novostrojke.html': '', 'remont-dvuhkomnatnoj-kvartiry.html': 'двухкомнатн', 'remont-trehkomnatnoj-kvartiry.html': 'трёхкомнатн', 'remont-studii.html': 'студи', 'remont-odnokomnatnoj-kvartiry.html': '42 м²'}   # страница → какие квартиры показать (часть названия; пусто — все)
def est(p): return [x for x in EST if EST_AT[p] in x['title'].lower().replace('\u00a0', ' ')] if p in EST_AT else []
def estimates(p):
    """Дополнительные карточки только для страницы услуги."""
    pre = '../' if '/' in p else ''; c = ''
    for x in est(p):
        u = f'{pre}obekty/{x["id"]}/'; ph = x['photos'][0]; n = sum(not r.startswith('#') for r in x.get('smetaFull', [])); price = f'<b data-f="price">{e(x["price"])}</b>'
        c += (f'<div class="fobj" data-fobj="{x["id"]}"><a class="fobj-im" href="{u}" tabindex="-1" aria-hidden="true"><img src="/{(ph.get("sm") or ph["src"]).lstrip("/")}" alt="{ea(ph.get("alt") or x["title"])}" loading="lazy"></a>'
              f'<div class="fobj-t"><small>{e(x["type"])}</small><h3><a href="{u}" data-f="title">{e(x["title"].strip())}</a></h3><p class="fobj-p">{price} за работы. Материалы отдельно.</p>'
              f'<div class="fobj-b"><a class="btn" href="{u}#smeta">Посмотреть смету' + (f': {n} позиц' + ('ия' if n % 10 == 1 and n % 100 != 11 else 'ии' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'ий') if n else '') + '</a></div></div></div>')
    return '<section class="blk"><h2>Сметы на ремонт квартир</h2>' + c + '</section>' + (otdelka.AFTER | {uslugi43.ODN: uslugi43.AFTER_ODN}).get(p, '')
def hero():
    """Первый экран главной: смета готовой квартиры и расчёт — до формы. Площадь и адрес — из карточки объекта, сумму здесь не повторяем."""
    return f'<p class="hero-links"><a href="/obekty/{BIG["id"]}/#smeta">Смета квартиры {ar(BIG)} м²</a><a class="hl-calc" href="#calc">Рассчитать свой ремонт</a></p>'
def shots(p, x, u):
    """Ещё несколько фото того же объекта под большой карточкой; подписи — ALT из data.js."""
    L = [next((q for q in x['photos'] if k in q['src']), None) for k in FEATURE_PHOTOS.get(p, ())]
    if None in L: warn.append(f'{p}: нет фото для блока объекта')
    return '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:-20px">' + ''.join(f'<a href="{u}"><img src="/{(q.get("sm") or q["src"]).lstrip("/")}" alt="{ea(q["alt"].strip())}" width="800" height="600" loading="lazy" style="display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:4px"></a>' for q in L if q) + '</div>' if L else ''
def feature(p):
    """Местный объект первым: фото и цифры из карточки, ссылка сразу на смету."""
    h2, _, oid, h3, text, btn, extra = FEATURE[p]; x = next(q for q in PROJ if q['id'] == oid); u = f'obekty/{oid}/'
    # общий план вместо детали; фото того же объекта, порядок фото в админке не меняем
    ph = next((q for q in x['photos'] if COVER[0] in q['src'] or 'remont-sanuzla-pod-klyuch-vurci' in q['src']), x['photos'][0]); alt = COVER[1] if COVER[0] in ph['src'] else (ph.get('alt') or x['title']).strip()
    v = dict(area=ar(x), days=days(x['days']), price=x['price'], trap=next((f'{n:,}'.replace(',', ' ') + ' ₽' for t, n in x['smeta'] if 'трап' in t), ''))
    return (f'<section class="blk"><h2>{h2}</h2><div class="fobj" style="margin-top:24px"><a class="fobj-im" href="{u}" tabindex="-1" aria-hidden="true"><img src="/{ph["src"].lstrip("/")}" alt="{ea(alt)}" loading="lazy"></a>'
            f'<div class="fobj-t"><h3><a href="{u}">{h3.format(**v)}</a></h3><p>{text.format(**v)}</p><div class="fobj-b"><a class="btn" href="{u}#smeta">{btn.format(**v)}</a></div>' + (f'<p>{extra}</p>' if extra else '') + '</div></div>' + shots(p, x, u) + '</section>')
def objs(p, s):
    pre = '../' if '/' in p else ''
    def f(m):
        if 'data-only="design"' in m[1]: return m[0]
        g = lambda k: (re.search(k + r'="([^"]*)"', m[1]) or [0, ''])[1]
        L = sorted((x for x in PROJ if not (BIG and p in BIG_AT and x is BIG) and not (p in FEATURE and x['id'] == FEATURE[p][2])), key=lambda x: rank(x, g('data-service'), g('data-first')))
        a = ''.join(f'<a href="{pre}obekty/{x["id"]}/">{e(", ".join([x["title"].strip()] + facts(x)))}</a>' for x in L)
        if p == 'obekty.html' and 'data-sm="projects"' in m[1] and g('data-filter'):
            a += ''.join(f'<a href="obekty/{x["id"]}/">{e(x["title"].strip())} · {e(x["price"])}</a>' for x in EST)
        at = re.sub(r' data-exclude="[^"]*"', '', m[1]) + (f' data-exclude="{BIG["id"]}"' if BIG and p in BIG_AT else '')
        h = ''
        if p in LIST_TITLE:
            at = re.sub(r' data-(?:title|text)="[^"]*"', '', at) + f' data-title="{ea(LIST_TITLE[p])}" data-text="Фото, сроки и стоимость работ. Нажмите на объект, чтобы посмотреть смету."' + (f' data-exclude="{FEATURE[p][2]}"' if p in FEATURE else ''); h = f'<h2>{LIST_TITLE[p]}</h2>'
        return f'<div{at}>{h}<p class="dchips">{a}</p></div>'
    return re.sub(r'<div([^>]*data-sm="(?:portfolio|projects)"[^>]*)>(?:<h2>[^<]*</h2>)?(?:<p class="dchips">.*?</p>)?</div>', f, s, flags=re.S)
def im_fit(ph):
    """Высокий снимок — целиком, фон из него же (см. .ob .im.fit в home.css)."""
    return f' fit" style="--bg:url(/{(ph.get("sm") or ph["src"]).lstrip("/")})' if ph.get('w') and ph['h'] / ph['w'] > 1.6 else ''
def home_objs(s):
    c = ''.join(f'<a class="ob" href="/obekty/{x["id"]}/"><span class="im{im_fit(x["photos"][0])}"><img src="/{(x["photos"][0].get("sm") or x["photos"][0]["src"]).lstrip("/")}" alt="{ea(x["photos"][0].get("alt") or x["title"])}" loading="lazy"><i class="ob-n">{len(x["photos"])} фото</i></span>'
                f'<small>{e(" · ".join(t for t in (x["type"], x.get("district")) if t))}</small><h3>{e(x["title"].strip())}</h3><span class="row"><span>{" · ".join(facts({**x, "price": ""}))}</span><b>{e(x.get("price") or "")}</b></span></a>' for x in sorted((x for x in PROJ if x is not BIG), key=rank)[:6])
    return re.sub(r'<div class="obj-grid" id="objGrid">.*?</div>', lambda m: f'<div class="obj-grid" id="objGrid">{c}</div>', s, count=1, flags=re.S)

# ---------- микроразметка ----------
ORG = SITE + '#org'
strip = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()
def walk(n, f):
    if isinstance(n, dict): f(n); [walk(v, f) for v in n.values()]
    elif isinstance(n, list): [walk(v, f) for v in n]
def ld(p, s):
    url = SITE + ('' if p == 'index.html' else p[:-10] if p.endswith('/index.html') else p)
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    if m: G = json.loads(m[1]); G = G['@graph'] if '@graph' in G else [G]
    else: G = []
    h1 = strip(re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)[1])
    desc = html.unescape(re.search(r'name="description" content="([^"]*)', s)[1])
    def org(n):
        if n.get('@type') == 'HomeAndConstructionBusiness':
            n['@id'] = ORG; n['address'] = dict(office.ADDRESS); n['hasMap'] = office.GIS
            # 9:00–21:00 — время звонков, поэтому часы у телефона, а не у офиса
            if any(n.pop(k, None) for k in ('openingHours', 'openingHoursSpecification')) or 'contactPoint' in n: n['contactPoint'] = json.loads(json.dumps(office.CONTACT))
            if str(n.get('image', '')).startswith('/'): n['image'] = SITE + n['image'][1:]
    walk(G, org)
    if p == 'index.html':
        o = next(x for x in G if x.get('@type') == 'HomeAndConstructionBusiness')
        o['description'] = 'Ремонт квартир в Екатеринбурге: в новостройках и вторичном жилье, под ключ, капитальный, дизайнерский и косметический, ванные и санузлы. Цена в договоре, гарантия 3 года.'
        o['logo'] = SITE + 'favicon-192.png'
        o['sameAs'] = list(dict.fromkeys((o.get('sameAs') or []) + ['https://vk.com/domilia_ru', 'https://2gis.ru/ekaterinburg/firm/70000001118789671']))
        if not any(x.get('@type') == 'WebSite' for x in G): G.append({'@type': 'WebSite', '@id': SITE + '#website', 'url': SITE, 'name': 'Домилия', 'inLanguage': 'ru-RU', 'publisher': {'@id': ORG}})
    for n in G:
        if n.get('@type') == 'Service':
            n['name'] = h1; n['description'] = desc; n['url'] = url
            if p in OFFERS: n['offers'] = {'@type': 'Offer', 'priceCurrency': 'RUB', 'priceSpecification': {'@type': 'UnitPriceSpecification', 'minPrice': OFFERS[p][0], 'priceCurrency': 'RUB', 'unitText': OFFERS[p][1]}}
        if n.get('@type') == 'Article':
            n['headline'] = h1; n['description'] = desc
            if p in MODIFIED: n['dateModified'] = MODIFIED[p]
    # хлебные крошки — ровно как на странице
    c = re.search(r'<div class="crumbs">(.*?)</div>', s, re.S)
    if c and p != 'index.html':
        base = SITE + (p.rsplit('/', 1)[0] + '/' if '/' in p else '')
        items = []
        for h, t in re.findall(r'<a href="([^"]*)">(.*?)</a>', c[1]):
            u = {'../': SITE, './': base}.get(h, SITE + h if '/' not in p else base + h); items.append((strip(t), u))
        last = strip(re.sub(r'<a .*?</a>', '', c[1], flags=re.S)).strip('/ ').strip()
        items.append((last or h1, url))
        if len(items) >= 2 and items[-1][1] == items[-2][1]: items.pop()
        G = [x for x in G if x.get('@type') != 'BreadcrumbList']
        G.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]})
    # FAQ — только видимые вопросы
    fq = re.findall(r'<details[^>]*><summary>((?:(?!</summary>).)*)</summary><p>(.*?)</p></details>', s[s.index('<main'):s.index('</main>')], re.S)
    if fq:
        G = [x for x in G if x.get('@type') != 'FAQPage']
        G.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in fq]})
    if p == 'uslugi/index.html': G = [x for x in G if x.get('@type') != 'ItemList']     # порядок в разметке — как у карточек на странице
    if p in ('uslugi/index.html', 'blog/index.html') and not any(x.get('@type') == 'ItemList' for x in G):
        seen = []
        for h in re.findall(r'<a class="card" href="([^"#]+\.html)"', s):
            if h not in seen: seen.append(h)
        G.append({'@type': 'ItemList', 'name': h1, 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': SITE + p.split('/')[0] + '/' + h.split('/')[-1]} for i, h in enumerate(seen)]})
    if not G: return s
    j = '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': G}, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    return s[:m.start()] + j + s[m.end():] if m else s.replace('</head>', j + '\n</head>', 1)

# ---------- подвал: адрес офиса и время звонков, одинаково на главной и внутренних страницах ----------
def foot(p, s):
    if '<h4>Контакты</h4>' not in s: return s
    pre = '/' if p in ('index.html', '404.html') else '../' if '/' in p else ''
    s, n = re.subn(r'(<h4>Контакты</h4><a [^>]*>[^<]*</a>)(?:<span>Екатеринбург</span><span>Ежедневно 9:00–21:00</span>|<span>Екатеринбург<br>ежедневно 9:00–21:00</span>|<a href="[^"]*#office">[^<]*</a><span>Звонки[^<]*</span>)',
                   lambda m: f'{m[1]}<a href="{pre}kontakty.html#office">{office.SHORT}</a><span>{office.CALLS}</span>', s)
    if n != 1: warn.append(f'{p}: подвал с контактами — найдено {n}')
    return s

# ---------- цены услуг в меню: одни и те же на всех страницах и в шаблоне объектов ----------
MENU_LINK = re.compile(r'(<a (?:class="mn-svc" )?href="[^"]*uslugi/([\w-]+)\.html">(?:(?!</a>).)*?<em>)([^<]*₽[^<]*)(</em></a>)', re.S)
def menu(p, s):
    i, j = s.find('<header'), s.find('</header>')
    if i < 0 or j < 0: return s
    def f(m):
        if m[2] not in MENU: warn.append(f'{p}: в меню нет цены для {m[2]}'); return m[0]
        new = menu_price(m[2]); return m[0] if strip(m[3]) == new else m[1] + new.replace(' ', '\u00a0') + m[4]     # отличие только в виде пробелов не трогаем
    return s[:i] + MENU_LINK.sub(f, s[i:j]) + s[j:]

# ---------- районные страницы: вступление, подпись к таблице, пример, ответы ----------
def district(p, s):
    r = rajony.PAGE[p]
    def put(rx, new, what):
        nonlocal s
        s, n = re.subn(rx, lambda m: m[1] + new + m[2], s, flags=re.S)
        if n != 1: warn.append(f'{p}: {what} — найдено {n}')
    put(r'(<p class="lead">).*?(</p>)', r['lead'], 'вступление')
    put(r'(<p class="sub">).*?(</p>)', rajony.SUB, 'подпись к таблице')
    for q, t in r['faq'].items(): put(rf'(<summary>{re.escape(ea(q))}</summary><p>).*?(</p>)', t, f'вопрос «{q}»')
    for q, t in r['tips'].items(): put(rf'(<div><b>{re.escape(q)}</b><span>).*?(</span></div>)', t, f'пункт «{q}»')
    if p in FEATURE: s = re.sub(r'<!--seo:obekt-->.*?<!--/seo:obekt-->\n?', '', s, flags=re.S)     # карточка объекта встанет обратно ниже, после примера
    if 'block' in r: s = block(p, s, 'primer', 'before', '</section>\n<div data-sm="portfolio"', r['block'])
    return meta(s, None, r['desc'], None)

goroda.build()     # страницы городов собираются заново из шаблона района и текущих ставок
changed = []
for p in PAGES:
    s = o = rd(p)
    if 'http-equiv="refresh"' in s: continue
    for old, new in REPL.get('*', []): s = s.replace(old, new)
    for r in REPL.get(p, []) + uslugi43.REPLS.get(p, []): s = rep(p, s, *r)
    if p in META: s = meta(s, *META[p])
    # длинные заголовки поисковик обрежет — убираем хвост про цены
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    if m and len(html.unescape(m[1])) > 70 and ' — цены на работы | ' in m[1]: s = meta(s, html.unescape(m[1]).replace(' — цены на работы | ', ' | '))
    for name, where, anchor, body in uslugi43.BLOCKS.get(p, []) + BLOCKS.get(p, []) + otdelka.BEFORE.get(p, []): s = block(p, s, name, where, anchor, body)
    if p in FLAT_TERM: s = terms(p, s)
    if p in otdelka.FAQ:
        q, t = otdelka.FAQ[p]; s, n = re.subn(rf'(<summary>{re.escape(ea(q))}</summary><p>).*?(</p>)', lambda m: m[1] + rajony.nb(t) + m[2], s, flags=re.S)
        if n != 1: warn.append(f'{p}: вопрос «{q}» — найдено {n}')
    if p in rajony.PAGE: s = district(p, s)
    if p in CARD_TERM or p in ('index.html', 'ceny.html'): s = price_terms(p, s)
    if p == 'kontakty.html': s = block(p, s, 'ofis', 'before', '<div class="box"><small>Где работаем</small>', office.CARD)
    s = foot(p, s); s = san(p, s); s = menu(p, s)
    if p in FEATURE: s = block(p, s, 'obekt', 'before', '<div data-sm="portfolio"', feature(p))
    if BIG and p == 'index.html': s = block(p, s, 'smeta', 'before', '<form class="f qf" data-lead="Форма на первом экране">', hero())
    if BIG and p in BIG_AT: s = block(p, s, 'kvartira', *BIG_AT[p], big(p))
    if p == 'obekty.html' or (p in EST_AT and not est(p)):
        s = re.sub(r'<!--seo:raschet-->.*?<!--/seo:raschet-->\n?', '', s, flags=re.S)
    if est(p): s = block(p, s, 'raschet', 'before', '<div data-sm="portfolio"', estimates(p))
    # index.html и лишние ./ во внутренних ссылках
    s = re.sub(r'href="((?:\.\./)*)(?:\./)?index\.html(#[^"]*)?"', lambda m: f'href="{m[1] or "./"}{m[2] or ""}"', s)
    s = s.replace('href=".././#', 'href="../#')
    if p in PRESET:
        q = ea(PRESET[p]); s = re.sub(r'href="((?:\.\.?/)*)#quiz"', lambda m: f'href="{m[1]}#{q}"', s)
    if p in uslugi43.HERO: s = uslugi43.faq(p, uslugi43.hero(p, s, warn), warn)
    if p == 'ceny.html': s = prays.assets(s)
    s = vosem.patch(s, p, warn)
    if p == uslugi43.USL: s = uslugi43.services(p, s, warn)
    s = cells(p, s); s = objs(p, s)
    if p == 'index.html': s = home_objs(s)
    if p not in ('404.html', 'spasibo.html', 'soglasie.html', 'privacy.html'): s = ld(p, s)
    if s != o: open(p, 'w', encoding='utf-8').write(s); changed.append(p)
was = rd(proverka.FILE) if os.path.exists(proverka.FILE) else ''; proverka.build(warn)       # страница целиком собирается из tools/proverka.json
if rd(proverka.FILE) != was: changed.append(proverka.FILE)
s = o = rd('obekt.html')
for old, new in REPL['*']: s = s.replace(old, new)
s = menu('obekt.html', foot('obekt.html', s))
if s != o: open('obekt.html', 'w', encoding='utf-8').write(s); changed.append('obekt.html — после этого запустите tools/build_objects.py')
print('изменено страниц:', len(changed)); [print('  ', x) for x in changed]
if warn: print('ВНИМАНИЕ:'); [print('  ', w) for w in warn]; sys.exit(1)
