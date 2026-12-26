# -*- coding: utf-8 -*-
"""Страницы основных услуг: объект на первом экране, расчёт по площади, пояснение цен, выбор смет в прайсе.
Объекты и строки смет — из data.js, ставки — из калькулятора (cv), цены туалета и двух помещений — из TYPES в assets/home.js."""
import os, re
from seo_pages import _J, cv, work, bath, rub, ot, sec, tbl, two, ul, fine, term_text, META
from otdelka import _P, m, F, S28, K42, D58, T78, u
O67, OV, OS, OY = 'kapitalnyj-remont-v-zhk-klubnyj-dom-na-o', 'remont-vannoj-komnaty-na-botanike', 'remont-sanuzla-pod-klyuch', 'remont-vannoj-v-zhk-dom-na-yasnoj'
VAN, SAN, KEY, CENY, ODN, KAP, USL = 'uslugi/remont-vannoj.html', 'uslugi/remont-sanuzla.html', 'uslugi/remont-pod-klyuch.html', 'ceny.html', 'remont-odnokomnatnoj-kvartiry.html', 'uslugi/kapitalnyj-remont.html', 'uslugi/index.html'
TXT = lambda t: t.replace('class="ptbl"', 'class="ptbl txt"')
def fix(i): return int(re.search(rf"id:'{i}'[^\n]*? fix:(\d+)", _J)[1])
TOILET, TWO = fix('toilet'), fix('tbath')
ar = lambda i: str(_P[i]['area']).replace('.', ',')
def dn(i): n = _P[i]['days']; return f'{n} ' + ('день' if n % 10 == 1 and n % 100 != 11 else 'дня' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'дней')
pr = lambda i: _P[i]['price']

# ---------- первый экран: страница -> (объект, часть имени файла фото, размер фото, положение кадра, ALT, подпись, ссылка) ----------
HERO = {
 VAN: (OV, 'botanike-0ts5e', (1440, 1920), '50% 62%', 'Ванная 3,6 м² на Ботанике: душевая со стеклом, тумба с раковиной и круглое зеркало', f'Ванная на Ботанике, {ar(OV)} м², {dn(OV)}', 'Фото и смета'),
 SAN: (OS, 'klyuch-6ivot', (1920, 1440), '42% 50%', 'Санузел 3,96 м² в Пионерском: угловая душевая на подиуме, унитаз и тумба с раковиной', f'Санузел в Пионерском, {ar(OS)} м², {dn(OS)}', 'Фото и смета'),
 KEY: (O67, 'klyu-zlj44', (1920, 1440), '50% 50%', 'Кухня-гостиная после ремонта в ЖК «Клубный дом на Октябрьской», Екатеринбург', f'Квартира {ar(O67)} м² в центре, {dn(O67)}', f'Фото и смета из {len(_P[O67]["smeta"])} разделов'),
}
LEAD = {
 VAN: 'Поможем выбрать ванну или душ, сделаем гидроизоляцию, уложим плитку и установим сантехнику. Гарантия на работы — 3 года.',
 SAN: 'Душ или ванна, унитаз, раковина и стиральная машина в одном помещении. Раскладку продумываем до начала работ. Гарантия — 3 года.',
}
def hero(p, s, warn):
    i, k, (w, h), pos, alt, cap, a = HERO[p]; ph = next((x for x in _P[i]['photos'] if k in x['src']), None)
    if not ph: warn.append(f'{p}: нет фото {k}'); return s
    q = 800 / max(w, h); src, sm = ph['src'].lstrip('/'), ph['sm'].lstrip('/')
    new = (f'<a class="sv-img" href="../obekty/{i}/#smeta"><img src="/{src}" srcset="/{sm} {round(w * q)}w, /{src} {w}w" sizes="(max-width:1000px) 176px, 600px" width="{w}" height="{h}" alt="{alt}" fetchpriority="high" style="object-position:{pos}">'
           f'<span class="sv-cap"><b>{pr(i)} <small>за работы</small></b><span>{cap}</span><em>{a}</em></span></a>')
    s, n = re.subn(r'<div class="sv-img">.*?</div>|<a class="sv-img".*?</a>', lambda _: new, s, count=1, flags=re.S)
    if n != 1: warn.append(f'{p}: фото первого экрана — найдено {n}')
    s = s.replace('<section class="sv-hero">', '<section class="sv-hero sv-obj">')
    if p in LEAD:
        s, n = re.subn(r'(<section class="sv-hero sv-obj">.*?<p class="lead">).*?(</p>)', lambda x: x[1] + LEAD[p] + x[2], s, count=1, flags=re.S)
        if n != 1: warn.append(f'{p}: вступление — найдено {n}')
    # «Рассчитать стоимость» открывает расчёт на этой же странице; полный калькулятор остаётся по ссылке в меню и под результатом
    s = re.sub(r'(<a [^>]*href=")\.\./#calc=(?:bath|turnkey)("[^>]*>Рассчитать стоимость</a>)', r'\1#raschet\2', s)
    if 'raschet.' not in s: s = s.replace('</body>', '<script src="../assets/raschet.js" defer></script>\n</body>', 1)
    return s

