#!/usr/bin/env python3
"""Фид для Яндекс Вебмастера, категория «Исполнители»: /feed.xml
Запуск из корня сайта: python3 tools/build_feed.py. Цены и опыт править здесь."""
import os, html, json, re
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
S = 'https://domilia.ru/'
E = lambda t: html.escape(str(t), quote=False)
YEARS = 15
d = open('assets/data.js', encoding='utf-8').read(); d = json.loads(d[d.index('{'):d.rindex('}') + 1])
RATING = (d.get('rating') or {}).get('value') or '5'
REVIEWS = max(int((d.get('rating') or {}).get('count') or 0), len(d.get('reviews') or []))
# id, название, страница, картинка, цена от, описание
OFFERS = [
 ('kluch', 'Домилия: ремонт квартиры под ключ', 'uslugi/remont-pod-klyuch.html', 'img/stranicy/uslugi-index-7l3iz.webp', 13900, 'Ремонт квартир под ключ, от 13 900 ₽ за м²'),
 ('kap', 'Домилия: капитальный ремонт квартиры', 'uslugi/kapitalnyj-remont.html', 'img/stranicy/uslugi-index-j9krb.webp', 14900, 'Капитальный ремонт квартир, от 14 900 ₽ за м²'),
 ('new', 'Домилия: ремонт в новостройке', 'uslugi/remont-v-novostrojke.html', 'img/stranicy/uslugi-index-dgprn.webp', 9900, 'Ремонт квартир в новостройках, от 9 900 ₽ за м²'),
 ('des', 'Домилия: дизайнерский ремонт', 'uslugi/dizajnerskij-remont.html', 'img/stranicy/uslugi-index-bms4k.webp', 19900, 'Дизайнерский ремонт квартир, от 19 900 ₽ за м²'),
 ('cosm', 'Домилия: косметический ремонт', 'uslugi/kosmeticheskij-remont.html', 'img/stranicy/uslugi-index-hletb.webp', 4900, 'Косметический ремонт квартир, от 4 900 ₽ за м²'),
 ('bath', 'Домилия: ремонт ванной под ключ', 'uslugi/remont-vannoj.html', 'img/stranicy/uslugi-index-0vxrd.webp', 149000, 'Ремонт ванной комнаты под ключ'),
 ('sanuzel', 'Домилия: ремонт санузла под ключ', 'uslugi/remont-sanuzla.html', 'img/33529504.webp', 149000, 'Ремонт совмещённого санузла под ключ'),
 ('wc', 'Домилия: ремонт туалета под ключ', 'uslugi/remont-tualeta.html', 'img/33529507.webp', 89000, 'Ремонт туалета под ключ'),
 ('proekt', 'Домилия: дизайн-проект квартиры', 'dizajn-proekt.html', 'img/stranicy/uslugi-index-6646x.webp', 1500, 'Дизайн-проект квартиры, от 1 500 ₽ за м²'),
 ('studio', 'Домилия: ремонт студии', 'remont-studii.html', 'img/stranicy/uslugi-remont-pod-klyuch-0vgdj.webp', 120000, 'Ремонт квартир-студий'),
 ('k1', 'Домилия: ремонт однокомнатной квартиры', 'remont-odnokomnatnoj-kvartiry.html', 'img/stranicy/uslugi-remont-pod-klyuch-3mygm.webp', 120000, 'Ремонт однокомнатных квартир'),
 ('k2', 'Домилия: ремонт двухкомнатной квартиры', 'remont-dvuhkomnatnoj-kvartiry.html', 'img/stranicy/uslugi-remont-pod-klyuch-6388p.webp', 120000, 'Ремонт двухкомнатных квартир'),
 ('k3', 'Домилия: ремонт трёхкомнатной квартиры', 'remont-trehkomnatnoj-kvartiry.html', 'img/stranicy/index-19uf3.webp', 120000, 'Ремонт трёхкомнатных квартир'),
 ('evro', 'Домилия: ремонт евротрёшки', 'remont-evrotreshki.html', 'img/stranicy/index-82dqj.webp', 300000, 'Ремонт евротрёшек'),
 ('vtor', 'Домилия: ремонт квартиры во вторичке', 'uslugi/remont-vtorichki.html', 'img/stranicy/index-efkfm.webp', 14900, 'Ремонт вторичного жилья, от 14 900 ₽ за м²'),
 ('kuhnya', 'Домилия: ремонт кухни', 'uslugi/remont-kuhni.html', 'img/stranicy/index-135o1.webp', 120000, 'Ремонт кухни под ключ'),
 ('komnata', 'Домилия: ремонт комнаты', 'uslugi/remont-komnaty.html', 'img/stranicy/index-wgxpe.webp', 120000, 'Ремонт комнаты под ключ'),
 ('wbox', 'Домилия: ремонт в white box', 'uslugi/remont-white-box.html', 'img/stranicy/index-povhx.webp', 4900, 'Чистовой ремонт после white box, от 4 900 ₽ за м²'),
]
FLAT = ['kluch', 'kap', 'new', 'des', 'cosm', 'bath']
BATH = ['bath', 'sanuzel', 'wc']
SETS = [('home', 'Ремонт квартир в Екатеринбурге', '', FLAT + ['proekt']),
        ('ceny', 'Цены на ремонт квартир', 'ceny.html', FLAT + ['sanuzel', 'wc', 'proekt']),
        ('uslugi', 'Все услуги ремонта', 'uslugi/', FLAT + ['sanuzel', 'wc']),
        ('obekty', 'Наши объекты', 'obekty.html', FLAT),
        ('rajony', 'Ремонт квартир по районам Екатеринбурга', 'remont-kvartir-po-rajonam.html', FLAT)]
