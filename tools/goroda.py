# -*- coding: utf-8 -*-
"""Страницы городов-спутников: Верхняя Пышма и Берёзовский. Шапка, подвал и подключения берутся со страницы района,
ставки и суммы считаются из калькулятора. Запуск: python3 tools/goroda.py"""
import json, re, os
from rajony import nb, url, a_, rate, card, cards, cap, cosm, key, newb, cv, work, bath, mat, rub, ot, term_text
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
_nb = nb
def nb(t): return _nb(t).replace('₽/м', '₽/\u2060м')
TPL = open('remont-kvartir-chkalovskij.html', encoding='utf-8').read()
T = {'turnkey': ('Под ключ', 'remont-pod-klyuch', key, 'cap'), 'newb': ('Новостройка с нуля', 'remont-v-novostrojke', newb, 'newb'), 'capital': ('Капитальный', 'kapitalnyj-remont', cap, 'capital'), 'design': ('Дизайнерский', 'dizajnerskij-remont', lambda a: max(cv('design') * a, cv('min_design')), 'design'), 'cosm': ('Косметический', 'kosmeticheskij-remont', cosm, 'cosm')}
SIZES = [('1k', '1-комн.', 38), ('2k', '2-комн.', 56), ('3k', '3-комн.', 75)]
def table(ks):
    h = ''.join(f'<th><a href="uslugi/{T[k][1]}.html">{T[k][0]}</a></th>' for k in ks)
    r = ''.join(f'<tr><td><b>{n}, {a} м²</b></td>' + ''.join(f'<td><a href="{url(k, None, l, a).replace("&amp;h=None", "")}">{nb(rub(T[k][2](a)))}</a></td>' for k in ks) + '</tr>' for l, n, a in SIZES)
    return f'<div class="tw"><table class="ptbl mx"><tr><th>Квартира</th>{h}</tr>{r}<tr><td>За м² работ</td>' + ''.join(f'<td>{nb(ot(cv(T[k][3])))}</td>' for k in ks) + '</tr></table></div>'
import vosem, prays
from seo_pages import term_cell
IMG = {'remont-pod-klyuch': 'stranicy/uslugi-index-7l3iz', 'remont-v-novostrojke': 'stranicy/uslugi-index-dgprn', 'remont-white-box': 'obekty/kapitalnyj-remont-v-novostrojke-pod-klyu-zlj44', 'remont-vtorichki': 'stranicy/uslugi-index-j9krb-sm',
       'kapitalnyj-remont': 'stranicy/uslugi-index-j9krb', 'kosmeticheskij-remont': 'stranicy/uslugi-index-hletb', 'dizajnerskij-remont': 'stranicy/uslugi-index-bms4k', 'remont-vannoj': 'stranicy/uslugi-index-0vxrd',
       'remont-sanuzla': 'obekty/remont-sanuzla-pod-klyuch-6ivot-sm', 'remont-tualeta': '33529507', 'remont-kuhni': 'stranicy/index-135o1-sm', 'remont-komnaty': 'stranicy/index-wgxpe-sm'}
from seo_pages import menu_price
def svc(rows): return '<div class="cards">' + ''.join(f'<a class="card" href="uslugi/{k}.html"><span class="im"><img loading="lazy" src="/img/{IMG[k]}.webp" alt="{n}"></span><span class="tx"><b>{n}</b><span>{t}</span><em>{nb(menu_price(k))}</em></span></a>' for k, n, t in rows) + '</div>'
def plist(*k): return vosem.prices(*k).replace('../', '')
WK = {'bath': 'от 3 недель', 'toilet': 'от 2 недель', 'tbath': 'от 4 недель', 'kitchen': 'от 3 недель'}
TOI, BOTH = menu_price('remont-tualeta'), 'от 229 000 ₽'
def bathtbl(loc): return ('<div class="tw"><table class="ptbl"><tr><th>Помещение</th><th>Работы</th><th>Срок</th></tr>' + ''.join(f'<tr><td><a href="./#calc={c}{q}">{n}</a></td><td>{p}</td><td>{WK[c]}</td></tr>' for n, c, q, p in (
    ('Ванная или санузел до 3,7 м²', 'bath', '&amp;a=3.6', ot(bath(3.6) if bath(3.6) == cv('bathCap') else cv('bathCap'))), ('Санузел 4 м²', 'bath', '&amp;a=4', ot(bath(4))), ('Ванная 5 м²', 'bath', '&amp;a=5', ot(bath(5))),
    ('Отдельный туалет', 'toilet', '&amp;a=1.5', TOI), ('Ванная и туалет вместе', 'tbath', '', BOTH))) + '</table></div>')
