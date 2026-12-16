"""
Positive ZESA headlines for the landing-page timeline (1 January to 31 December 2026).

Each entry was checked against the live article on 16 December 2026: the
headline is quoted as published and the date is the date shown on the page.
Add new entries only after the same check. Keep them in date order.

"image" names an illustration in static/survey/img/journey/ (without .svg).
To use a photo instead, drop it in that folder and give its file name with
the extension, for example "kariba.jpg".
"""
from datetime import date

YEAR = 2026

HEADLINES = [
    {"date": date(2026, 1, 31), "image": "bulb", "source": "ZimCelebs",
     "title": "ZESA records 41 days without load shedding",
     "url": "https://www.zimcelebsofficial.com/news/zesa-records-41-days-without-load-shedding"},
    {"date": date(2026, 2, 19), "image": "solar", "source": "Green Building Africa",
     "title": "Glovers Solar Park commissions 10.8MW Phase 1 plant in Midlands, Zimbabwe",
     "url": "https://www.greenbuildingafrica.co.za/glovers-solar-park-commissions-10-8mw-phase-1-plant-in-midlands-zimbabwe/"},
    {"date": date(2026, 4, 21), "image": "pylon", "source": "Bulawayo24 / The Herald",
     "title": "Zimbabwe records 115 days without load shedding",
     "url": "https://bulawayo24.com/index-id-news-sc-national-byo-264097.html"},
    {"date": date(2026, 5, 11), "image": "voice", "source": "NewZimbabwe.com",
     "title": "‘No more electricity load shedding beyond 2026’, says ZESA Group CEO",
     "url": "https://www.newzimbabwe.com/no-more-electricity-load-shedding-beyond-2026-says-zesa-group-ceo/"},
    {"date": date(2026, 6, 29), "image": "dam", "source": "NewsDay",
     "title": "Kariba powers Zim as load-shedding eases",
     "url": "https://www.newsday.co.zw/local-news/article/200057751/kariba-powers-zim-as-load-shedding-eases"},
    {"date": date(2026, 8, 2), "image": "winter", "source": "The Sunday Mail",
     "title": "Zim records two-decade milestone by keeping lights on throughout winter",
     "url": "https://www.heraldonline.co.zw/zim-records-two-decade-milestone-by-keeping-lights-on-throughout-winter/"},
    {"date": date(2026, 8, 19), "image": "growth", "source": "The Herald",
     "title": "Zim electricity generation surges 21pc in Q1",
     "url": "https://www.heraldonline.co.zw/zim-electricity-generation-surges-21pc-in-q1/"},
    {"date": date(2026, 10, 28), "image": "calendar", "source": "The Herald",
     "title": "Zim nears one year without load-shedding",
     "url": "https://www.heraldonline.co.zw/zim-nears-one-year-without-load-shedding/"},
    {"date": date(2026, 12, 4), "image": "pylon", "source": "The Herald",
     "title": "Zimbabwe nears full year without power cuts",
     "url": "https://www.heraldonline.co.zw/zimbabwe-nears-full-year-without-power-cuts/"},
    {"date": date(2026, 12, 4), "image": "bulb", "source": "263Chat",
     "title": "Zimbabwe Load Shedding Falls to Near Zero",
     "url": "https://www.263chat.com/zimbabwe-load-shedding-falls-to-near-zero"},
    {"date": date(2026, 12, 13), "image": "milestone", "source": "Bulawayo24 / SABC",
     "title": "Zimbabwe goes full year without load shedding",
     "url": "https://bulawayo24.com/index-id-news-sc-local-byo-268277.html"},
]