for oid, n, url, *_ in OFFERS:
    rel = BATH if oid in BATH else (['studio', 'k1', 'k2', 'k3', 'evro'] if oid in ('studio', 'k1', 'k2', 'k3', 'evro') else FLAT)
    SETS.append((oid + 'p', n.split(': ')[1].capitalize(), url, [oid] + [x for x in rel if x != oid][:4]))
for slug, nm in [('akademicheskij', 'Академический'), ('verh-isetskij', 'Верх-Исетский'), ('zheleznodorozhnyj', 'Железнодорожный'), ('kirovskij', 'Кировский'),
                 ('leninskij', 'Ленинский'), ('oktyabrskij', 'Октябрьский'), ('ordzhonikidzevskij', 'Орджоникидзевский'), ('chkalovskij', 'Чкаловский')]:
    SETS.append(('r' + slug.replace('-', ''), f'Ремонт квартир, {nm} район', f'remont-kvartir-{slug}.html', FLAT))
member = {}
for sid, *_, offs in SETS:
    for o in offs: member.setdefault(o, []).append(sid)
os.makedirs('img/feed', exist_ok=True)
for f in os.listdir('img/feed'): os.remove('img/feed/' + f)
out = []
for oid, name, url, img, price, desc in OFFERS:
    jp = f'img/feed/{oid}.jpg'
    im = Image.open(img).convert('RGB'); im.thumbnail((1200, 1200)); im.save(jp, quality=82)
    out.append(f'''      <offer id="{oid}">
        <name>{E(name)}</name>
        <url>{S}{url}</url>
        <price from="true">{price}</price>
        <currencyId>RUR</currencyId>
        <categoryId>11</categoryId>
        <set-ids>{','.join(member[oid])}</set-ids>
        <picture>{S}{jp}</picture>
        <description>{E(desc)}</description>
        <param name="Рейтинг">{RATING}</param>
        <param name="Число отзывов">{REVIEWS}</param>
        <param name="Годы опыта">{YEARS}</param>
        <param name="Регион">Екатеринбург</param>
        <param name="Конверсия">0</param>
      </offer>''')
sets = '\n'.join(f'''      <set id="{sid}">
        <name>{E(nm)}</name>
        <url>{S}{u}</url>
      </set>''' for sid, nm, u, _ in SETS)
xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<yml_catalog date="2026-12-11T13:30">
  <shop>
    <name>Домилия</name>
    <company>Домилия</company>
    <url>{S}</url>
    <currencies>
      <currency id="RUR" rate="1"/>
    </currencies>
    <categories>
      <category id="1">Исполнитель</category>
      <category id="11" parentId="1">Ремонт и строительство</category>
    </categories>
    <sets>
{sets}
    </sets>
    <offers>
{chr(10).join(out)}
    </offers>
  </shop>
</yml_catalog>
'''
open('feed.xml', 'w', encoding='utf-8').write(xml)
print('feed.xml:', len(OFFERS), 'предложений,', len(SETS), 'сетов, рейтинг', RATING, 'отзывов', REVIEWS)