# ---------- расчёт по площади ----------
def calc(kind, a, name, h2, sub, label, err, side):
    rate, mn = (cv('cap'), cv('min_turnkey')) if kind == 'turnkey' else (cv('bathM2'), cv('bathCap'))
    raw = rate * a; note = f'{a} м² × {rub(rate)}/м². Минимальный заказ — {rub(mn)}.'
    k = '' if kind == 'turnkey' else ('<fieldset><legend>Что ремонтируем</legend><label><input type="radio" name="rc-k" value="bath" checked autocomplete="off">Одна ванная или совмещённый санузел</label>'
                                     '<label><input type="radio" name="rc-k" value="tbath" autocomplete="off">Ванная и отдельный туалет</label></fieldset>')
    form = (f'<div class="rc" id="rc" data-rc="{kind}" data-rate="{rate}" data-min="{mn}" data-two="{TWO}" data-home="../" data-name="{name}">{k}'
            f'<label class="rc-a" data-al>{label}<input type="text" data-a inputmode="decimal" autocomplete="off" value="{a}" aria-describedby="rcE"></label><p class="rc-e" id="rcE" data-e role="alert" hidden>{err}</p>'
            f'<div class="rc-o" aria-live="polite"><span data-n>{name}, {a} м²</span><b data-r>{ot(max(raw, mn))}</b><span data-m>{note}</span></div>'
            f'<div class="rc-b"><a class="btn" data-f href="../#calc={kind}&amp;a={a}">Срок и состав, скачать расчёт</a><button type="button" class="btn ghost" data-lead="Точная смета после замера">Записаться на замер</button></div></div>'
            '<noscript><style>.rc{display:none}</style></noscript>')
    return f'<section class="blk" id="raschet"><h2>{h2}</h2><p class="sub">{sub}</p><div class="rc-w">{form}<div class="rc-i">{side}</div></div></section>\n'
def prices(here):
    a = lambda k, t: t if k == here else f'<a href="{k.split("/")[1]}">{t}</a>'
    one = {VAN: f'Одна ванная или <a href="remont-sanuzla.html">совмещённый санузел</a>', SAN: f'Совмещённый санузел или <a href="remont-vannoj.html">одна ванная</a>'}[here]
    return ('<h3>Цены за работы</h3><div class="rc-p">'
            f'<div><span>{one}</span><b>{ot(cv("bathCap"))}</b><small>{rub(cv("bathM2"))} за м² пола. Минимальный заказ действует примерно до 3,7 м²</small></div>'
            f'<div><span>Ванная и отдельный туалет вместе</span><b>{ot(TWO)}</b><small>Общая цена за оба помещения, складывать два минимума не нужно</small></div>'
            f'<div><span><a href="remont-tualeta.html">Только отдельный туалет</a></span><b>{ot(TOILET)}</b></div></div>'
            '<p>Материалы и сантехника оплачиваются отдельно.</p>')
