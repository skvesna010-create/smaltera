#!/usr/bin/env python3
"""Собирает SEO-страницы: ремонт по районам, санузел, туалет, статьи блога.
Запуск из корня сайта: python3 tools/build_seo.py
Тексты — tools/seo_content.py. Шапка и подвал берутся из готовых страниц-образцов.
После этого скрипта запустите tools/seo_apply.py (метатеги, блоки, ссылки в калькулятор, микроразметка), затем tools/minify.py."""
import json, os, re, html, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from seo_content import *
import office, rajony
from seo_pages import PRESET
rajony.merge(DISTRICTS)

SITE = 'https://domilia.ru/'
TODAY = '2026-12-11'
e = lambda t: html.escape(str(t), quote=False)
ea = lambda t: html.escape(str(t), quote=True)
rub = lambda n: f'{round(n):,}'.replace(',', ' ') + ' ₽'
nb = lambda s: s.replace(' ₽', '&nbsp;₽')
PHONE = '+7-992-001-43-88'
PROVIDER = {"@type": "HomeAndConstructionBusiness", "name": "Домилия", "url": SITE, "telephone": PHONE,
            "address": office.ADDRESS, "@id": SITE + "#org", "hasMap": office.GIS}

def sample(p):
    """Страница-образец. Её готовый расчёт (#calc=…) меняем обратно на #quiz: seo_apply.py поставит каждой странице свой."""
    h = open(p, encoding='utf-8').read(); k = PRESET.get(p)
    return h.replace('#' + ea(k) + '"', '#quiz"') if k else h

def head(h, title, desc, url, og_title, ld, og_type=None):
    h = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', h, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{ea(desc)}">', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{ea(og_title)}">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{ea(desc)}">', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', h)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False) + '</script>', h, count=1, flags=re.S)
    return h

def main_(h, body):
    return re.sub(r'<main class="wrap">.*?</main>', lambda m: '<main class="wrap">\n' + body + '\n</main>', h, count=1, flags=re.S)

def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

def faq_ld(faq):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in faq]}

def faq_html(title, faq):
    return f'<section class="blk faq"><h2>{e(title)}</h2>' + ''.join(
        f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(faq)) + '</section>'

def why_html(title, items):
    return f'<section class="blk"><h2>{e(title)}</h2><div class="why">' + ''.join(f'<div><b>{e(a)}</b><span>{b}</span></div>' for a, b in items) + '</div></section>'

def cta(pre=''):
    return (f'<section class="cta"><h3>Узнайте точную стоимость за минуту</h3><p>Выберите вид ремонта и площадь в калькуляторе или вызовите замерщика бесплатно. '
            f'Замер и смета ни к чему не обязывают.</p><div class="row"><a class="btn" href="{pre}./#quiz">Рассчитать стоимость</a>'
            f'<a class="btn ghost" href="tel:+79920014388">+7 (992) 001-43-88</a></div></section>')

GUAR = ('<section class="blk"><h2>Что мы гарантируем</h2><div class="two">\n'
        '<div class="box"><h3>Цена и сроки в договоре</h3><p>Смета по каждой позиции и график с датами этапов. Сумма не меняется без вашего письменного согласия.</p></div>\n'
        '<div class="box"><h3>Гарантия 3 года</h3><p>На все работы с даты подписания акта. Оплата по этапам, только после приёмки. <a href="{p}garantiya.html">Подробнее о гарантии</a></p></div></div></section>')

written = []
def save(path, h):
    open(path, 'w', encoding='utf-8').write(h); written.append(path)

# ---------- районы ----------
tpl = sample('remont-studii.html')
FLATS = [('1-комн., 38 м²', 38), ('2-комн., 56 м²', 56), ('3-комн., 75 м²', 75)]
HUB = 'remont-kvartir-po-rajonam.html'

def price_table(focus):
    th = ''.join(f'<th><a href="{LINKS[k]}">{NAMES[k]}</a></th>' for k in focus)
    rows = ''.join('<tr><td><b>' + n + '</b></td>' + ''.join(f'<td>{nb(rub(max(P[k] * a, MIN[k])))}</td>' for k in focus) + '</tr>' for n, a in FLATS)
    per = '<tr><td>За м² работ</td>' + ''.join(f'<td>от {nb(rub(P[k]))}</td>' for k in focus) + '</tr>'
    return f'<div class="tw"><table class="ptbl mx"><tr><th>Квартира</th>{th}</tr>{rows}{per}</table></div>'

