# -*- coding: utf-8 -*-
"""Основные страницы: похожая смета рядом с расчётом, выбор по состоянию квартиры, душ и ванна по строкам прайса, проверка до демонтажа, вход в проверку сметы.
Цены — из калькулятора (cv), прайса (prays.ROWS) и смет объектов (data.js)."""
import json, re
import prays
from seo_pages import cv, work, rub, ot, sec, two, ul, fine, tbl
from otdelka import _P, m, F, S28, K42, D58, T78, u
from uslugi43 import O67, OV, OS, OY, VAN, SAN, KEY, CENY, ODN, KAP, USL, TXT, TOILET, TWO, ar, dn, pr, calc
CHK = 'proverka-smety.html'
P_ = {r['key']: r for r in prays.ROWS}
nb = lambda t: re.sub(r'(?<=\d) (?=\d{3}(?!\d))', '\u00a0', t).replace(' ₽', '\u00a0₽').replace(' м²', '\u00a0м²')

# ---------- похожая смета под результатом расчёта ----------
PRE = 'Это расчёт для квартиры, где стяжка, штукатурка и проводка уже готовы.'
DIFF = {
 'newb': PRE + ' Зато санузел в сумму входит, а в тарифе «Новостройка» он считается отдельно.',
 'wbox': PRE + ' В сумму, кроме отделки комнат, входит санузел.',
 'cosm': PRE + ' В сумму входит санузел, поэтому она выше косметического ремонта.',
 'turnkey': PRE + ' В тарифе «Под ключ» эти работы учтены.',
 'done': f'Это выполненный ремонт в новостройке, {dn(O67)}. Стены, электрика и отделка указаны по разделам.',
 'old': f'Это выполненный ремонт в новостройке, {dn(O67)}. Во вторичке объём демонтажа и замены труб будет другим.',
 'bath': 'Это выполненный ремонт с душем на подиуме. Если нужна ванна, состав работ будет другим.'}
EX = {'flat': [[_P[i]['area'], pr(i), u(i)] for i in (S28, K42, D58, T78)], 'done': [[67, pr(O67), f'obekty/{O67}/#smeta']], 'bath': [[_P[i]['area'], pr(i), f'obekty/{i}/#smeta'] for i in (OV, OY, OS)]}
def pick(t, a):
    """То же правило, что в assets/primer.js: ближайшая площадь среди подходящих примеров."""
    if t == 'bath': L, d = EX['bath'], 'bath'
    elif t in ('capital', 'design'): L, d = EX['done'], 'old'
    else: L, d = EX['flat'] + (EX['done'] if t == 'turnkey' else []), t
    e = min(L, key=lambda x: abs(x[0] - a)); return e, 'done' if t == 'turnkey' and e[0] == 67 else d
def q(a): return f'{a:g}'.replace('.', ',')
def similar(t, a, pre, mat=True):
    (sq, price, url), d = pick(t, a); w = max(work(t if t != 'wbox' else 'cosm', a), 0) if t in ('newb', 'turnkey', 'capital') else 0
    ms = f'<p data-pm>С материалами, ориентир: эконом — {ot(round(w + a * cv("matEcon")))}, стандарт — {ot(round(w + a * cv("matStd")))}</p>' if mat and w else '<p data-pm hidden></p>'
    kind = 'vannaya' if t == 'bath' else 'kvartira'
    data = json.dumps({'ex': EX, 'diff': DIFF, 'econ': cv('matEcon'), 'std': cv('matStd')}, ensure_ascii=False, separators=(',', ':')).replace("'", '&#39;')
    return nb(f'<div class="pm" data-primer=\'{data}\' data-pre="{pre}">{ms}<p class="pm-e" data-pe><span>Пример рядом по площади:</span> <a href="{pre}{url}">{q(sq)} м², {price} за работы</a><small>{DIFF[d]}</small></p>'
            f'<p class="pm-c"><a data-pc href="{pre}{CHK}#{kind}">Проверить смету другой компании</a></p></div>')