REV = '<a href="../otzyvy.html">Отзывы клиентов со ссылкой на 2ГИС</a>'
ERR = 'Укажите площадь пола от 1 до 50 м², например 4 или 3,96. Не больше двух цифр после запятой.'
SUB = 'Введите площадь пола и сразу увидите ориентир. Телефон указывать не нужно.'
ex = '<p>Например: 3,6 м² — {}, 4 м² — {}, 5 м² — {}.</p>'.format(ot(bath(3.6) if bath(3.6) != int(bath(3.6)) else int(bath(3.6))), ot(bath(4)), ot(bath(5)))
CALC = {
 VAN: calc('bath', 4, 'Ванная или совмещённый санузел', 'Рассчитайте ремонт ванной по площади', SUB, 'Площадь пола, м²', ERR, prices(VAN) + ex),
 SAN: calc('bath', 4, 'Ванная или совмещённый санузел', 'Рассчитайте ремонт санузла по площади', SUB, 'Площадь пола, м²', ERR, prices(SAN) + ex),
 KEY: calc('turnkey', 56, 'Квартира под ключ', 'Рассчитайте ремонт своей квартиры', 'Введите площадь и сразу увидите ориентир за работы. Телефон указывать не нужно.', 'Площадь квартиры, м²',
   'Укажите площадь от 1 до 2000 м², например 56 или 56,4. Не больше двух цифр после запятой.',
   f'<h3>Чем ставка отличается от сметы</h3><p><b>{ot(cv("cap"))}/м²</b> — стартовая цена работ по тарифу «Под ключ». Санузел в неё входит, второй раз его прибавлять не нужно. Материалы оплачиваются отдельно.</p>'
   f'<p><b>{pr(O67)}</b> — смета одной выполненной квартиры, {ar(O67)} м². В ней стоимость работ именно для этого объекта. <a href="../obekty/{O67}/#smeta">Посмотреть смету по разделам</a></p>'
   '<p><b>Что сообщить для своей сметы:</b></p>' + ul('Площадь квартиры', 'Состояние: новостройка без отделки, предчистовая или вторичка', 'Что нужно демонтировать', 'Число санузлов', 'Какую отделку хотите') + f'<p>{REV}</p>'),
}

# ---------- смета санузла: все строки из карточки объекта ----------
_S = sorted(_P[OS]['smeta'], key=lambda r: -r[1]); _top, _more = _S[:5], _S[5:]
_sum = lambda L: sum(F(str(v)) for _, v in L)
if m(_sum(_S)) != pr(OS): raise SystemExit('санузел 3,96 м²: строки сметы не сходятся с ценой объекта')
rows = lambda L: '<ul class="sm-l">' + ''.join(f'<li><span>{t}</span><b>{m(v)}</b></li>' for t, v in L) + '</ul>'
def works(n): return f'{n} ' + ('работа' if n == 1 else 'работы' if n < 5 else 'работ')
_or = round(cv('bathM2') * _P[OS]['area'])
SMETA_S = sec(f'Санузел {ar(OS)} м² в Пионерском: ориентир и итоговая смета',
  f'По ставке для {ar(OS)} м² выходит {ot(max(_or, cv("bathCap")))}. Это стартовый ориентир, он зависит только от площади. По смете выполненные работы стоили {pr(OS)}.',
  two(('Что вошло в смету объекта', rows(_top) + f'<details class="sm-m"><summary>Ещё {works(len(_more))} на {m(_sum(_more))}</summary>{rows(_more)}</details><p class="sm-t"><span>Итого за работы</span><span>{pr(OS)}</span></p>'),
      ('Как разместили сантехнику', ul('Угловая душевая на подиуме с линейным трапом', 'Унитаз слева от душевой, раковина справа', 'Под раковиной подвесная тумба с двумя ящиками', 'Стеклянное ограждение в чёрном профиле') + '<p style="margin-top:14px">Если нужна стиральная машина, место, воду и слив для неё закладываем до укладки плитки.</p>'))
  + fine(f'Материалы оплачивались отдельно. <a href="../obekty/{OS}/">Фото и этапы работ</a> · {REV}')) + '\n'