def others(cur):
    return ('<section class="blk"><h2>Ремонт в других районах</h2><div class="chips dchips">' +
            ''.join(f'<a href="remont-kvartir-{d["slug"]}.html">{e(d["short"])}</a>' for d in DISTRICTS if d['slug'] != cur) +
            f'<a href="{HUB}">Все районы</a></div></section>')

for d in DISTRICTS:
    url = f'{SITE}remont-kvartir-{d["slug"]}.html'
    h1 = f'Ремонт квартир {d["loc"]} Екатеринбурга'
    title = f'Ремонт квартир {d["loc"]} Екатеринбурга — цены на работы | Домилия'
    desc = (f'Ремонт квартир {d["loc"]} Екатеринбурга ({", ".join(m for m in d["micro"] if "(" not in m)[:80]}): '
            f'цены за работы от {rub(P[min(d["focus"], key=lambda k: P[k])])}/м², бесплатный замер, цена в договоре, гарантия 3 года.')
    desc = d.get('desc') or desc
    ld = [crumbs_ld([('Главная', SITE), ('Ремонт по районам', SITE + HUB), (d['name'], url)]), faq_ld(d['faq']),
          {"@type": "Service", "name": h1, "areaServed": {"@type": "AdministrativeArea", "name": d['name'] + ', Екатеринбург'}, "provider": PROVIDER}]
    body = (f'<div class="crumbs"><a href="./">Главная</a> / <a href="{HUB}">Ремонт по районам</a> / {e(d["name"])}</div>\n'
            f'<section class="pg-hero"><div><h1>{e(h1)}</h1><p class="lead">{d.get("lead_html") or e(d["lead"])}</p>'
            '<div class="chips dchips">' + ''.join(f'<span>{e(m)}</span>' for m in d['micro']) + '</div></div></section>\n'
            f'<section class="blk" style="border:0;padding-top:0"><h2>Сколько стоит ремонт квартиры {e(d["loc"])}</h2>'
            '<p class="sub">Стоимость работ для типичных квартир района. Материалы считаются отдельно. Точную сумму закрепим в договоре после бесплатного замера.</p>'
            + price_table(d['focus']) + '<p class="fine">Нажмите на вид ремонта, чтобы посмотреть состав работ. <a href="ceny.html">Все цены</a></p></section>\n'
            '<div data-sm="portfolio"></div>\n' + cta() + '\n'
            f'<section class="blk"><h2>Какие дома {e(d["loc"])}</h2><p>{e(d["stock"])}</p></section>\n'
            + why_html('Что учитываем при ремонте', d['tips']) + '\n' + GUAR.format(p='') + '\n'
            + faq_html(f'Вопросы о ремонте {d["loc"]}', d['faq']) + '\n' + others(d['slug']))
    h = head(tpl, title, desc, url, h1, ld)
    save(f'remont-kvartir-{d["slug"]}.html', main_(h, body))

# хаб
url = SITE + HUB
h1 = 'Ремонт квартир по районам Екатеринбурга'
desc = 'Ремонт квартир во всех районах Екатеринбурга: Академический, Верх-Исетский, Железнодорожный, Кировский, Ленинский, Октябрьский, Орджоникидзевский, Чкаловский. Бесплатный замер, цена в договоре.'
cards = ''.join(f'<a class="dcard" href="remont-kvartir-{d["slug"]}.html"><b>{e(d["name"])}</b><span>{e(", ".join(d["micro"]))}</span></a>' for d in DISTRICTS)
hubfaq = [('В какие районы вы выезжаете?', 'Во все районы Екатеринбурга, включая Кольцово. Замер и смета бесплатно.'),
          ('Цена зависит от района?', 'Нет. Цена зависит от площади, состояния квартиры и выбранной отделки. Район влияет только на то, какие дома в нём чаще встречаются.'),
          ('Как быстро приедет замерщик?', 'Обычно в течение 1–2 дней в удобное вам время, включая выходные.')]
ld = [crumbs_ld([('Главная', SITE), ('Ремонт по районам', url)]), faq_ld(hubfaq),
      {"@type": "Service", "name": h1, "areaServed": {"@type": "City", "name": "Екатеринбург"}, "provider": PROVIDER}]