def patch(s, p, warn):
    def sub(rx, f, what, n=1):
        nonlocal s
        s, k = re.subn(rx, f, s, count=n, flags=re.S)
        if k != n: warn.append(f'{p}: {what} — найдено {k}')
    if p in (VAN, SAN, KEY, KAP):
        t, a = ('bath', 4) if p in (VAN, SAN) else ('turnkey', 56) if p == KEY else ('capital', 56)
        sub(r'(<div class="rc-o".*?</div>)(?:<div class="pm".*?</div>)?(?=<div class="rc-b">)', lambda x: x[1] + similar(t, a, '../'), 'пример под расчётом')
    if p == CENY: sub(r'(<a class="pc-go" id="pcG"[^>]*>.*?</a>)(?:<div class="pm".*?</div>)?', lambda x: x[1] + similar('newb', 45, ''), 'пример под расчётом')
    if p == KAP:
        sub(r'(<section class="sv-hero[^"]*">.*?<a [^>]*href=")[^"]*("[^>]*>Рассчитать стоимость</a>)', lambda x: x[1] + '#raschet' + x[2], 'кнопка расчёта')
        if 'raschet.' not in s: s = s.replace('</body>', '<script src="../assets/raschet.js" defer></script>\n</body>', 1)
    if p in (VAN, SAN, KEY, KAP, CENY) and 'assets/primer.' not in s: s = s.replace('</body>', f'<script src="{"../" if "/" in p else ""}assets/primer.js" defer></script>\n</body>', 1)
    if p == ODN: sub(r'(<section class="pg-hero"><div><h1>[^<]*</h1><p class="lead">(?:(?!</p>).)*</p>)(?:<div class="row"[^>]*>.*?</div>)?', lambda x: x[1] + f'<div class="row" style="margin-top:18px"><a class="btn" href="./#calc=turnkey&amp;l=1k&amp;a=38">Рассчитать свою однушку</a><a class="btn ghost" href="{u(K42)}">Смета 42 м²</a></div>', 'кнопки первого экрана')
    if p == 'index.html':
        sub(r'(<div class="cmp-b">)(?:<a class="btn btn-main"[^>]*>.*?</a>)?', lambda x: x[1] + f'<a class="btn btn-main" href="/{CHK}">Проверить самому, без телефона</a>', 'вход в проверку')
        sub(r'<img src="img/stranicy/index-li70y\.webp"(?: srcset="[^"]*" sizes="[^"]*")?', lambda x: '<img src="img/stranicy/index-li70y.webp" srcset="img/stranicy/index-li70y-sm.webp 720w, img/stranicy/index-li70y.webp 900w" sizes="(max-width:900px) calc(100vw - 32px), 600px"', 'фото первого экрана')
    return s

# ---------- вход в проверку сметы ----------
def ask(kind, pre, t): return f'<section class="blk ckl"><h2>Уже получили смету от другой компании?</h2><p>{t}</p><div class="row"><a class="btn" href="{pre}{CHK}#{kind}">Проверить смету на ремонт</a></div></section>\n'

# ---------- ванная: какие строки появляются с душем и с ванной ----------
def price_row(k, pre='../', n=None): r = P_[k]; return f'<li><span><a href="{pre}ceny.html#pr-{k}">{n or r["name"]}</a></span><b>{prays.rub(r["rate"] * 100)} <small>{prays.UNIT[r["unit"]]}</small></b></li>'
def prices(*k): return '<ul class="sm-l">' + ''.join(price_row(*([x] if isinstance(x, str) else [x[0], '../', x[1]])) for x in k) + '</ul>'
_pod = next(v for t, v in _P[OY]['smeta'] if t.startswith('Подиум'))
DUSH = sec('Что меняет в смете ванна, а что — душ', 'Показаны только строки, которые отличаются. Гидроизоляция, плитка и остальная сантехника нужны в обоих вариантах. Цены за работы без материалов.',
  two(('Если ставим ванну', prices('vyvod-vanna', 'vanna-akril', 'smesitel-vanny') + '<p style="margin-top:14px">Трап и уклон пола не нужны.</p>'),
      ('Если делаем душ с трапом', prices('vyvod-dush', 'uklon-linejnyj', 'oblicovka-trapa', 'gidro-trap', 'peregorodka', 'dush-stojka') + '<p style="margin:14px 0 6px"><b>Только если нужен подиум</b></p>' + prices('podium')))
  + f'<p style="margin-top:16px;max-width:820px"><b>Как это выглядит в готовой смете.</b> В ванной на Ясной душевая на подиуме 0,9 м² с гидроизоляцией, трапом, плиткой, затиркой и стеклом стоила {m(_pod)}. <a href="../obekty/{OY}/#smeta">Посмотреть смету</a></p>'
  + fine('Подиум нужен, если не хватает высоты до канализации. Это проверяем на замере.')) + '\n'