PLAN = sec('Совмещённый санузел или два помещения', 'От планировки зависят цена, срок и порядок работ.', TXT(tbl(['', 'Совмещённый санузел', 'Ванная и туалет отдельно'],
  [['Что внутри', 'Душ или ванна, унитаз и раковина в одном помещении', 'Ванная и туалет за разными дверями'],
   ['Работы', f'{ot(cv("bathCap"))}, ставка {rub(cv("bathM2"))}/м²', f'{ot(TWO)} за оба помещения'],
   ['Срок', 'от 3 недель', 'от 4 недель'],
   ['Чем удобно', 'Проще найти место для стиральной машины и хранения', 'Ванной и туалетом можно пользоваться одновременно'],
   ['Что учесть', 'Если помещения сейчас раздельные, объединение нужно согласовать', 'Стены остаются на месте, объединение согласовывать не нужно']]))
  + fine('Нужно отремонтировать одно помещение из двух: <a href="remont-vannoj.html">ремонт ванной</a> · <a href="remont-tualeta.html">ремонт туалета</a>')) + '\n'

VANNAILI = sec('Ванна или душ: что выбрать', 'Решить это нужно до начала работ: от выбора зависят разводка, гидроизоляция и основание.', TXT(tbl(['', 'Ванна', 'Душ с трапом'],
  [['Кому подходит', 'Семьям с детьми и тем, кто любит принимать ванну', 'Тем, кому важны свободное место и удобный вход'],
   ['Основание', 'Обычный ровный пол', 'Поддон или подиум с уклоном к трапу'], ['Гидроизоляция', 'Пол и стены у ванны', 'Вся душевая зона'],
   ['Стоимость работ', 'Ниже: нет подиума и трапа', 'Выше: добавляются подиум, трап и ограждение'],
   ['Что проверить на замере', 'Размер ванны, место подключения воды и слива', 'Высоту подключения к канализации, место для трапа и уклона']]))
  + '<p style="margin-top:18px;max-width:820px"><b>Можно ли сделать душ вровень с полом?</b> Это зависит от высоты подключения к канализации, места для трапа и нужного уклона. Проверим на замере. Если высоты не хватает, делаем душевую на подиуме, как в примерах ниже.</p>') + '\n'
def big3(i, n=4): return rows(sorted(_P[i]['smeta'], key=lambda r: -r[1])[:n])
PRIMER_V = sec('Две ванные с душем: фото и сметы', 'Обе суммы указаны за выполненные работы, материалы оплачивались отдельно.',
  two((f'Ботаника, {ar(OV)} м², {dn(OV)} — {pr(OV)}', f'<p>Душевой поддон в строительном исполнении с линейным трапом, плитка под мрамор и дерево, стеклянное ограждение.</p><p style="margin:12px 0 4px"><b>Крупные позиции сметы</b></p>{big3(OV)}<p style="margin-top:14px"><a href="../obekty/{OV}/#smeta">Вся смета и фото ванной на Ботанике</a></p>'),
      (f'Дом на Ясной, {ar(OY)} м² — {pr(OY)}', f'<p>Душевая на подиуме 0,9 м² с линейным трапом, подвесной унитаз, раковина с тумбой и место для стиральной машины.</p><p style="margin:12px 0 4px"><b>Крупные позиции сметы</b></p>{big3(OY)}<p style="margin-top:14px"><a href="../obekty/{OY}/#smeta">Вся смета и фото ванной на Ясной</a></p>'))
  + fine(f'Стартовая цена считается по площади, а смета — по перечню работ. Для {ar(OV)} м² ориентир — {rub(cv("bathCap"))}, это минимальный заказ. <a href="../blog/skolko-stoit-remont-vannoj-ekaterinburg.html">Из чего складывается цена ремонта ванной</a> · {REV}')) + '\n'

