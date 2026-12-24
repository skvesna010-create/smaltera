# -*- coding: utf-8 -*-
"""Фактический адрес офиса — единственное место. Отсюда его берут карточка на kontakty.html, подвал всех страниц и JSON-LD.
Это не юридический адрес: тот меняется в админке (data.js → company.address) и сюда не относится."""
INDEX, CITY, REGION = '620144', 'Екатеринбург', 'Свердловская область'
STREET = 'ул. Фурманова, 109, офис 611'
TEL, GIS = '+79920014388', 'https://2gis.ru/ekaterinburg/firm/70000001118789671'
OPENS, CLOSES = '09:00', '21:00'      # часы приёма звонков, а не посещения офиса

nb = lambda t: t.replace('ул. ', 'ул.\u00a0').replace('офис ', 'офис\u00a0')
SHORT = nb(f'{CITY}, {STREET}'); FULL = nb(f'{INDEX}, {CITY}, {STREET}')
CALLS = 'Звонки ежедневно с 9:00 до 21:00'
ADDRESS = {'@type': 'PostalAddress', 'postalCode': INDEX, 'addressCountry': 'RU', 'addressRegion': REGION, 'addressLocality': CITY, 'streetAddress': STREET}
CONTACT = {'@type': 'ContactPoint', 'telephone': TEL, 'hoursAvailable': {'@type': 'OpeningHoursSpecification',
           'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], 'opens': OPENS, 'closes': CLOSES}}
CARD = (f'<div class="box" id="office"><small>Офис ДОМИЛИИ</small><b class="big">{FULL}</b><p>В офисе можно обсудить смету и подписать договор. Перед визитом позвоните, чтобы согласовать время встречи.</p>'
        f'<p class="of-l"><a href="tel:{TEL}">Позвонить и договориться о встрече</a><a href="{GIS}" target="_blank" rel="noopener">Открыть в 2ГИС</a></p></div>')