# ---------- санузел: третий вариант — один туалет ----------
PLAN3 = sec('Совмещённый санузел, раздельный или один туалет', 'Выберите свой случай: от него зависят минимальная сумма и способ расчёта.', TXT(tbl(['', 'Совмещённый', 'Ванная и туалет отдельно', 'Только туалет'],
  [['Что внутри', 'Душ или ванна, унитаз и раковина', 'Два помещения с разными дверями', 'Унитаз, при желании раковина'],
   ['Работы', f'{ot(cv("bathCap"))}, ставка {rub(cv("bathM2"))}/м² пола', f'{ot(TWO)} сразу за оба помещения', ot(TOILET)],
   ['Срок', 'от 3 недель', 'от 4 недель', 'от 2 недель'],
   ['Как считаем', 'Площадь × ставка, но не меньше минимума', 'Единая стартовая цена, два минимума не складываем', 'Стартовая цена, дальше по смете'],
   ['Что учесть', 'Объединение раздельных помещений нужно согласовать', 'Стены остаются на месте', '<a href="remont-tualeta.html">Состав ремонта туалета</a>']]))
  + fine('Нужна только ванная: <a href="remont-vannoj.html">ремонт ванной</a>. Цены инсталляции, короба и трапа — <a href="../ceny.html#prays-razvodka">в прайсе работ</a>.')) + '\n'

# ---------- под ключ: где заканчивается базовый состав ----------
SDACHA = sec('Что вы получаете к сдаче и что согласуем отдельно', '', two(
  ('Готово к сдаче', ul('Стены, полы и потолки с чистовой отделкой', 'Санузел с плиткой и установленной сантехникой', 'Двери, плинтусы, розетки и светильники', 'Мусор вывезен, квартира убрана', 'Подписан акт, начинается гарантия 3 года')),
  ('Согласуем отдельно', ul('Черновые и чистовые материалы, их доставка и подъём', 'Сборка кухни и подключение техники', 'Мебель и декор', 'Работы, которые вы решили добавить: сначала цена и ваше письменное согласие'))
  ) + f'<p style="margin-top:18px;max-width:860px"><b>Почему ставка и смета дают разные суммы.</b> По стартовой ставке для 67 м² выходит {ot(work("turnkey", 67))}. Смета выполненной квартиры той же площади — {pr(O67)}, ремонт занял {dn(O67)}. Ставка учитывает только площадь, а смета — работы именно этой квартиры. <a href="../obekty/{O67}/#smeta">Посмотреть восемь разделов сметы</a></p>') + '\n'

# ---------- капитальный: проверка до демонтажа и расчёт ----------
_k = cv('min_capital')
def capcalc():
    h = calc('turnkey', 56, 'Капитальный ремонт', 'Рассчитайте капитальный ремонт по площади', 'Введите площадь и сразу увидите ориентир за работы. Телефон указывать не нужно.', 'Площадь квартиры, м²', 'Укажите площадь от 1 до 2000 м², например 56 или 56,4. Не больше двух цифр после запятой.',
      '<h3>Что изменит итог</h3>' + ul('Объём демонтажа', 'Замена проводки и щита', 'Замена труб и перенос точек', 'Новая стяжка или выравнивание', 'Число санузлов') + '<p>Ниже — что проверить до начала демонтажа.</p>')
    r, t = cv('capital'), cv('cap'); mt = cv('min_turnkey')
    for a, b in ((f'data-rc="turnkey" data-rate="{t}" data-min="{mt}"', f'data-rc="capital" data-rate="{r}" data-min="{_k}"'), (ot(56 * t), ot(56 * r)), (f'56 м² × {rub(t)}/м². Минимальный заказ — {rub(mt)}.', f'56 м² × {rub(r)}/м². Минимальный заказ — {rub(_k)}.'), ('#calc=turnkey&amp;a=56', '#calc=capital&amp;a=56')):
        if a not in h: raise SystemExit(f'капитальный: в расчёте нет «{a}»')
        h = h.replace(a, b)
    return h