# ---------- прайс: подробные расчёты по площади ----------
_nm = {S28: 'Студия', K42: 'Квартира с отдельной спальней', D58: 'Двухкомнатная', T78: 'Трёхкомнатная'}
def npos(i): n = sum(not x.startswith('#') for x in _P[i]['smetaFull']); return f'{n} позиц' + ('ия' if n % 10 == 1 and n % 100 != 11 else 'ии' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'ий')
for i in _nm:
    if not _P[i].get('estimate') or m(sum(F(str(v)) for _, v in _P[i]['smeta'])) != pr(i): raise SystemExit(f'{i}: статус расчёта или сумма не сходятся')
SMETY = sec('Подробные сметы для квартир 28, 42, 58 и 78 м²', 'Это расчётные примеры для новостроек с предчистовой отделкой, а не завершённые ремонты. Суммы указаны за работы без материалов.',
  '<div class="calc c4">' + ''.join(f'<div><small>{n}, {ar(i)} м²</small><b style="font-size:22px">{pr(i)}</b><span>{npos(i)}</span><a href="{u(i)}">Открыть смету</a></div>' for i, n in _nm.items()) + '</div>'
  + f'<p style="margin-top:18px"><b>Выполненный ремонт:</b> квартира {ar(O67)} м², {dn(O67)}, {pr(O67)} за работы. <a href="obekty/{O67}/#smeta">Смета этой квартиры</a></p>'
  + '<p style="margin-top:10px"><b>Как проверить смету.</b> Сверьте исходное состояние квартиры, объём каждой работы и расценку: их произведение даёт сумму строки. Отдельно оплачиваются материалы, их доставка и подъём, мебель и техника. <a href="#sravnenie-smet">Как сравнить две сметы</a></p><p style="margin-top:10px">Цены по типу квартиры: <a href="remont-studii.html">студия</a> · <a href="remont-odnokomnatnoj-kvartiry.html">ремонт однокомнатной квартиры</a> · <a href="remont-dvuhkomnatnoj-kvartiry.html">двухкомнатная</a> · <a href="remont-trehkomnatnoj-kvartiry.html">трёхкомнатная</a>. <a href="uslugi/">Все услуги</a></p>').replace('<section class="blk">', '<section class="blk" id="smety">', 1) + '\n'

# ---------- однокомнатная: смета 42 м² рядом со сравнением для 38 м² ----------
AFTER_ODN = sec('Чем смета 42 м² отличается от примера 38 м²', 'Это разные квартиры и разные способы расчёта. Обе суммы указаны за работы без материалов.', TXT(tbl(['', 'Ориентир под ключ, 38 м²', 'Подробная смета, 42 м²'],
  [['Работы', f'<a href="./#calc=turnkey&amp;l=1k&amp;a=38">{ot(work("turnkey", 38))}</a>', f'<a href="{u(K42)}">{pr(K42)}</a>'],
   ['Планировка', 'Типовая однокомнатная', 'Кухня-гостиная 19,2 м² и отдельная спальня 12,6 м²'],
   ['Исходное состояние', 'Без отделки, с черновыми работами', 'Предчистовая: стяжка, штукатурка стен и основные линии электрики готовы'],
   ['Как посчитано', f'Площадь × {rub(cv("cap"))}/м²', f'{npos(K42)} с объёмами и расценками']]))) + '\n'

# ---------- капитальный: объём демонтажа определяем после осмотра ----------
KAP_LEAD = 'Для вторичного жилья со старой проводкой, трубами и неровными стенами. На замере решаем, что снимать, а что можно сохранить: исправные трубы, проводку и крепкое основание менять не обязательно.'
REPLS = {
 KAP: [('Для квартир во вторичном жилье, где старая проводка, трубы и кривые стены. Снимаем всё до бетона и делаем квартиру заново, как новую.', KAP_LEAD),
       ('При капитальном меняем всю инженерию: проводку, трубы, иногда стяжку. Косметический ремонт обновляет только отделку и не трогает коммуникации.', 'При капитальном меняем изношенные проводку и трубы, выравниваем стены и пол, если нужно — делаем новую стяжку. Объём определяем после осмотра. Косметический ремонт обновляет только отделку и не трогает коммуникации.')],
}
FAQ_V = ('Делаете душевую без поддона?', 'Да, если позволяют высота подключения к канализации, место для трапа и нужный уклон. Проверяем это на замере. Если высоты не хватает, делаем душевую на подиуме.')
def faq(p, s, warn):
    if p == VAN:
        q, t = FAQ_V; s, n = re.subn(rf'(<summary>{re.escape(q)}</summary><p>).*?(</p>)', lambda x: x[1] + t + x[2], s, flags=re.S)
        if n != 1: warn.append(f'{p}: вопрос «{q}» — найдено {n}')
    return s