body = (f'<div class="crumbs"><a href="./">Главная</a> / Ремонт по районам</div>\n'
        f'<section class="pg-hero"><div><h1>{h1}</h1><p class="lead">Делаем ремонт во всех районах города. У каждого района свой жилой фонд: где-то больше новостроек, где-то хрущёвок и сталинок. '
        'Выберите свой район, чтобы посмотреть, какие в нём дома и на что мы обращаем внимание при ремонте.</p></div></section>\n'
        f'<section class="blk" style="border:0;padding-top:0"><div class="dgrid">{cards}</div></section>\n'
        '<div data-sm="portfolio"></div>\n' + cta() + '\n' + GUAR.format(p='') + '\n' + faq_html('Вопросы о выезде и ценах', hubfaq))
save(HUB, main_(head(tpl, h1 + ' — цены на работы | Домилия', desc, url, h1, ld), body))

# ---------- евротрёшка ----------
url = SITE + 'remont-evrotreshki.html'
EF = ['new', 'key', 'cap', 'des']
th = ''.join(f'<th><a href="{LINKS[k]}">{NAMES[k]}</a></th>' for k in EF)
rows = ''.join('<tr><td><b>' + n + '</b></td>' + ''.join(f'<td>{nb(rub(max(P[k] * a, MIN[k])))}</td>' for k in EF) + '</tr>' for n, a in EVRO['flats'])
ld = [crumbs_ld([('Главная', SITE), ('Ремонт евротрёшки', url)]), faq_ld(EVRO['faq']),
      {"@type": "Service", "name": EVRO['h1'], "areaServed": {"@type": "City", "name": "Екатеринбург"}, "provider": PROVIDER}]
body = ('<div class="crumbs"><a href="./">Главная</a> / Ремонт евротрёшки</div>\n'
        f'<section class="pg-hero"><div><h1>{e(EVRO["h1"])}</h1><p class="lead">{e(EVRO["lead"])}</p></div></section>\n'
        '<section class="blk" style="border:0;padding-top:0"><h2>Сколько стоит ремонт евротрёшки</h2><p class="sub">Стоимость работ по площади. Материалы считаются отдельно. Точную сумму закрепим в договоре после бесплатного замера.</p>'
        f'<div class="tw"><table class="ptbl mx"><tr><th>Квартира</th>{th}</tr>{rows}</table></div><p class="fine">Нажмите на вид ремонта, чтобы посмотреть состав работ. <a href="ceny.html">Все цены</a></p></section>\n'
        '<div data-sm="portfolio"></div>\n' + cta() + '\n' + why_html('Что важно учесть', EVRO['tips']) + '\n' + GUAR.format(p='') + '\n' + faq_html('Вопросы о ремонте евротрёшки', EVRO['faq']))
save('remont-evrotreshki.html', main_(head(tpl, EVRO['title'], EVRO['desc'], url, EVRO['h1'], ld), body))