DO = sec('Что проверить до демонтажа', 'От этих решений зависят объём работ и сумма. Осматриваем квартиру на бесплатном замере.', TXT(tbl(['Что смотрим', 'Можно сохранить', 'Лучше менять', 'Что должно быть в смете'],
  [['Полы', 'Стяжка держится, перепад небольшой', 'Стяжка отходит, крошится или перепад большой', 'Площадь и толщина новой стяжки или объём местной доводки'],
   ['Стены', 'Штукатурка держится, нужно локальное выравнивание', 'Штукатурка отходит, стены заметно кривые', 'Площадь демонтажа и штукатурки, класс подготовки'],
   ['Электрика', 'Проводка медная, линий под технику хватает', 'Проводка алюминиевая или нагрузки не хватает', 'Число линий и точек, сборка щита'],
   ['Трубы', 'Трубы недавно меняли, протечек нет', 'Стальные трубы, ржавчина или течи', 'Число точек воды и канализации, работа со стояками']]))) + '\n'

# ---------- однокомнатная: новостройка или вторичка ----------
_wb = max(cv('cosm') * 38, cv('min_wbox'))
VTOR = sec('Однушка в новостройке и во вторичке: в чём разница', 'Возьмём квартиру 38 м². Суммы — за работы, без материалов.', TXT(tbl(['', 'Новостройка без отделки', 'Новостройка с white box', 'Вторичка с заменой проводки и труб'],
  [['Что уже есть', 'Стены и пол без отделки', 'Стяжка, штукатурка и проводка', 'Старая отделка и коммуникации'],
   ['С чего начинаем', 'Штукатурка, стяжка, электрика, трубы', 'Подготовка стен и чистовая отделка', 'Демонтаж, затем электрика и трубы'],
   ['Работы', f'<a href="./#calc=newb&amp;l=1k&amp;a=38">{ot(work("newb", 38))}</a>', ot(_wb), f'<a href="./#calc=capital&amp;l=1k&amp;a=38">{ot(work("capital", 38))}</a>'],
   ['Санузел под ключ', f'отдельно, {ot(cv("bathCap"))}', f'отдельно, {ot(cv("bathCap"))}', 'входит'],
   ['Подробнее', '<a href="uslugi/remont-v-novostrojke.html">Ремонт в новостройке</a>', '<a href="uslugi/remont-white-box.html">Ремонт после white box</a>', '<a href="uslugi/kapitalnyj-remont.html">Капитальный ремонт</a>']]))
  + fine('Если во вторичке проводка и трубы в порядке, подойдёт <a href="uslugi/kosmeticheskij-remont.html">косметический ремонт</a>.')) + '\n'

# ---------- услуги: быстрый выбор ----------
VYBOR = sec('Быстрый выбор', 'Найдите свою ситуацию. Цены указаны за работы без материалов.', TXT(tbl(['Что у вас', 'Подойдёт', 'Цена работ', 'Пример'],
  [['Новостройка без отделки', '<a href="remont-v-novostrojke.html">Ремонт в новостройке</a>', ot(cv('newb')) + '/м²', f'<a href="../obekty/{O67}/#smeta">Квартира 67 м², {pr(O67)}</a>'],
   ['White box или предчистовая', '<a href="remont-white-box.html">Ремонт после white box</a>', ot(cv('cosm')) + '/м²', f'<a href="../{u(K42)}">Расчёт на 42 м², {pr(K42)}</a>'],
   ['Нужно всё сразу, с санузлом', '<a href="remont-pod-klyuch.html">Ремонт под ключ</a>', ot(cv('cap')) + '/м²', f'<a href="../{u(D58)}">Расчёт на 58 м², {pr(D58)}</a>'],
   ['Вторичка со старой проводкой', '<a href="kapitalnyj-remont.html">Капитальный ремонт</a>', ot(cv('capital')) + '/м²', '<a href="kapitalnyj-remont.html#raschet">Рассчитать по площади</a>'],
   ['Только ванная или санузел', '<a href="remont-vannoj.html">Ванная</a> · <a href="remont-sanuzla.html">санузел</a>', ot(cv('bathCap')), f'<a href="../obekty/{OV}/#smeta">Ванная {ar(OV)} м², {pr(OV)}</a>']]))
  + '<p style="margin-top:16px"><a href="../ceny.html#prays">Цены на отдельные работы</a> · <a href="../proverka-smety.html">Проверить смету другой компании</a></p><p style="margin-top:10px">По типу квартиры: <a href="../remont-studii.html">студия</a> · <a href="../remont-odnokomnatnoj-kvartiry.html">однокомнатная</a> · <a href="../remont-dvuhkomnatnoj-kvartiry.html">двухкомнатная</a> · <a href="../remont-trehkomnatnoj-kvartiry.html">трёхкомнатная</a></p>').replace('<section class="blk">', '<section class="blk" style="border:0;padding-top:0">', 1) + '\n'

