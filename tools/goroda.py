# -*- coding: utf-8 -*-
"""Страницы городов-спутников: Верхняя Пышма и Берёзовский. Шапка, подвал и подключения берутся со страницы района,
ставки и суммы считаются из калькулятора. Запуск: python3 tools/goroda.py"""
import json, re, os
from rajony import nb, url, a_, rate, card, cards, cap, cosm, key, newb, cv, work, bath, mat, rub, ot, term_text
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
_nb = nb
def nb(t): return _nb(t).replace('₽/м', '₽/\u2060м')
TPL = open('remont-kvartir-chkalovskij.html', encoding='utf-8').read()
T = {'turnkey': ('Под ключ', 'remont-pod-klyuch', key, 'cap'), 'newb': ('Новостройка с нуля', 'remont-v-novostrojke', newb, 'newb'), 'capital': ('Капитальный', 'kapitalnyj-remont', cap, 'capital'), 'cosm': ('Косметический', 'kosmeticheskij-remont', cosm, 'cosm')}
SIZES = [('1k', '1-комн.', 38), ('2k', '2-комн.', 56), ('3k', '3-комн.', 75)]
def table(ks):
    h = ''.join(f'<th><a href="uslugi/{T[k][1]}.html">{T[k][0]}</a></th>' for k in ks)
    r = ''.join(f'<tr><td><b>{n}, {a} м²</b></td>' + ''.join(f'<td><a href="{url(k, None, l, a).replace("&amp;h=None", "")}">{nb(rub(T[k][2](a)))}</a></td>' for k in ks) + '</tr>' for l, n, a in SIZES)
    return f'<div class="tw"><table class="ptbl mx"><tr><th>Квартира</th>{h}</tr>{r}<tr><td>За м² работ</td>' + ''.join(f'<td>{nb(ot(cv(T[k][3])))}</td>' for k in ks) + '</tr></table></div>'