def terms(ks): return '<div class="tw"><table class="ptbl mx"><tr><th>Квартира</th>' + ''.join(f'<th>{T[k][0]}</th>' for k in ks) + '</tr>' + ''.join(f'<tr><td><b>{n}, {a} м²</b></td>' + ''.join(f'<td>{term_cell(k, l, a)}</td>' for k in ks) + '</tr>' for l, n, a in [('st', 'Студия', 28)] + SIZES) + '</table></div>'
def box(h, t): return f'<div class="box"><h3>{h}</h3>{t}</div>'
def budget(t, a): w, m = T[t][2](a), mat('matStd', a); return f'работы {ot(w)}, материалы уровня «стандарт» — ориентировочно {ot(m)}, вместе {ot(w + m)}'
KIT, RCAP = max(cv('cap') * 10, 120000), max(cv('capital') * 15, 120000)
wb = work('wbox', 56); b4 = bath(4)
C = [dict(
  slug='verhnyaya-pyshma', name='Верхняя Пышма', loc='в Верхней Пышме', gen='Верхней Пышмы',
  title='Ремонт квартир в Верхней Пышме под ключ, цены | Домилия',
  desc=f'Ремонт квартир в Верхней Пышме: новостройки от {rate("newb")[3:]}, под ключ от {rate("cap")[3:]} за работы. Без доплаты за выезд, бесплатный замер, гарантия 3 года.',
  lead=f'Ремонтируем новостройки и вторичку, ванные, санузлы, кухни и отдельные комнаты. Новостройка без отделки — {rate("newb")}, под ключ с санузлом — {rate("cap")} за работы. Доплаты за выезд нет, замер бесплатный.',
  ks=('newb', 'turnkey', 'design', 'capital', 'cosm'),
  san='В «Дизайнерский» и «Капитальный» санузел тоже входит.',
  ex=('Двушка 56 м² в новостройке: сколько стоит с санузлом 4 м²', '<p>Сумма зависит от того, в каком виде застройщик передал квартиру.</p>'
    + cards(card('White box', wb + b4, f'{ot(wb)} за чистовые работы + {rub(b4)} за санузел', url('wbox', 'wb', '2k', 56, 4), 'Рассчитать white box'),
            card('Без отделки', newb(56) + b4, f'{ot(newb(56))} за работы + {rub(b4)} за санузел', url('newb', 'new', '2k', 56, 4), 'Рассчитать без отделки'))
    + '<p>Материалы, доставка и подъём оплачиваются отдельно. Точную сумму закрепим в договоре после замера.</p>'),
  svc1=[('remont-v-novostrojke', 'Ремонт новостройки', 'Стяжка, штукатурка, электрика и отделка с нуля'), ('remont-pod-klyuch', 'Ремонт под ключ', 'Вся квартира вместе с санузлом и уборкой'), ('remont-white-box', 'Ремонт после white box', 'Чистовая отделка по готовому основанию'),
        ('dizajnerskij-remont', 'Дизайнерский ремонт', 'По проекту, с авторским надзором'), ('kapitalnyj-remont', 'Капитальный ремонт', 'Вторичка с заменой проводки и труб'), ('kosmeticheskij-remont', 'Косметический ремонт', 'Стены, полы, потолки и двери')],
  svc2=[('remont-vannoj', 'Ванная под ключ', 'Ванна или душ с трапом, плитка, сантехника'), ('remont-sanuzla', 'Совмещённый санузел', 'Инсталляция, душевая, место под стиральную машину'), ('remont-tualeta', 'Отдельный туалет', 'Трубы, инсталляция, плитка'), ('remont-kuhni', 'Кухня', 'Выводы под технику, фартук, пол и стены'), ('remont-komnaty', 'Одна комната', 'Спальня, детская или гостиная')],
  san_h='Ремонт ванной и санузла в Верхней Пышме', san_t='Делаем ванную полностью: от демонтажа до установки сантехники. Можно заказать её отдельно, без ремонта всей квартиры.',
  san_b=(('Что входит', '<p>Демонтаж и вывоз мусора, разводка воды и канализации, электрика, гидроизоляция пола и стен, плитка, монтаж сантехники и мебели.</p><p>Если в новостройке санузел пустой, демонтаж не нужен. Это увидим на замере и учтём в смете.</p>'), ('Цены на отдельные работы', plist('stena-60x120', 'pol-60x60', 'installyaciya', 'podium', 'peregorodka', 'unitaz'))),
  rm_h='Кухня и отдельные комнаты', rm=(('Кухня', f'<p>Готовим выводы для мойки и посудомоечной машины, розетки под технику, делаем фартук, стены и пол. Кухня 10 м² — {ot(KIT)} за работы, срок от 3 недель.</p><p><a href="uslugi/remont-kuhni.html">Что входит в ремонт кухни</a></p>'), ('Комната', f'<p>Косметический ремонт комнаты — {ot(120000)}, это минимальный заказ. Капитальный ремонт комнаты 15 м² — {ot(RCAP)} за работы.</p><p><a href="uslugi/remont-komnaty.html">Варианты ремонта комнаты</a></p>')),
  tk=('newb', 'turnkey', 'capital'), term_t='Срок зависит от площади и состояния квартиры. Точный график по этапам запишем в договор.',
  bud=f'<p><b>Пример для двушки 56 м² под ключ:</b> {budget("turnkey", 56)}. Доставка и подъём материалов оплачиваются отдельно.</p><p>Материалы можно купить самим или поручить нам. Во втором случае закупаем по согласованному списку и отдаём чеки.</p>',
  how=[('Заявка', 'Оставьте телефон на сайте или позвоните. Спросим про квартиру и договоримся о времени.'), ('Замер в Верхней Пышме', 'Инженер приедет из Екатеринбурга, обмерит помещения и проверит основания. Это бесплатно.'), ('Смета и договор', 'Покажем цену каждой работы. После подписания сумма меняется только с вашего письменного согласия.'), ('Ремонт и приёмка', 'Прораб присылает фото каждую неделю. Платите за этап после того, как его приняли.')],
  more='<p>Посмотрите подробные расчёты для новостроек: <a href="obekty/remont-kvartiry-42-m2-v-novostrojke/#smeta">смета на 42 м²</a> и <a href="obekty/remont-dvuhkomnatnoj-kvartiry-58-m2-v-novostrojke/#smeta">смета на 58 м²</a>.</p>',
  tips_h='С чего начать ремонт новостройки в Верхней Пышме',
  tips=[('Проверить квартиру до подписания акта', 'Стены, стяжку и окна лучше осмотреть до приёмки. Дефекты записывают в акт, и застройщик исправляет их за свой счёт.'),
        ('Понять, что уже сделано', 'В white box могут быть готовы штукатурка, стяжка и часть разводки. На замере проверим основание и не будем считать эти работы второй раз.'),
        ('Согласовать работы с управляющей компанией', 'Уточним время шумных работ, порядок вывоза мусора и подъёма материалов на этаж.'),
        ('Следить за ремонтом на расстоянии', 'Если вы живёте в Екатеринбурге или другом городе, прораб каждую неделю присылает фото и видео с объекта.')],
  faq=[('Берёте доплату за выезд в Верхнюю Пышму?', 'Нет. Ставки за работы такие же, как в Екатеринбурге, выезд бригады отдельно не оплачивается.'),
       ('Замер в Верхней Пышме бесплатный?', 'Да. Инженер приедет, обмерит квартиру и составит смету. Это ни к чему вас не обязывает.'),
       ('Сколько стоит ремонт однушки в новостройке?', f'Для 38 м² без отделки — {ot(newb(38))} за работы без санузла или {ot(key(38))} под ключ, где санузел уже включён. Материалы отдельно.'),
       ('Ремонтируете вторичное жильё в Верхней Пышме?', f'Да. Капитальный ремонт с заменой проводки и труб — {rate("capital")} за работы, косметический — {rate("cosm")} без санузла.'),
       ('Сделаете только ванную или санузел?', f'Да. Ванная до 3,7 м² — {ot(cv("bathCap"))} за работы, отдельный туалет — {TOI}. Срок ванной — от 3 недель.'),
       ('Сколько длится ремонт новостройки под ключ?', f'Для однушки 38 м² — {term_text("turnkey", "1k", 38)}, для двушки 56 м² — {term_text("turnkey", "2k", 56)}. Точный срок зависит от состава работ.'),
       ('Можно сделать ремонт по готовому дизайн-проекту?', f'Да. Пришлите проект, посчитаем работы по нему. Дизайнерский ремонт — {rate("design")} за работы.'),
       ('Можно вызвать замерщика до получения ключей?', 'Предварительный расчёт сделаем по плану квартиры. Точную смету составим после осмотра, а ремонт начнём после подписания акта с застройщиком.')]),
 dict(
  slug='berezovskij', name='Берёзовский', loc='в Берёзовском', gen='Берёзовского',
  title='Ремонт квартир в Берёзовском, Свердловская область | Домилия',
  desc=f'Ремонт квартир в Берёзовском: капитальный от {rate("capital")[3:]}, косметический от {rate("cosm")[3:]}, ванная от {rub(cv("bathCap"))}. Выезд и замер бесплатно, смета в договоре.',
  lead=f'Берём квартиру целиком или одно помещение: ванную, туалет, кухню, комнату. Капитальный ремонт — {rate("capital")}, косметический — {rate("cosm")}, ванная под ключ — {ot(cv("bathCap"))} за работы. Выезд и замер бесплатные.',
  ks=('cosm', 'capital', 'turnkey', 'newb', 'design'),
  san='В «Капитальный» и «Дизайнерский» санузел тоже входит.',
  ex=('Двушка 45 м² во вторичке: обновить отделку или делать капитально', '<p>Выбор зависит от состояния проводки, труб и стен. Их проверим на замере.</p>'
    + cards(card('Косметический ремонт', cosm(45), 'если проводка, трубы и стены в порядке. Санузел не входит', url('cosm', 'old', '2k', 45), 'Обновить отделку'),
            card('Капитальный ремонт', cap(45), f'срок {term_text("capital", "2k", 45)}. Демонтаж, замена проводки и труб, выравнивание, отделка и санузел', url('capital', 'old', '2k', 45), 'Рассчитать капитальный'))
    + '<p>Материалы, доставка и подъём оплачиваются отдельно. Точную сумму закрепим в договоре после замера.</p>'),
  svc1=[('kapitalnyj-remont', 'Капитальный ремонт', 'Демонтаж, новая проводка и трубы, отделка'), ('kosmeticheskij-remont', 'Косметический ремонт', 'Обновим отделку, если инженерия в порядке'),
        ('remont-pod-klyuch', 'Ремонт под ключ', 'Черновые и чистовые работы, санузел, двери'), ('remont-v-novostrojke', 'Ремонт в новостройке', 'Квартира без отделки, санузел отдельно'), ('remont-white-box', 'Ремонт после предчистовой', 'Доделаем то, что оставил застройщик'), ('dizajnerskij-remont', 'Дизайнерский ремонт', 'Сложные решения строго по проекту')],
  svc2=[('remont-vannoj', 'Ремонт ванной', 'Старую плитку снимем, сделаем гидроизоляцию и новую отделку'), ('remont-sanuzla', 'Ремонт санузла', 'Душ или ванна, унитаз и раковина в одном помещении'), ('remont-tualeta', 'Ремонт туалета', 'Закроем трубы, поставим инсталляцию, уложим плитку'), ('remont-kuhni', 'Ремонт кухни', 'Вода и электрика под гарнитур, фартук, отделка'), ('remont-komnaty', 'Ремонт комнаты', 'Без ремонта всей квартиры')],
  san_h='Ванная, санузел и туалет под ключ в Берёзовском', san_t='Одна бригада делает сантехнику, электрику и плитку. Цена указана за работы, плитку и сантехнику вы оплачиваете отдельно.',
  san_b=(('Раздельный или совмещённый', '<p>Если ванная и туалет раздельные, их можно отремонтировать вместе: так выгоднее, чем заказывать по очереди.</p><p>Объединение помещений — это перепланировка. Её нужно согласовать до начала работ, поэтому обсудим вопрос ещё на замере.</p>'), ('Сколько стоят отдельные работы', plist('uzel-vody', 'gidro-pol', 'stena-60x60', 'vanna-akril', 'rakovina-tumba', 'podkl-stiralnaya'))),
  rm_h='Ремонт кухни или одной комнаты', rm=(('Кухня под ключ', f'<p>До заказа гарнитура согласуем места розеток, воды и слива. Работы на кухне 10 м² стоят {ot(KIT)}, срок — от 3 недель.</p><p><a href="uslugi/remont-kuhni.html">Состав работ на кухне</a></p>'), ('Одна комната', f'<p>Обновить отделку в комнате — {ot(120000)}. Если нужно менять проводку и выравнивать стены, комната 15 м² обойдётся {ot(RCAP)} за работы.</p><p><a href="uslugi/remont-komnaty.html">Подробнее о ремонте комнаты</a></p>')),
  tk=('cosm', 'capital', 'turnkey'), term_t='Ориентиры для квартир разной площади. Для капитального ремонта срок указан с демонтажем.',
  bud=f'<p><b>Пример для двушки 56 м², капитальный ремонт:</b> {budget("capital", 56)}. Доставку, разгрузку и подъём считаем отдельно.</p><p>Список материалов составим вместе со сметой. Купить их можете вы или мы: тогда передадим чеки.</p>',
  how=[('Расскажите о квартире', 'По телефону уточним площадь, когда делали ремонт и что хотите изменить.'), ('Инженер приедет в Берёзовский', 'Осмотрит проводку, трубы, стены и полы, сделает замеры. Платить за выезд не нужно.'), ('Согласуем смету', 'Разберём каждую строку: что обязательно, а от чего можно отказаться. Сумму и срок запишем в договор.'), ('Сделаем и сдадим по этапам', 'Сначала вы проверяете этап, потом оплачиваете. На все работы действует гарантия 3 года.')],
  more='<p>Нужен только санузел? Посмотрите <a href="obekty/remont-sanuzla-pod-klyuch/#smeta">смету выполненного санузла 3,96 м²</a> в Екатеринбурге: работы стоили 242 000 ₽.</p>',
  tips_h='Что проверим в квартире до сметы',
  tips=[('Проводку и щиток', 'Посмотрим состояние кабеля и автоматов, посчитаем, хватит ли линий для плиты, стиральной машины и кондиционера.'),
        ('Трубы и стояки', 'Разводка внутри квартиры входит в капитальный ремонт. Замену общедомовых стояков согласуют с управляющей компанией отдельно.'),
        ('Стены и полы', 'Измерим отклонения по уровню. От них зависит, хватит ли подготовки под отделку или нужны штукатурка и стяжка.'),
        ('Санузел', 'Проверим, есть ли гидроизоляция, и обсудим, стоит ли объединять ванную с туалетом.')],
  faq=[('Вы приезжаете в Берёзовский или нужно ехать в офис?', 'Инженер приедет к вам. Замер и смета бесплатные, офис в Екатеринбурге посещать не обязательно.'),
       ('Цены в Берёзовском выше, чем в Екатеринбурге?', 'Нет, ставки одинаковые. За дорогу ничего не добавляем.'),
       ('Квартира в новостройке с предчистовой отделкой. Что останется сделать?', f'Чистовые работы: стены, полы, потолки, двери и установка розеток. Они стоят {ot(cv("cosm"))}/м² за работы, санузел под ключ считается отдельно. Сначала проверим, что подготовил застройщик.'),
       ('Можно отремонтировать только ванную?', f'Да. Ванная или санузел под ключ — {ot(cv("bathCap"))} за работы, срок от 3 недель.'),
       ('Сколько стоит отремонтировать ванную и туалет сразу?', 'От 229 000 ₽ за работы в обоих помещениях, срок от 4 недель. Материалы отдельно.'),
       ('Сколько длится капитальный ремонт двушки?', f'Для 56 м² — {term_text("capital", "2k", 56)} с демонтажем, заменой проводки и труб. График по этапам запишем в договор.'),
       ('Можно жить в квартире во время ремонта?', 'При ремонте одной комнаты или ванной это иногда возможно, но неудобно: будут шум, пыль и перерывы с водой. При капитальном ремонте лучше освободить квартиру.'),
       ('Берётесь за новостройки в Берёзовском?', f'Да. Ремонт без отделки от застройщика — {rate("newb")}, под ключ с санузлом — {rate("cap")} за работы.')]),
]
def page(c):
    f = f'remont-kvartir-{c["slug"]}.html'; u = f'https://domilia.ru/{f}'; h1 = f'Ремонт квартир {c["loc"]}'; o = [x for x in C if x is not c][0]
    strip = lambda t: re.sub(r'<[^>]+>', '', t)
    main = f'''<main class="wrap">
<div class="crumbs"><a href="./">Главная</a> / <a href="remont-kvartir-po-rajonam.html">Ремонт по районам</a> / {c["name"]}</div>
<section class="pg-hero"><div><h1>{h1}</h1><p class="lead">{nb(c["lead"])}</p><div class="row cityb"><a class="btn" href="kontakty.html" data-lead="Бесплатный замер {c["loc"]}">Вызвать замерщика</a><a class="btn ghost" href="./#calc=flat">Рассчитать стоимость</a></div><div class="chips dchips" style="margin-top:18px"><a href="#kvartira">Квартира целиком</a><a href="#vannaya">Ванная и санузел</a><a href="#pomeshcheniya">Кухня и комнаты</a></div></div></section>
<section class="blk" style="border:0;padding-top:0"><h2>Сколько стоит ремонт квартиры {c["loc"]}</h2><p class="sub">Указана стоимость работ. Материалы оплачиваются отдельно. Нажмите на сумму, чтобы открыть расчёт.</p>{table(c["ks"])}<p class="fine">{nb(c["san"])} <a href="ceny.html">Все цены</a></p></section>
<section class="more" id="kvartira" style="scroll-margin-top:100px"><h2>Ремонт квартиры целиком</h2>{svc(c["svc1"])}</section>
<section class="blk"><h2>{c["ex"][0]}</h2>{nb(c["ex"][1])}{nb(c["more"])}</section>
<section class="blk" id="vannaya" style="scroll-margin-top:100px"><h2>{c["san_h"]}</h2><p class="sub">{c["san_t"]}</p>{nb(bathtbl(c["loc"]))}<div class="two" style="margin-top:22px">{"".join(box(h, nb(t)) for h, t in c["san_b"])}</div><p style="margin-top:18px">Примеры выполненных ванных в Екатеринбурге: <a href="obekty/remont-vannoj-komnaty-na-botanike/#smeta">3,6&nbsp;м² за 265&nbsp;000&nbsp;₽</a> и <a href="obekty/remont-vannoj-v-zhk-dom-na-yasnoj/#smeta">3,66&nbsp;м² за 263&nbsp;363,60&nbsp;₽</a> за работы.</p></section>
<section class="more" id="pomeshcheniya" style="scroll-margin-top:100px"><h2>Ремонт отдельных помещений</h2>{svc(c["svc2"])}</section>
<section class="blk"><h2>{c["rm_h"]}</h2><div class="two">{"".join(box(h, nb(t)) for h, t in c["rm"])}</div></section>
<section class="blk"><h2>{c["tips_h"]}</h2><div class="why">{"".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in c["tips"])}</div></section>
<section class="blk"><h2>Сколько длится ремонт</h2><p class="sub">{c["term_t"]}</p>{terms(c["tk"])}</section>
<section class="blk"><h2>Бюджет с материалами</h2>{nb(c["bud"])}</section>
<section class="blk"><h2>Как проходит работа</h2><div class="why">{"".join(f"<div><b>{i}. {a}</b><span>{b}</span></div>" for i, (a, b) in enumerate(c["how"], 1))}</div></section>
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
    s = s.replace('</head>', '<style>.cityb{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}@media (max-width:600px){main .more .card{display:grid!important;grid-template-columns:112px minmax(0,1fr)}main .more .card .im{aspect-ratio:auto!important;height:100%;min-height:112px}main .more .card .im img{width:100%;height:100%;object-fit:cover}main .more .card .tx{padding:14px 16px}}@media (max-width:360px){main .sm-l b{white-space:normal;text-align:right;flex:none;max-width:84px}}</style></head>', 1)
    open(f, 'w', encoding='utf-8').write(s)
def build():
    for c in C: page(c)
if __name__ == '__main__': build()