# ---------- главная: примеры по площади ----------
PRIMERY = ('<div class="wrap pr-l"><p><b>Посмотрите смету похожей квартиры</b></p><p class="dchips">'
  + f'<a href="/obekty/{O67}/#smeta">67 м², выполненный ремонт — {pr(O67)}</a>' + ''.join(f'<a href="/{u(i)}">{ar(i)} м², расчёт — {pr(i)}</a>' for i in (S28, K42, D58, T78)) + '</p></div>')

ADD = {
 'index.html': [('primery', 'before', '<!-- 3. Услуги -->', PRIMERY)],
 KEY: [('sdacha', 'before', '<section class="blk"><h2>Сколько стоит ремонт под ключ</h2>', SDACHA), ('proverka', 'before', '<section class="blk"><h2>Почему с нами спокойно</h2>', ask('kvartira', '../', 'Отметьте, что в ней есть. Покажем, о чём спросить подрядчика до подписания. Телефон не нужен.'))],
 VAN: [('dush', 'before', '<section class="blk"><h2>Сколько стоит ремонт ванной под ключ</h2>', DUSH), ('proverka', 'before', '<section class="blk"><h2>Почему с нами спокойно</h2>', ask('vannaya', '../', 'Проверьте гидроизоляцию, трап, запилы и монтаж сантехники. Соберём вопросы подрядчику, телефон не нужен.'))],
 SAN: [('plan', 'before', '<section class="blk"><h2>Сколько стоит ремонт санузла под ключ</h2>', PLAN3), ('proverka', 'before', '<section class="blk"><h2>Что мы гарантируем</h2>', ask('sanuzel', '../', 'Проверьте короб, инсталляцию, гидроизоляцию и подключение техники. Соберём вопросы подрядчику, телефон не нужен.'))],
 KAP: [('raschet43', 'before', '<section class="blk"><h2>Что входит в капитальный ремонт</h2>', capcalc()), ('dodem', 'before', '<section class="blk"><h2>Сколько стоит капитальный ремонт</h2>', DO), ('proverka', 'before', '<section class="blk"><h2>Почему с нами спокойно</h2>', ask('kvartira', '../', 'Проверьте, учтены ли демонтаж, вывоз, проводка и стяжка. Соберём вопросы подрядчику, телефон не нужен.'))],
 ODN: [('vtor', 'before', '<!--seo:sravnenie-->', VTOR)],
 USL: [('vybor', 'before', '<section class="more" id="kvartira"', VYBOR)],
 CENY: [('proverka', 'before', '<section class="blk"><h2>Как устроена оплата</h2>', ask('kvartira', '', 'Отметьте, что в ней включено, а что нет. Получите список вопросов подрядчику, который можно скопировать или распечатать.'))],
 'garantiya.html': [('kudadalshe', 'before', '<section class="cta">', '<p class="fine" style="margin:22px 0">Ещё по теме: <a href="o-kompanii.html">о компании и офисе</a> · <a href="voprosy.html">ответы на вопросы о ремонте</a> · <a href="proverka-smety.html">проверка сметы</a></p>')],
 'dizajn-proekt.html': [('kudadalshe', 'before', '<section class="cta">', '<p class="fine" style="margin:22px 0">Дизайн-проект в подарок при капитальном и дизайнерском ремонте: <a href="akcii.html">условия акции</a>. Телефон и адрес офиса — <a href="kontakty.html">в контактах</a>.</p>')],
}
LATE = {'primery', 'dodem', 'kudadalshe'}      # встают после блоков из seo_pages с тем же местом
def merge(U, B):
    """Добавляет блоки к uslugi43.BLOCKS (U) и seo_pages.BLOCKS (B); блок с тем же именем заменяет прежний."""
    for p, L in ADD.items():
        new = {x[0] for x in L}; U[p] = [x for x in U.get(p, []) if x[0] not in new] + [x for x in L if x[0] not in LATE]
        B[p] = B.get(p, []) + [x for x in L if x[0] in LATE]
