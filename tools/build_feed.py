#!/usr/bin/env python3
"""Фид услуг для Яндекс Вебмастера («Услуги и предложения в поиске»): /feed.xml
Запуск из корня сайта: python3 tools/build_feed.py. Цены править здесь."""
import os, html
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
S = 'https://domilia.ru/'
E = lambda t: html.escape(str(t), quote=False)
# id, категория, название, страница, картинка, цена от, единица, описание
OFFERS = [
 ('kluch', 1, 'Ремонт квартиры под ключ, цена за м²', 'uslugi/remont-pod-klyuch.html', 'img/stranicy/uslugi-index-7l3iz.webp', 13900, 'м²', 'Все черновые и чистовые работы, санузел, двери, уборка. Минимальный заказ 300 000 ₽. Цена в договоре, оплата по этапам, гарантия 3 года.'),
 ('kap', 1, 'Капитальный ремонт квартиры, цена за м²', 'uslugi/kapitalnyj-remont.html', 'img/stranicy/uslugi-index-j9krb.webp', 14900, 'м²', 'Вторичное жильё: демонтаж, новая проводка и трубы, выравнивание, чистовая отделка. Минимальный заказ 330 000 ₽. Гарантия 3 года.'),
 ('new', 1, 'Ремонт квартиры в новостройке, цена за м²', 'uslugi/remont-v-novostrojke.html', 'img/stranicy/uslugi-index-dgprn.webp', 9900, 'м²', 'Квартира без отделки или white box: стяжка, штукатурка, электрика, сантехника, чистовая отделка. Минимальный заказ 270 000 ₽.'),
 ('des', 1, 'Дизайнерский ремонт квартиры, цена за м²', 'uslugi/dizajnerskij-remont.html', 'img/stranicy/uslugi-index-bms4k.webp', 19900, 'м²', 'Ремонт по дизайн-проекту: сложные потолки, скрытые двери, подсветка, авторский надзор. Минимальный заказ 450 000 ₽.'),
 ('cosm', 1, 'Косметический ремонт квартиры, цена за м²', 'uslugi/kosmeticheskij-remont.html', 'img/stranicy/uslugi-index-hletb.webp', 4900, 'м²', 'Покраска или обои, напольные покрытия, потолки, двери без переноса коммуникаций. Минимальный заказ 120 000 ₽.'),
 ('bath', 2, 'Ремонт ванной комнаты под ключ', 'uslugi/remont-vannoj.html', 'img/stranicy/uslugi-index-0vxrd.webp', 149000, 'услуга', 'Демонтаж, гидроизоляция, разводка, плитка, инсталляция. От 3 недель, гарантия 3 года.'),
 ('sanuzel', 2, 'Ремонт совмещённого санузла под ключ', 'uslugi/remont-sanuzla.html', 'img/33529504.webp', 149000, 'услуга', 'Санузел 3–6 м²: разводка, гидроизоляция, плитка, инсталляция, место под стиральную машину. 39 900 ₽ за м².'),
 ('wc', 2, 'Ремонт туалета под ключ', 'uslugi/remont-tualeta.html', 'img/33529507.webp', 89000, 'услуга', 'Туалет 1–1,5 м²: замена труб, инсталляция, плитка, короб с люком. От 2 недель.'),
 ('proekt', 3, 'Дизайн-проект квартиры, цена за м²', 'dizajn-proekt.html', 'img/stranicy/uslugi-index-bms4k.webp', 1500, 'м²', 'Планировка, 3D-визуализация, чертежи для строителей. В подарок при капитальном и дизайнерском ремонте.'),
]
CATS = [(1, 'Ремонт квартир'), (2, 'Ремонт ванной и санузла'), (3, 'Дизайн интерьера')]
os.makedirs('img/feed', exist_ok=True)
out = []
for oid, cat, name, url, img, price, unit, desc in OFFERS:
    jp = f'img/feed/{oid}.jpg'
    im = Image.open(img).convert('RGB'); im.thumbnail((1200, 1200)); im.save(jp, quality=82)
    out.append(f'''    <offer id="{oid}" available="true">
      <name>{E(name)}</name>
      <url>{S}{url}</url>
      <price from="true">{price}</price>
      <currencyId>RUR</currencyId>
      <categoryId>{cat}</categoryId>
      <picture>{S}{jp}</picture>
      <description>{E(desc)}</description>
      <sales_notes>Замер и смета бесплатно, оплата по этапам</sales_notes>
      <param name="Единица">{unit}</param>
      <param name="Город">Екатеринбург</param>
    </offer>''')
xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<yml_catalog date="2026-12-11T12:00:00+03:00">
  <shop>
    <name>Домилия</name>
    <company>Домилия — ремонт квартир в Екатеринбурге</company>
    <url>{S}</url>
    <currencies><currency id="RUR" rate="1"/></currencies>
    <categories>
''' + '\n'.join(f'      <category id="{i}">{E(n)}</category>' for i, n in CATS) + '''
    </categories>
    <offers>
''' + '\n'.join(out) + '''
    </offers>
  </shop>
</yml_catalog>
'''
open('feed.xml', 'w', encoding='utf-8').write(xml)
print('feed.xml:', len(OFFERS), 'услуг')