wb = work('wbox', 56); b4 = bath(4)
C = [dict(
  slug='verhnyaya-pyshma', name='Верхняя Пышма', loc='в Верхней Пышме', gen='Верхней Пышмы',
  title='Ремонт квартир в Верхней Пышме под ключ, цены | Домилия',
  desc=f'Ремонт квартир в Верхней Пышме: новостройки от {rate("newb")[3:]}, под ключ от {rate("cap")[3:]} за работы. Без доплаты за выезд, бесплатный замер, гарантия 3 года.',
  lead=f'Ремонт новостройки без отделки — {rate("newb")}, под ключ вместе с санузлом — {rate("cap")} за работы. Цены те же, что в Екатеринбурге: доплаты за выезд нет, замер бесплатный.',
  ks=('newb', 'turnkey', 'capital'),
  san=f'«Новостройка» — без санузла под ключ: он считается отдельно, {ot(cv("bathCap"))} за работы. В «Под ключ» и «Капитальный» санузел уже включён.',
  ex=('Двушка 56 м² в новостройке: сколько стоит с санузлом 4 м²', '<p>Сумма зависит от того, в каком виде застройщик передал квартиру.</p>'
    + cards(card('White box', wb + b4, f'{ot(wb)} за чистовые работы + {rub(b4)} за санузел', url('wbox', 'wb', '2k', 56, 4), 'Рассчитать white box'),
            card('Без отделки', newb(56) + b4, f'{ot(newb(56))} за работы + {rub(b4)} за санузел', url('newb', 'new', '2k', 56, 4), 'Рассчитать без отделки'))
    + '<p>Материалы, доставка и подъём оплачиваются отдельно. Точную сумму закрепим в договоре после замера.</p>'),
  more='<p>Посмотрите подробные расчёты для новостроек: <a href="obekty/remont-kvartiry-42-m2-v-novostrojke/#smeta">смета на 42 м²</a> и <a href="obekty/remont-dvuhkomnatnoj-kvartiry-58-m2-v-novostrojke/#smeta">смета на 58 м²</a>.</p>',
  tips_h='С чего начать ремонт новостройки в Верхней Пышме',
  tips=[('Проверить квартиру до подписания акта', 'Стены, стяжку и окна лучше осмотреть до приёмки. Дефекты записывают в акт, и застройщик исправляет их за свой счёт.'),
        ('Понять, что уже сделано', 'В white box могут быть готовы штукатурка, стяжка и часть разводки. На замере проверим основание и не будем считать эти работы второй раз.'),
        ('Согласовать работы с управляющей компанией', 'Уточним время шумных работ, порядок вывоза мусора и подъёма материалов на этаж.'),
        ('Следить за ремонтом на расстоянии', 'Если вы живёте в Екатеринбурге или другом городе, прораб каждую неделю присылает фото и видео с объекта.')],
  faq=[('Берёте доплату за выезд в Верхнюю Пышму?', 'Нет. Ставки за работы такие же, как в Екатеринбурге, выезд бригады отдельно не оплачивается.'),
       ('Замер в Верхней Пышме бесплатный?', 'Да. Инженер приедет, обмерит квартиру и составит смету. Это ни к чему вас не обязывает.'),
       ('Сколько стоит ремонт однушки в новостройке?', f'Для 38 м² без отделки — {ot(newb(38))} за работы без санузла или {ot(key(38))} под ключ, где санузел уже включён. Материалы отдельно.'),
       ('Ремонтируете вторичное жильё в Верхней Пышме?', f'Да. Капитальный ремонт с заменой проводки и труб — {rate("capital")} за работы, косметический — {rate("cosm")} без санузла.')]),
 dict(
  slug='berezovskij', name='Берёзовский', loc='в Берёзовском', gen='Берёзовского',
  title='Ремонт квартир в Берёзовском, Свердловская область | Домилия',
  desc=f'Ремонт квартир в Берёзовском: капитальный от {rate("capital")[3:]}, косметический от {rate("cosm")[3:]}, ванная от {rub(cv("bathCap"))}. Выезд и замер бесплатно, смета в договоре.',
  lead=f'Делаем капитальный ремонт вторички — {rate("capital")}, косметический — {rate("cosm")}, ванную под ключ — {ot(cv("bathCap"))} за работы. Выезд из Екатеринбурга и замер бесплатные, ставки не повышаем.',
  ks=('capital', 'cosm', 'turnkey'),
  san=f'«Косметический» — без ремонта санузла: он считается отдельно, {ot(cv("bathCap"))} за работы. В «Капитальный» и «Под ключ» санузел уже включён.',
  ex=('Двушка 45 м² во вторичке: обновить отделку или делать капитально', '<p>Выбор зависит от состояния проводки, труб и стен. Их проверим на замере.</p>'
    + cards(card('Косметический ремонт', cosm(45), 'если проводка, трубы и стены в порядке. Санузел не входит', url('cosm', 'old', '2k', 45), 'Обновить отделку'),
            card('Капитальный ремонт', cap(45), f'срок {term_text("capital", "2k", 45)}. Демонтаж, замена проводки и труб, выравнивание, отделка и санузел', url('capital', 'old', '2k', 45), 'Рассчитать капитальный'))
    + '<p>Материалы, доставка и подъём оплачиваются отдельно. Точную сумму закрепим в договоре после замера.</p>'),
  more='<p>Нужен только санузел? Посмотрите <a href="obekty/remont-sanuzla-pod-klyuch/#smeta">смету выполненного санузла 3,96 м²</a> в Екатеринбурге: работы стоили 242 000 ₽.</p>',
  tips_h='Что проверим в квартире до сметы',
  tips=[('Проводку и щиток', 'Посмотрим состояние кабеля и автоматов, посчитаем, хватит ли линий для плиты, стиральной машины и кондиционера.'),
        ('Трубы и стояки', 'Разводка внутри квартиры входит в капитальный ремонт. Замену общедомовых стояков согласуют с управляющей компанией отдельно.'),
        ('Стены и полы', 'Измерим отклонения по уровню. От них зависит, хватит ли подготовки под отделку или нужны штукатурка и стяжка.'),
        ('Санузел', 'Проверим, есть ли гидроизоляция, и обсудим, стоит ли объединять ванную с туалетом.')],
  faq=[('Вы приезжаете в Берёзовский или нужно ехать в офис?', 'Инженер приедет к вам. Замер и смета бесплатные, офис в Екатеринбурге посещать не обязательно.'),
       ('Цены в Берёзовском выше, чем в Екатеринбурге?', 'Нет, ставки одинаковые. За дорогу ничего не добавляем.'),
       ('Квартира в новостройке с предчистовой отделкой. Что останется сделать?', f'Чистовые работы: стены, полы, потолки, двери и установка розеток. Они стоят {ot(cv("cosm"))}/м² за работы, санузел под ключ считается отдельно. Сначала проверим, что подготовил застройщик.'),
       ('Можно отремонтировать только ванную?', f'Да. Ванная или санузел под ключ — {ot(cv("bathCap"))} за работы, срок от 3 недель.')]),
]
def page(c):
    f = f'remont-kvartir-{c["slug"]}.html'; u = f'https://domilia.ru/{f}'; h1 = f'Ремонт квартир {c["loc"]}'; o = [x for x in C if x is not c][0]
    strip = lambda t: re.sub(r'<[^>]+>', '', t)
    main = f'''<main class="wrap">
<div class="crumbs"><a href="./">Главная</a> / <a href="remont-kvartir-po-rajonam.html">Ремонт по районам</a> / {c["name"]}</div>
<section class="pg-hero"><div><h1>{h1}</h1><p class="lead">{nb(c["lead"])}</p><div class="row cityb"><a class="btn" href="kontakty.html" data-lead="Бесплатный замер {c["loc"]}">Вызвать замерщика</a><a class="btn ghost" href="./#calc=flat">Рассчитать стоимость</a></div></div></section>
<section class="blk" style="border:0;padding-top:0"><h2>Сколько стоит ремонт квартиры {c["loc"]}</h2><p class="sub">Указана стоимость работ. Материалы оплачиваются отдельно. Нажмите на сумму, чтобы открыть расчёт.</p>{table(c["ks"])}<p class="fine">{nb(c["san"])} <a href="ceny.html">Все цены</a></p></section>
<section class="blk"><h2>{c["ex"][0]}</h2>{nb(c["ex"][1])}{nb(c["more"])}</section>
<section class="blk"><h2>{c["tips_h"]}</h2><div class="why">{"".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in c["tips"])}</div></section>
<div data-sm="portfolio" data-title="Наши работы в Екатеринбурге" data-text="Фото, сроки и стоимость работ. Нажмите на объект, чтобы посмотреть смету."{' data-first="remont-sanuzla-pod-klyuch"' if c["slug"] == "berezovskij" else ""}><h2>Наши работы в Екатеринбурге</h2><p><a href="obekty.html">Все объекты с фото и сметами</a></p></div>
<section class="blk"><h2>Что мы гарантируем</h2><div class="two">
<div class="box"><h3>Цена и сроки в договоре</h3><p>Смета по каждой позиции и график с датами этапов. Сумма не меняется без вашего письменного согласия.</p></div>
<div class="box"><h3>Гарантия 3 года</h3><p>На все работы с даты подписания акта. Оплата по этапам, только после приёмки. <a href="garantiya.html">Подробнее о гарантии</a></p></div></div></section>
<section class="blk faq"><h2>Вопросы о ремонте {c["loc"]}</h2>{"".join(f"<details{' open' if i == 0 else ''}><summary>{q}</summary><p>{nb(a)}</p></details>" for i, (q, a) in enumerate(c["faq"]))}</section>
<section class="cta"><h3>Вызовите замерщика {c["loc"]}</h3><p>Инженер приедет в удобное время, всё обмерит и составит смету. Замер и смета бесплатные.</p><div class="row"><a class="btn" href="kontakty.html" data-lead="Бесплатный замер {c["loc"]}">Вызвать замерщика</a><a class="btn ghost" href="tel:+79920014388">+7 (992) 001-43-88</a></div></section>
<section class="blk"><h2>Где ещё работаем</h2><div class="chips dchips"><a href="remont-kvartir-{o["slug"]}.html">{o["name"]}</a><a href="remont-kvartir-po-rajonam.html">Все районы Екатеринбурга</a></div></section>
</main>'''
    s = TPL[:TPL.index('<main')] + main + TPL[TPL.index('</main>') + 7:]
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S).group(1)); g = ld['@graph']
    g[0].update(name=h1, areaServed={'@type': 'City', 'name': c['name'], 'containedInPlace': {'@type': 'AdministrativeArea', 'name': 'Свердловская область'}}, description=c['desc'], url=u)
    g[1]['itemListElement'][2].update(name=c['name'], item=u)
    g[2]['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in c['faq']]
    s = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + json.dumps(ld, ensure_ascii=False) + m[2], s, count=1, flags=re.S)
    s = re.sub(r'<title>.*?</title>', f'<title>{c["title"]}</title>', s, count=1)
    for pat, v in ((r'(<meta name="description" content=")[^"]*', c['desc']), (r'(<meta property="og:description" content=")[^"]*', c['desc']), (r'(<meta property="og:title" content=")[^"]*', h1), (r'(<meta property="og:url" content=")[^"]*', u), (r'(<link rel="canonical" href=")[^"]*', u)):
        s, n = re.subn(pat, lambda m: m[1] + v, s, count=1); assert n, pat
    head, rest = s.split('<main', 1); assert 'Чкаловск' not in head, 'в голове остался район'
    s = s.replace('</head>', '<style>.cityb{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}</style></head>', 1)
    open(f, 'w', encoding='utf-8').write(s); print(f, len(c['title']), len(c['desc']))
if __name__ == '__main__':
    for c in C: page(c)
