"""
isiNdebele wording (Zimbabwe), keyed by the exact English text it replaces.

Kept in step with shona.py: the same keys in the same order, and tests.py fails
if the two drift apart. To correct a translation, change the right-hand side only.

Choices made throughout:
* The respectful plural (lina/-lu) for the respondent; the rating scale answers
  in the first person ("Ngenelisekile").
* "load shedding", "depot", "SMS" and similar words stay as people say them.
* \\u00ad is a soft hyphen: invisible, but lets a long word break in the narrow
  rating columns.
"""

MONTHS = ["Zibandlela", "Nhlolanja", "Mbimbitho", "Mabasa", "Nkwenkwezi", "Nhlangula",
          "Ntulikazi", "Ncwabakazi", "Mpandula", "Mfumfu", "Lwezi", "Mpalakazi"]

NDEBELE = {
    '2026 Stakeholder Satisfaction Survey':
        'Uhlolo Lokweneliseka Kwabaphathelene le-ZESA 2026',
    'Thank you for taking part. ZESA Private Limited has gone 365 days without load shedding, and we want to know how we are doing on everything else. This survey takes about 8 minutes. Your answers are confidential and will be reported only in combined form. Taking part is voluntary, and your answers will not affect your supply or account. Results will shape our priorities in 2027. The survey closes on 31 January 2027.':
        'Siyabonga ngokuphathiseka kwenu. I-ZESA Private Limited isiqede insuku ezingama-365 kungela i-load shedding, njalo sifuna ukwazi ukuthi senza njani kwezinye inhlelo zethu. Lolu hlolo luthatha imizuzwa engaba ngu-8. Izimpendulo zenu zigcinwa ziyimfihlo, njalo zizabikwa zihlanganiswe lezabanye. Ukuphathiseka kungokuzikhethela kwenu, njalo impendulo zenu kaziyikuphazamisa amagetsi enu loba i-account yenu. Okuzaphuma kuzasinceda ukukhetha esizakuqakathekisa ngo-2027. Uhlolo luzavalwa ngomhla ka-31 Zibandlela 2027.',
    'I agree to take part and for my answers to be used for this purpose, in line with applicable data protection law.':
        'Ngiyavuma ukuphathiseka lokuthi izimpendulo zami zisebenziswe ngale njongo, kulandelwa umthetho wokuvikelwa kolwazi lwabantu.',
    'Very dissatisfied':
        'Kange\xadneli\xadsekanga lakancane',
    'Dissatisfied':
        'Kange\xadneli\xadsekanga',
    'Neutral':
        'Phakathi laphakathi',
    'Satisfied':
        'Ngene\xadlisekile',
    'Very satisfied':
        'Ngene\xadlisekile kakhulu',
    'Not applicable / no experience':
        'Kakungiphathi / kangilalwazi ngakho',
    'None':
        'Kakukho',
    'About you':
        'Mayelana lani',
    'Age group':
        'Iminyaka yenu',
    'Under 18':
        'Ngaphansi kweminyaka engu-18',
    '18–24':
        '18–24',
    '25–34':
        '25–34',
    '35–44':
        '35–44',
    '45–54':
        '45–54',
    '55–64':
        '55–64',
    '65 and over':
        '65 kusiya phezulu',
    'Prefer not to say':
        'Kangithandi ukutsho',
    'Which ZESA depot/service centre services you?':
        'Yiyiphi i-depot kumbe indawo yokusiza ye-ZESA elincedisayo?',
    'Choose from the list, or choose “Not listed” and type it in.':
        'Khethani ohlwini, kumbe likhethe “Kayikho lapha” beselibhala ibizo layo.',
    'Which best describes you?':
        'Lithenga amagetsi awani?',
    'Select one.':
        'Khethani okukodwa.',
    'Customers':
        'Abathengi',
    'Other stakeholders':
        'Abanye abaphathelene le-ZESA',
    'Domestic':
        'Lithenga awendlini',
    'Agricultural':
        'Ezilimo',
    'Commercial':
        'Ebhizinesi',
    'Mining':
        'Ezimayini',
    'Industrial':
        'E-industry',
    'Schools, clinics and other institutions':
        'Izikolo, amakliniki lezinye izinhlangano',
    'Regulator':
        'Inhlangano elawula ukulandelwa kwemithetho (regulator)',
    'Supplier':
        'Abasithengisela impahla kumbe imisebenzi (supplier)',
    'Media':
        'Abezindaba',
    'Government department':
        'Ingxenye kahulumende',
    'Local authority':
        'Ikhansili',
    'Other (please specify)':
        'Okunye (chazani)',
    'Customer service standards':
        'Indlela esiphatha ngayo abathengi',
    'Thinking about the last 12 months, how satisfied are you with the following? Use the standard scale.':
        'Nxa licabanga ngezinyanga ezingu-12 ezedlulileyo, lenelisekile kangakanani ngalokhu okulandelayo? Sebenzisani isilinganiso esingaphansi lapha.',
    'Supply reliability':
        'Ukuthembeka kwamagetsi',
    'Overall reliability of your electricity supply':
        'Ukuthembeka kwamagetsi enu jikelele',
    'When your power goes off, how long does it usually stay off?':
        'Nxa amagetsi enu ecima, ajwayele ukuthatha isikhathi esingakanani engakabuyi?',
    'Up to 3 hours':
        'Kuze kube ngamahola angu-3',
    '3–6 hours':
        'Amahola angu-3–6',
    '6–12 hours':
        'Amahola angu-6–12',
    '12–24 hours':
        'Amahola angu-12–24',
    '1–2 days':
        'Insuku ezingu-1–2',
    '3–5 days':
        'Insuku ezingu-3–5',
    'More than 5 days':
        'Okwedlula insuku ezingu-5',
    'Fault reporting and restoration':
        'Ukubika ama-fault lokubuyiselwa kwamagetsi',
    'Ease of reporting a fault':
        'Ubulula bokubika i-fault',
    'Response time: how quickly we came and restored your power':
        'Isikhathi sokuphendula: ukuphangisa kwethu ukufika lokubuyisela amagetsi enu',
    'Professionalism and courtesy of the technical crews':
        'Ubungcitshi lenhlonipho yabasebenzi abalungisa amagetsi',
    'Communication and information':
        'Ukukhulumisana lolwazi',
    'Advance notice of planned outages':
        'Ukulazisa kusesekhona isikhathi mayelana lokucinywa kwamagetsi okuhleliweyo',
    'Information and updates about faults':
        'Ulwazi lezindaba esilinika zona mayelana lama-fault',
    'Clarity and accuracy of our messages':
        'Ukucaca lobuqotho bemilayezo yethu',
    'Customer service and contact':
        'Ukusizwa kwabathengi lokuthintana lathi',
    'Ease of contacting us (call centre, WhatsApp, social media, depot)':
        'Ubulula bokuthintana lathi (call centre, WhatsApp, social media, depot)',
    'Staff knowledge and ability to help':
        'Ulwazi lwabasebenzi lokukwazi kwabo ukulisiza',
    'Waiting times at our offices or on the phone':
        'Isikhathi elilinda ngaso emahofisini ethu kumbe ocingweni',
    'How we handled any complaint you made':
        'Indlela esaziphatha ngayo izikhalazo zenu',
    'Billing, metering and payments':
        'Amabhili, amamitha lokubhadala',
    'Accuracy of your bills, tokens or statements':
        'Ukulunga kwamabhili, ama-token kumbe ama-statement enu',
    'How easy bills and statements are to understand':
        'Ubulula bokuzwisisa amabhili lama-statement',
    'Convenience of paying or buying tokens':
        'Ubulula bokubhadala kumbe ukuthenga ama-token',
    'New connections and services':
        'Ukufakelwa amagetsi amatsha lolunye usizo',
    'Answer only if you applied in the last 12 months; otherwise select N/A.':
        'Phendulani kuphela nxa lafaka isicelo ezinyangeni ezingu-12 ezedlulileyo; nxa kungenjalo, khethani N/A.',
    'Ease of the application process':
        'Ubulula bokufaka isicelo',
    'Clarity of the quotation and requirements':
        'Ukucaca kwe-quotation lalokho okudingekayo',
    'Time taken to connect you':
        'Isikhathi esasithatha ukulifakela amagetsi',
    'Progress updates during your application':
        'Ukulazisa ukuthi isicelo senu sesifike ngaphi',
    'Safety and community':
        'Ukuphepha lomphakathi',
    'Safety of our network in your area (poles, lines, transformers)':
        'Ukuphepha kwezakhiwo zethu zamagetsi endaweni yenu (izigxobo, izintambo, ama-transformer)',
    'Information and awareness on electrical safety':
        'Imfundiso lolwazi mayelana lokuzivikela engozini zamagetsi',
    'How we respond to dangerous situations such as fallen lines':
        'Indlela esisabela ngayo ezingozini ezinjengezintambo zamagetsi eziwileyo',
    'Value, trust and image':
        'Ukufaneleka kwentengo, ukuthembeka lesithunzi sethu',
    'Value for money for the service you receive':
        'Ukufanelana komsebenzi elithola wona lemali eliyibhadalayo',
    'Trust in ZESA to deliver what it promises':
        'Ukuthemba ukuthi i-ZESA yenza lokho ekuthembisayo',
    'Honesty and transparency in how we communicate':
        'Ukukhuluma kwethu iqiniso lokwenza izinto obala',
    'Overall':
        'Jikelele',
    'Overall, how satisfied are you with ZESA?':
        'Nxa likhangela konke, lenelisekile kangakanani nge-ZESA?',
    'How well does our service meet your expectations?':
        'Umsebenzi wethu ufinyelela kangakanani kulokho elikulindeleyo?',
    'Far below':
        'Ungaphansi kakhulu',
    'Far above':
        'Udlula kakhulu',
    'Compared with last year, our service is:':
        'Nxa siqathanisa lomnyaka odlulileyo, umsebenzi wethu:',
    'Much worse':
        'Wehle kakhulu',
    'Worse':
        'Wehlile',
    'The same':
        'Kawuguqukanga',
    'Better':
        'Ungcono',
    'Much better':
        'Ungcono kakhulu',
    'Additional questions for business, industrial, mining and agricultural customers':
        'Eminye imibuzo yabathengi bamabhizinesi, izimboni, izimayini lezolimo',
    'Use the standard scale for items 1 to 5.':
        'Sebenzisani isilinganiso esingaphansi lapha ezintweni 1 kusiya ku-5.',
    'Your operations':
        'Ukusebenza kwebhizinesi lenu',
    'Responsiveness of your account manager or dedicated contact (N/A if none)':
        'Ukuphangisa ukulisabela kwe-account manager kumbe umuntu okhethelwe ukulisiza (N/A nxa engekho)',
    'Power supply quality':
        'Ubuhle bamagetsi esililethela wona',
    'Our handling of planned outages affecting your operations':
        'Indlela esiphatha ngayo ukucinywa kwamagetsi okuhleliweyo okuphazamisa umsebenzi wenu',
    'Support for your energy projects, for example captive power and net metering (N/A if none)':
        'Ukusekelwa kwezinhlelo zenu zamagetsi, isibonelo ukuzenzela amagetsi le-net metering (N/A nxa kungekho)',
    'Support during critical periods, such as the irrigation season or production peaks':
        'Ukusekelwa ngezikhathi eziqakathekileyo, ezinjengesikhathi sokuchelela kumbe sokukhiqiza okunengi',
    'How did you mainly deal with interruptions?':
        'Yiyiphi indlela enkulu elaliyisebenzisa nxa amagetsi ecimile?',
    'Generator':
        'Ijeneretha',
    'Solar or battery':
        'Amagetsi elanga (solar) kumbe ibhetri',
    'Reduced operations':
        'Sanciphisa umsebenzi',
    'Other (specify)':
        'Okunye (chazani)',
    'Use the standard scale.':
        'Sebenzisani isilinganiso esingaphansi lapha.',
    'Working with ZESA':
        'Ukusebenza le-ZESA',
    'The working relationship between your organisation and ZESA':
        'Ubuhlobo bokusebenza phakathi kwenhlangano yenu le-ZESA',
    'Timeliness and accuracy of the information we provide':
        'Ukufika ngesikhathi lokulunga kolwazi esilinika lona',
    'Transparency in our decisions and reporting':
        'Ukwenza izinto obala ezinqumweni lemibikweni yethu',
    'How quickly we respond to your requests and correspondence':
        'Ukuphangisa kwethu ukuphendula izicelo lezincwadi zenu',
    'How well we collaborate with you on shared issues and projects':
        'Ukusebenzisana kwethu lani ezindabeni lezinhlelweni esihlanganyela kuzo',
    'Our compliance with agreed standards, licence conditions or contracts (N/A if not relevant)':
        'Ukulandela kwethu imilinganiso evunyelwene ngayo, lokho okufunwa yilayisense kumbe izivumelwano (N/A nxa kungaliphathi)',
    'Ease of dealing with us, for example procurement, payments, access to information and meetings':
        'Ubulula bokusebenza lathi, isibonelo ekuthengeni impahla, ekubhadaleni, ekutholeni ulwazi lemihlanganweni',
    'Our contribution to the community and the economy':
        'Esikunikela emphakathini lakumnotho welizwe',
    'Your views':
        'Imibono yenu',
    'What is the one thing we do well that we should keep doing?':
        'Yiyiphi into eyodwa esiyenza kuhle okumele siqhubeke siyenza?',
    'What is the one thing we must improve in 2027?':
        'Yiyiphi into eyodwa okumele siyenze ngcono ngo-2027?',
    'Which of these should be our top three priorities for 2027?':
        'Kulokhu, yiziphi izinto ezintathu okumele siziqakathekise kakhulu ngo-2027?',
    'Faster fault response':
        'Ukuphangisa ukuza ukulungisa ama-fault',
    'Better fault communication':
        'Ukwazisa kangcono mayelana lama-fault',
    'Fewer interruptions':
        'Ukwehlisa ukucima kwamagetsi',
    'Better quality of supply':
        'Amagetsi alamandla azinzileyo',
    'Billing and token services':
        'Amabhili lama-token',
    'Faster new connections':
        'Ukuphangisa ukufakela abantu amagetsi amatsha',
    'Customer service at depots':
        'Ukuphathwa kwabathengi kuma-depot',
    'Safety':
        'Ukuphepha',
    'Tariffs and value for money':
        'Intengo yamagetsi lokufanelana kwayo lomsebenzi',
    'Renewable and captive power support':
        'Ukusekelwa kwamagetsi elanga lawokuzenzela',
    'Other':
        'Okunye',
    'No':
        'Hatshi',
    'Which channels do you prefer for updates from us?':
        'Lithanda ukuthola izindaba zethu ngaziphi izindlela?',
    'Select all that apply.':
        'Khethani konke okulifaneleyo.',
    'SMS':
        'SMS',
    'WhatsApp':
        'WhatsApp',
    'Radio':
        'Irediyo',
    'TV':
        'TV',
    'Newspapers':
        'Amaphephandaba',
    'Facebook':
        'Facebook',
    'X':
        'X',
    'TikTok':
        'TikTok',
    'LinkedIn':
        'LinkedIn',
    'Email':
        'Email',
    'Website':
        'Iwebhusayithi',
    'Community meetings':
        'Imihlangano yomphakathi',
    'May we contact you about your feedback?':
        'Singaphinda sikhulume lani yini mayelana lemibono elisinike yona?',
    'If yes: name, phone or email (optional).':
        'Nxa lithi yebo: ibizo, ucingo kumbe i-email (kakuphoqwa).',
    'Yes':
        'Yebo',
    'Survey progress':
        'Lapho uhlolo olufike khona',
    'Step':
        'Isinyathelo',
    'done':
        'siphelile',
    'Standard scale':
        'Isilinganiso',
    'You may skip any question you would rather not answer, except those marked *.':
        'Lingatshiya loba yiwuphi umbuzo elingafuni ukuwuphendula, ngaphandle kwalabo abalophawu *.',
    'Some questions still need an answer. They are marked below.':
        'Kulemibuzo engakaphendulwa. Itshengisiwe ngezansi.',
    'Choose an answer to “Which best describes you?” and the questions for you will appear below.':
        'Khethani impendulo embuzweni othi “Yikuphi okulichaza kangcono?”, imibuzo yenu izavela ngezansi.',
    'Back':
        'Buyelani emuva',
    'Next':
        'Qhubekani',
    'Submit survey':
        'Thumelani izimpendulo',
    'Change':
        'Ntshintshani',
    'Change your answer to:':
        'Ntshintshani impendulo yenu kulumbuzo:',
    'Please specify':
        'Chazani',
    'Name':
        'Ibizo',
    'Phone':
        'Ucingo',
    'These details are kept apart from your answers.':
        'Lolu lwazi lugcinwa lwehlukene lezimpendulo zenu.',
    'Choose a depot or service centre':
        'Khethani i-depot kumbe indawo yokusiza',
    "Not listed – I'll type it in":
        'Kayikho lapha – ngizayibhala',
    'Depot or service centre':
        'I-depot kumbe indawo yokusiza',
    'Type your depot or service centre':
        'Bhalani i-depot kumbe indawo yokusiza yenu',
    'Your answer':
        'Impendulo yenu',
    'I did not apply in the last 12 months – mark all N/A':
        'Kangifakanga isicelo ezinyangeni ezingu-12 ezedlulileyo – fakani N/A kukho konke',
    'This survey is for people aged 18 and over. Thank you for your interest; choosing “Close survey” will end it here.':
        'Lolu hlolo ngolwabantu abaleminyaka eli-18 kusiya phezulu. Siyabonga ngokuba lesifiso; nxa likhetha “Valani uhlolo” luzaphelela lapha.',
    'Choose one option.':
        'Khethani impendulo eyodwa.',
    'This question needs an answer.':
        'Lumbuzo udinga impendulo.',
    'Select up to 3.':
        'Khethani okungadluli kokuthathu.',
    'Choose a number on the scale.':
        'Khethani inombolo esilinganisweni.',
    'Enter a valid email address or mobile number, for example name@example.com or 0772 123 456.':
        'Bhalani i-email kumbe inombolo yefoni eqondileyo, isibonelo ibizo@example.com kumbe 0772 123 456.',
    'Tick the box to agree before you start.':
        'Fakani uphawu ebhokisini ukutshengisa ukuthi liyavuma lingakaqalisi.',
    'Language':
        'Ulimi',
    'The survey closes on':
        'Uhlolo luzavalwa ngomhla',
    'The survey closed on':
        'Uhlolo lwavalwa ngomhla',
    'Privacy and data use':
        'Ukuvikelwa lokusebenziswa kolwazi lwenu',
    'Start survey':
        'Qalisani uhlolo',
    'Before you start':
        'Lingakaqalisi',
    'Email address or mobile number':
        'I-email kumbe inombolo yefoni',
    'Used only to make sure each person answers once. It is not stored with your answers.':
        'Isebenziswa kuphela ukubona ukuthi umuntu ngamunye uphendula kanye kuphela. Kayigcinwa lezimpendulo zenu.',
    'Consent:':
        'Imvume:',
    'Read how we handle your data:':
        'Bukani indlela esiphatha ngayo ulwazi lwenu:',
    'Thank you':
        'Siyabonga',
    'Thank you for your time.':
        'Siyabonga ngesikhathi senu.',
    'Your answers are confidential and will be reported only in combined form. Results will shape our priorities in 2027.':
        'Izimpendulo zenu zigcinwa ziyimfihlo, njalo zizabikwa zihlanganiswe lezabanye kuphela. Okuzaphuma kuzasinceda ukukhetha esizakuqakathekisa ngo-2027.',
    'Already taken part':
        'Selike laphendula',
    'You have already taken part.':
        'Selike laphendula kade.',
    'The most responses allowed from this device have already been received. If you have not taken part yet, please use another device.':
        'Izimpendulo ezivumelekileyo ezivela kule foni kumbe ikhompyutha sezigcwele. Nxa lingakaphenduli, sebenzisani enye ifoni kumbe ikhompyutha.',
    'We have already received a response for this email address or mobile number. We use one response per person. Thank you for your time.':
        'Sesiyitholile impendulo evela kule email kumbe inombolo yefoni. Umuntu ngamunye uphendula kanye kuphela. Siyabonga ngesikhathi senu.',
    'Survey closed':
        'Uhlolo luvaliwe',
    'The survey has closed.':
        'Uhlolo seluvaliwe.',
    'Thank you for your interest.':
        'Siyabonga ngokuba lesifiso.',
    'This survey is for people aged 18 and over, so it ends here. Thank you for your time.':
        'Lolu hlolo ngolwabantu abaleminyaka eli-18 kusiya phezulu, ngakho luphelela lapha. Siyabonga ngesikhathi senu.',
    'Return to the start page':
        'Buyelani ekhasini lokuqala',
}

# Texts survey.js writes into the page. {words in braces} are filled in there.
NDEBELE_JS = {
    '{n} of {max} selected': 'Likhethe {n} kwezingu-{max}',
    'Saving…': 'Siyagcina…',
    'Saved': 'Kugciniwe',
    'Not saved yet': 'Kakukagcinwa',
    '{done} of {total} questions answered on this page': 'Imibuzo ephendulweyo {done} kweyi-{total} kuleli khasi',
    '{pct}% of the survey complete': 'Seliqede {pct}% yohlolo',
    'Close survey': 'Valani uhlolo',
    '1 required question left on this page':
        'Kusele umbuzo o-1 okumele uphendulwe kulelikhasi',
    '{n} required questions left on this page':
        'Kusele imibuzo engu-{n} okumele iphendulwe kulelikhasi',
}