# ---------- санузел и туалет ----------
stpl = sample('uslugi/remont-vannoj.html')
hero_img = re.search(r'<div class="sv-img">.*?</div>', stpl, re.S).group(0)
# ячейка таблицы цен: текст или пара (значение, подпись мелким шрифтом под ним)
cell = lambda x: nb(e(x)) if isinstance(x, str) else f'{nb(e(x[0]))}<br><small>{e(x[1])}</small>'
for S in (SANUZEL, TUALET, *SERV):
    url = f'{SITE}uslugi/{S["slug"]}.html'
    if 'rows' in S:
        cells = ''.join(f'<div><small>{e(n)}</small><b>от {nb(rub(max(BATH_M2 * a, 149000)))}</b><span>около {a} м² · от 3 недель</span></div>' for n, a in S['rows'])
        price = (f'<section class="blk"><h2>Сколько стоит ремонт санузла под ключ</h2><p class="sub">Стоимость работ: {nb(rub(BATH_M2))} за м² пола, минимальный заказ 149&nbsp;000&nbsp;₽. Материалы считаются отдельно.</p>'
                 f'<div class="calc c4">{cells}</div><p class="fine">Цена ориентировочная. Точную сумму закрепим в договоре после бесплатного замера. '
                 '<a href="../ceny.html">Все цены</a> · <a href="remont-vannoj.html">Ремонт ванной</a> · <a href="remont-tualeta.html">Ремонт туалета</a></p></section>')
    else:
        thead = S.get('thead', ('Что делаем', 'Работы', 'Срок'))
        rows = ''.join('<tr><td><b>' + e(r[0]) + '</b></td>' + ''.join(f'<td>{cell(x)}</td>' for x in r[1:]) + '</tr>' for r in S['table'])
        links = ' · '.join(f'<a href="{u}">{t}</a>' for u, t in [('remont-vannoj.html', 'Ремонт ванной'), ('remont-sanuzla.html', 'Ремонт санузла'), ('remont-tualeta.html', 'Ремонт туалета'), ('remont-pod-klyuch.html', 'Ремонт под ключ')] if u != S['slug'] + '.html')
        price = (f'<section class="blk"><h2>{e(S.get("price_h2", "Сколько стоит ремонт туалета под ключ"))}</h2><p class="sub">{e(S.get("price_sub", "Стоимость работ. Материалы считаются отдельно: купите сами по нашему списку или поручите закупку нам."))}</p>'
                 '<div class="tw"><table class="ptbl"><tr>' + ''.join(f'<th>{e(x)}</th>' for x in thead) + f'</tr>{rows}</table></div>'
                 f'<p class="fine">Точную сумму закрепим в договоре после бесплатного замера. <a href="../ceny.html">Все цены</a> · {links}</p></section>')
    chips = ''.join(f'<span><b>{nb(a)}</b>{e(b)}</span>' for a, b in S['chips'])
    incl = ''.join(f'<div><h3>{e(t)}</h3><ul>' + ''.join(f'<li>{e(x)}</li>' for x in li) + '</ul></div>' for t, li in S['incl'])
    alt = S['h1']
    img = re.sub(r'alt="[^"]*"', f'alt="{ea(alt)}"', hero_img)
    HIMG = {'remont-vtorichki': '/img/stranicy/uslugi-index-j9krb.webp', 'remont-kuhni': '/img/stranicy/index-135o1.webp', 'remont-komnaty': '/img/stranicy/index-wgxpe.webp', 'remont-white-box': '/img/stranicy/uslugi-index-dgprn.webp'}
    if S['slug'] in HIMG: img = re.sub(r'src="[^"]*"', f'src="{HIMG[S["slug"]]}"', img)
    body = (f'<div class="crumbs"><a href="../">Главная</a> / <a href="./">Услуги</a> / {e(S["crumb"])}</div>\n'
            f'<section class="sv-hero">\n  <div>\n    <h1>{e(S["h1"])}</h1>\n    <p class="lead">{e(S["lead"])}</p>\n    <div class="chips">{chips}</div>\n'
            '    <div class="row"><a class="btn" href="../#quiz">Рассчитать стоимость</a><button type="button" class="btn ghost" data-lead="Бесплатный замер">Вызвать замерщика</button></div>\n  </div>\n'
            f'  {img}\n</section>\n'
            + price + ('\n<div data-sm="portfolio" data-service="remont-vannoj"' + (' data-first="remont-sanuzla-pod-klyuch"' if S is SANUZEL else '') + '></div>\n' if S in (SANUZEL, TUALET) else '\n<div data-sm="portfolio"></div>\n') + cta('../') + '\n'
            f'<section class="blk"><h2>Что входит в работы</h2><p class="sub">{e(S.get("incl_sub", "Перечень уточняем на замере. В смете будет каждая позиция с ценой."))}</p><div class="incl">{incl}</div></section>\n'
            + why_html('Что продумываем заранее', S['tips']) + '\n' + GUAR.format(p='../') + '\n'
            + faq_html('Частые вопросы', S['faq']))
    ld = [{"@type": "Service", "name": S['h1'], "areaServed": {"@type": "City", "name": "Екатеринбург"}, "provider": PROVIDER},
          crumbs_ld([('Главная', SITE), ('Услуги', SITE + 'uslugi/'), (S['crumb'], url)]), faq_ld(S['faq'])]
    save(f'uslugi/{S["slug"]}.html', main_(head(stpl, S['title'], S['desc'], url, S['h1'], ld), body))