# ---------- список услуг: сначала квартира целиком, потом отдельные помещения ----------
GROUPS = (('kvartira', 'Ремонт всей квартиры', 'Не знаете, какой тариф подходит? <a href="../ceny.html">Сравните тарифы и цены</a>.', ('remont-pod-klyuch', 'remont-v-novostrojke', 'remont-white-box', 'remont-vtorichki', 'kapitalnyj-remont', 'kosmeticheskij-remont', 'dizajnerskij-remont')),
          ('pomeshcheniya', 'Ремонт отдельных помещений', 'Ванная, санузел, туалет, кухня или одна комната. Цена указана за работы в помещении.', ('remont-vannoj', 'remont-sanuzla', 'remont-tualeta', 'remont-kuhni', 'remont-komnaty')))
def services(p, s, warn):
    c = {x[1]: x[0] for x in re.finditer(r'<a class="card" href="([\w-]+)\.html">.*?</a>', s, re.S)}
    need = [x for g in GROUPS for x in g[3]]
    if sorted(c) != sorted(need): warn.append(f'{p}: карточки услуг не совпадают со списком: {set(c) ^ set(need)}'); return s
    sm = next(x for x in _P[OS]['photos'] if '6ivot' in x['src'])['sm'].lstrip('/')
    c['remont-sanuzla'] = re.sub(r'src="[^"]*"', f'src="/{sm}"', c['remont-sanuzla'], count=1)
    new = ''.join(f'<section class="more" id="{i}" style="border:0;padding-top:0;scroll-margin-top:100px"><h2>{h}</h2><p style="margin:8px 0 20px">{t}</p><div class="cards">' + ''.join(c[x] for x in L) + '</div></section>\n' for i, h, t, L in GROUPS)
    new = re.sub(r'src="/img/stranicy/([\w]+(?:-(?!sm)[\w]+)*)\.webp"', lambda x: f'src="/img/stranicy/{x[1]}-sm.webp"' if os.path.exists(f'img/stranicy/{x[1]}-sm.webp') else x[0], new)      # уменьшенные копии фото
    a, b = s.index('<section class="more"'), s.index('<div data-sm="portfolio"')
    return s[:a] + new + s[b:]

BLOCKS = {
 VAN: [('raschet43', 'before', '<section class="blk"><h2>Что входит в ремонт ванной под ключ</h2>', CALC[VAN]), ('vannaili', 'before', '<section class="blk"><h2>Сколько стоит ремонт ванной под ключ</h2>', VANNAILI), ('primer', 'before', '<div data-sm="portfolio"', PRIMER_V)],
 SAN: [('raschet43', 'before', '<section class="blk"><h2>Сколько стоит ремонт санузла под ключ</h2>', CALC[SAN]), ('plan', 'before', '<section class="blk"><h2>Сколько стоит ремонт санузла под ключ</h2>', PLAN), ('primer', 'before', '<div data-sm="portfolio"', SMETA_S)],
 KEY: [('raschet43', 'before', '<section class="blk"><h2>Сколько стоит ремонт под ключ</h2>', CALC[KEY])],
 CENY: [('smety', 'before', '<section class="blk" style="border:0;padding-top:0"><div class="tw"><table class="ptbl"><thead><tr><th>Вид ремонта</th>', SMETY)],
}
