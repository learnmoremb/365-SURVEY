"""
Positive ZESA headlines for the landing-page timeline (1 January to 31 December 2026).

Each entry was checked against the live article on 16 December 2026: the
headline is quoted as published and the date is the date shown on the page.
Add new entries only after the same check. Keep them in date order.

"photo" names a picture in static/survey/img/journey/photos/ (without .jpg).
The current photos are free stand-ins for the concept demo (see CREDITS.md
there). ZESA's own photos replace them once the concept is approved.

THEMES fill the months that have no headline. They are not news items, so they
carry a month only, no day, and no link.
"""
from datetime import date

YEAR = 2026

HEADLINES = [
    {"date": date(2026, 1, 31), "photo": "meter", "source": "ZimCelebs",
     "title": "ZESA records 41 days without load shedding",
     "url": "https://www.zimcelebsofficial.com/news/zesa-records-41-days-without-load-shedding"},
    {"date": date(2026, 2, 19), "photo": "solar", "source": "Green Building Africa",
     "title": "Glovers Solar Park commissions 10.8MW Phase 1 plant in Midlands, Zimbabwe",
     "url": "https://www.greenbuildingafrica.co.za/glovers-solar-park-commissions-10-8mw-phase-1-plant-in-midlands-zimbabwe/"},
    {"date": date(2026, 4, 21), "photo": "lines-1", "source": "Bulawayo24 / The Herald",
     "title": "Zimbabwe records 115 days without load shedding",
     "url": "https://bulawayo24.com/index-id-news-sc-national-byo-264097.html"},
    {"date": date(2026, 5, 11), "photo": "kariba-rehab", "source": "NewZimbabwe.com",
     "title": "‘No more electricity load shedding beyond 2026’, says ZESA Group CEO",
     "url": "https://www.newzimbabwe.com/no-more-electricity-load-shedding-beyond-2026-says-zesa-group-ceo/"},
    {"date": date(2026, 6, 29), "photo": "kariba-wall", "source": "NewsDay",
     "title": "Kariba powers Zim as load-shedding eases",
     "url": "https://www.newsday.co.zw/local-news/article/200057751/kariba-powers-zim-as-load-shedding-eases"},
    {"date": date(2026, 8, 2), "photo": "lines-2", "source": "The Sunday Mail",
     "title": "Zim records two-decade milestone by keeping lights on throughout winter",
     "url": "https://www.heraldonline.co.zw/zim-records-two-decade-milestone-by-keeping-lights-on-throughout-winter/"},
    {"date": date(2026, 8, 19), "photo": "substation", "source": "The Herald",
     "title": "Zim electricity generation surges 21pc in Q1",
     "url": "https://www.heraldonline.co.zw/zim-electricity-generation-surges-21pc-in-q1/"},
    {"date": date(2026, 10, 28), "photo": "pylon", "source": "The Herald",
     "title": "Zim nears one year without load-shedding",
     "url": "https://www.heraldonline.co.zw/zim-nears-one-year-without-load-shedding/"},
    {"date": date(2026, 12, 4), "photo": "kariba-sunset", "source": "The Herald",
     "title": "Zimbabwe nears full year without power cuts",
     "url": "https://www.heraldonline.co.zw/zimbabwe-nears-full-year-without-power-cuts/"},
    {"date": date(2026, 12, 4), "photo": "kariba-lake", "source": "263Chat",
     "title": "Zimbabwe Load Shedding Falls to Near Zero",
     "url": "https://www.263chat.com/zimbabwe-load-shedding-falls-to-near-zero"},
    {"date": date(2026, 12, 13), "photo": "kariba-town", "source": "Bulawayo24 / SABC",
     "title": "Zimbabwe goes full year without load shedding",
     "url": "https://bulawayo24.com/index-id-news-sc-local-byo-268277.html"},
    # From NewsDay's Facebook post of 16 December 2026, supplied for the demo.
    # No article link yet: add "url" once the newsday.co.zw link is confirmed.
    {"date": date(2026, 12, 16), "photo": "cable-theft", "source": "NewsDay",
     "title": "Two Chivhu men jailed 10 years each for stealing Zesa copper cable"},
]

THEMES = [
    {"date": date(2026, 3, 15), "photo": "customer-care", "title": "Customer care",
     "blurb": "Dial 704 for the ZETDC Contact Centre: faults and enquiries"},
    {"date": date(2026, 7, 15), "photo": "maintenance", "title": "Maintenance",
     "blurb": "Crews keeping lines and equipment in good order"},
    {"date": date(2026, 9, 15), "photo": "distribution", "title": "Distribution",
     "blurb": "Taking power from the grid to homes and businesses"},
    {"date": date(2026, 11, 15), "photo": "generation", "title": "Generation",
     "blurb": "Hydro, thermal and solar plants powering Zimbabwe"},
]