# ---------- статьи ----------
btpl = sample('blog/remont-vannoj-oshibki.html')
more = re.search(r'<section class="more">.*?</section>', btpl, re.S).group(0)
bcta = re.search(r'<div class="cta">.*?</div></div>', btpl, re.S).group(0)
def block(t, v):
    if t == 'h2': return f'<h2>{e(v)}</h2>'
    if t == 'p': return f'<p>{v}</p>'
    if t == 'note': return f'<div class="note">{e(v)}</div>'
    if t == 'ul': return '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in v) + '</ul>'
    if t == 'table':
        hd, *rs = v
        return ('<div class="tw"><table class="ptbl"><tr>' + ''.join(f'<th>{e(x)}</th>' for x in hd) + '</tr>' +
                ''.join('<tr>' + ''.join(f'<td>{nb(e(x))}</td>' for x in r) + '</tr>' for r in rs) + '</table></div>')
for A in ARTICLES:
    url = f'{SITE}blog/{A["slug"]}.html'
    others_ = [x for x in ARTICLES if x is not A]
    cardsA = ''.join(f'<a class="card" href="{x["slug"]}.html"><span class="im"><img loading="lazy" src="{x["img"]}" alt="" onerror="this.style.opacity=0"></span>'
                     f'<span class="tx"><b>{e(x["h1"])}</b><span>{e(x["desc"])}</span><em>Читать {x["mins"]} минут</em></span></a>' for x in others_)
    first = re.findall(r'<a class="card".*?</a>', more, re.S)[0]
    m2 = re.sub(r'<div class="cards">.*</div>', lambda m: '<div class="cards">' + cardsA + first + '</div>', more, count=1, flags=re.S)
    body = (f'<div class="crumbs"><a href="../">Главная</a> / <a href="./">Блог</a></div>\n<article>\n<h1>{e(A["h1"])}</h1>\n<p class="lead">{e(A["lead"])}</p>\n'
            f'<p class="meta">Домилия · читать {A["mins"]} минут</p>\n<div class="cover"><img src="{A["img"]}" alt="{ea(A["h1"])}" onerror="this.style.opacity=0"></div>\n'
            + '\n'.join(block(t, v) for t, v in A['body']) + '\n' + bcta + '\n</article><div data-sm="portfolio"></div>\n' + m2)
    ld = [{"@type": "Article", "headline": A['h1'], "description": A['desc'], "inLanguage": "ru", "datePublished": TODAY, "dateModified": TODAY,
           "image": SITE.rstrip('/') + A['img'], "author": {"@type": "Organization", "name": "Домилия", "url": SITE},
           "publisher": {"@type": "Organization", "name": "Домилия", "url": SITE}, "mainEntityOfPage": url},
          crumbs_ld([('Главная', SITE), ('Блог', SITE + 'blog/'), (A['h1'], url)])]
    h = head(btpl, A['h1'] + ' — Домилия', A['desc'], url, A['h1'], ld)
    h = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{SITE.rstrip("/")}{A["img"]}">', h)
    save(f'blog/{A["slug"]}.html', main_(h, body))

# ---------- карточки статей в блоге ----------
bi = open('blog/index.html', encoding='utf-8').read()
for A in ARTICLES:
    if f'href="{A["slug"]}.html"' in bi: continue
    card = (f'<a class="card" href="{A["slug"]}.html"><span class="im"><img loading="lazy" src="{A["img"]}" alt="" onerror="this.style.opacity=0"></span>'
            f'<span class="tx"><b>{e(A["h1"])}</b><span>{e(A["desc"])}</span><em>Читать {A["mins"]} минут</em></span></a>')
    bi = bi.replace('<div class="cards" style="padding-bottom:60px">', '<div class="cards" style="padding-bottom:60px">' + card, 1)
open('blog/index.html', 'w', encoding='utf-8').write(bi)

# ---------- sitemap ----------
sm = open('sitemap.xml', encoding='utf-8').read()
for p in written:
    loc = SITE + p
    if f'<loc>{loc}</loc>' in sm:
        sm = re.sub(rf'(<loc>{re.escape(loc)}</loc><lastmod>)[^<]*', rf'\g<1>{TODAY}', sm); continue
    pr = '0.8' if p.startswith('uslugi/') else '0.7' if not p.startswith('blog/') else '0.6'
    sm = sm.replace('</urlset>', f'  <url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>{pr}</priority></url>\n</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('страниц:', len(written)); print('\n'.join(written))
