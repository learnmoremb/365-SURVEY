"""
isiNdebele wording (Zimbabwe), keyed by the exact English text it replaces.

Kept in step with shona.py: the same keys in the same order, and tests.py fails
if the two drift apart. To correct a translation, change the right-hand side only.

Choices made throughout:
* The respectful plural (lina/-lu) for the respondent; the rating scale answers
  in the first person ("Ngenelisekile").
* "load shedding", "depot", "SMS" and similar words stay as people say them.
  "Fault" is given with a short gloss that does not hint at the answer to E5.
* \\u00ad is a soft hyphen: invisible, but lets a long word break in the narrow
  rating columns.
"""

MONTHS = ["Zibandlela", "Nhlolanja", "Mbimbitho", "Mabasa", "Nkwenkwezi", "Nhlangula",
          "Ntulikazi", "Ncwabakazi", "Mpandula", "Mfumfu", "Lwezi", "Mpalakazi"]

NDEBELE = {
    '2026 Stakeholder Satisfaction Survey':
        'Uhlolo Lokweneliseka Kwabaphathelene le-ZESA 2026',
    'Thank you for taking part. ZESA has gone 365 days without load shedding, and we want to know how we are doing on everything else. This survey takes about 8 minutes. Your answers are confidential and will be reported only in combined form. Taking part is voluntary, and your answers will not affect your supply or account. Results will shape our priorities in 2027. The survey closes on 31 January 2027.':
        'Siyabonga ngokuphathiseka kwenu. I-ZESA isiqede insuku ezingama-365 kungela i-load shedding, njalo sifuna ukwazi ukuthi senza njani kwezinye inhlelo zethu. Lolu hlolo luthatha imizuzwa engaba ngu-8. Izimpendulo zenu zigcinwa ziyimfihlo, njalo zizabikwa zihlanganiswe lezabanye. Ukuphathiseka kungokuzikhethela kwenu, njalo impendulo zenu kaziyikuphazamisa amagetsi enu loba i-account yenu. Okuzaphuma kuzasinceda ukukhetha esizakuqakathekisa ngo-2027. Uhlolo luzavalwa ngomhla ka-31 Zibandlela 2027.',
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
    'City or town where you are located':
        'Idolobho elikulo',
    'Choose from the list or type your town.':
        'Khethani kumbe libhale idolobho lenu.',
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
    'How often power is interrupted (frequency)':
        'Ukuthi amagetsi acima kangaki',
    'How long interruptions last (duration)':
        'Ukuthi amagetsi athatha isikhathi esingakanani engakabuyi',
    'Quality of supply, for example voltage dips, surges and flickering':
        'Ubuhle bamagetsi, isibonelo ukwehla kumbe ukukhuphuka kwamandla awo, lokuphazima kwezibane',
    'How planned maintenance interruptions are managed':
        'Indlela esiphatha ngayo ukucinywa kwamagetsi okuhleliweyo ngesikhathi sokulungisa',
    'Fault reporting and restoration':
        'Ukubika ama-fault lokubuyiselwa kwamagetsi',
    'Ease of reporting a fault':
        'Ubulula bokubika i-fault',
    'Speed with which our team responded':
        'Ukuphangisa kwabasebenzi bethu ukufika',
    'Time taken to restore your power':
        'Isikhathi esasithatha ukubuyisela amagetsi enu',
    'Professionalism and courtesy of the technical crews':
        'Ubungcitshi lenhlonipho yabasebenzi abalungisa amagetsi',
    'Whether we kept you updated until power was restored':
        'Ukuthi sasilazisa okwakusenzeka kwaze kwabuya amagetsi',
    'Communication and information':
        'Ukukhulumisana lolwazi',
    'Advance notice of planned outages':
        'Ukulazisa kusesekhona isikhathi mayelana lokucinywa kwamagetsi okuhleliweyo',
    'Information and updates about faults':
        'Ulwazi lezindaba esilinika zona mayelana lama-fault',
    'Information that helps you tell load shedding from a fault':
        'Ulwazi olulinceda ukwahlukanisa i-load shedding le-fault',
    'Clarity and accuracy of our messages':
        'Ukucaca lobuqotho bemilayezo yethu',
    'The channels we use (SMS, WhatsApp, radio, social media, website)':
        'Izindlela esizisebenzisayo (SMS, WhatsApp, irediyo, social media, iwebhusayithi)',
    'Customer service and contact':
        'Ukusizwa kwabathengi lokuthintana lathi',
    'Ease of contacting us (call centre, WhatsApp, social media, depot)':
        'Ubulula bokuthintana lathi (call centre, WhatsApp, social media, depot)',
    'Courtesy and respect shown by staff':
        'Imikhuba emihle lenhlonipho yabasebenzi bethu',
    'Staff knowledge and ability to help':
        'Ulwazi lwabasebenzi lokukwazi kwabo ukulisiza',
    'Whether your issue was resolved the first time':
        'Ukuthi inkinga yenu yalungiswa ngokokuqala nxa liyibika',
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
    'Reliability of your meter and token system':
        'Ukuthembeka kwemitha yenu lohlelo lwama-token',
    'How we handled your billing or meter queries':
        'Indlela esaphatha ngayo imibuzo yenu mayelana lamabhili kumbe imitha',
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
    'Meter installation, upgrade or relocation service':
        'Umsebenzi wokufaka, ukuntshintsha kumbe ukususa imitha',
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
    'Action against vandalism, theft and illegal connections':
        'Amanyathelo esiwathathayo ekonakaliseni lekwebeni kwezakhiwo, lokuxhunywa kwamagetsi okungekho emthethweni',
    'Value, trust and image':
        'Ukufaneleka kwentengo, ukuthembeka lesithunzi sethu',
    'Value for money for the service you receive':
        'Ukufanelana komsebenzi elithola wona lemali eliyibhadalayo',
    'Trust in ZESA to deliver what it promises':
        'Ukuthemba ukuthi i-ZESA yenza lokho ekuthembisayo',
    'Honesty and transparency in how we communicate':
        'Ukukhuluma kwethu iqiniso lokwenza izinto obala',
    'How much we care about customers like you':
        'Ukukhathalela kwethu abathengi abanjengani',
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
    'How likely are you to recommend us to a friend or business associate?':
        'Lingancoma yini kumngane kumbe elenza laye ibhizinesi ukuthi asebenze lathi?',
    'Not at all likely':
        'Hatshi lakancane',
    'Extremely likely':
        'Yebo, kakhulu',
    'Additional questions for business, industrial, mining and agricultural customers':
        'Eminye imibuzo yabathengi bamabhizinesi, izimboni, izimayini lezolimo',
    'Use the standard scale for items 1 to 5.':
        'Sebenzisani isilinganiso esingaphansi lapha ezintweni 1 kusiya ku-5.',
    'Your operations':
        'Ukusebenza kwebhizinesi lenu',
    'Responsiveness of your account manager or dedicated contact (N/A if none)':
        'Ukuphangisa ukulisabela kwe-account manager kumbe umuntu okhethelwe ukulisiza (N/A nxa engekho)',
    'Power quality for your equipment and processes':
        'Ubuhle bamagetsi asebenziswa yimitshini lemisebenzi yenu',
    'Our handling of planned outages affecting your operations':
        'Indlela esiphatha ngayo ukucinywa kwamagetsi okuhleliweyo okuphazamisa umsebenzi wenu',
    'Support for your energy projects, for example captive power and net metering (N/A if none)':
        'Ukusekelwa kwezinhlelo zenu zamagetsi, isibonelo ukuzenzela amagetsi le-net metering (N/A nxa kungekho)',
    'Support during critical periods, such as the irrigation season or production peaks':
        'Ukusekelwa ngezikhathi eziqakathekileyo, ezinjengesikhathi sokuchelela kumbe sokukhiqiza okunengi',
    'What did an hour without power cost your business over the past year?':
        'Emnyakeni odlulileyo, ihola elilodwa kungelamagetsi lalilahlekisela ibhizinesi lenu imali engakanani?',
    'Under US$100':
        'Ngaphansi kwe-US$100',
    'US$100–500':
        'US$100–500',
    'US$501–2,000':
        'US$501–2,000',
    'Over US$2,000':
        'Ngaphezu kwe-US$2,000',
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
    'How likely are you to recommend us as a partner or service provider?':
        'Lingancoma yini kwabanye ukuthi basebenze lathi kumbe basizwe yithi?',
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
    'Do you know the difference between load shedding and a fault?':
        'Liyawazi umehluko phakathi kwe-load shedding le-fault?',
    'Yes, clearly':
        'Yebo, ngokucacileyo',
    'Somewhat':
        'Kancane',
    'No':
        'Hatshi',
    'Your last interruption was a sudden outage after a storm, with no notice. Was it:':
        'Ake sithi amagetsi enu avele acima ngemva kwesiphepho, kungelasaziso. Kwakuyi:',
    'Load shedding':
        'Load shedding',
    'A fault':
        'Fault (ukonakala kwamagetsi)',
    'Planned maintenance':
        'Umsebenzi wokulungisa ohleliweyo',
    'Not sure':
        'Kangilaqiniso',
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
    'Facebook':
        'Facebook',
    'X':
        'X',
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
    'Some questions still need an answer. They are marked below.':
        'Kulemibuzo engakaphendulwa. Itshengisiwe ngezansi.',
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
    'Start typing your city or town':
        'Qalani ukubhala idolobho lenu',
    'Your answer':
        'Impendulo yenu',
    'I did not apply in the last 12 months – mark all N/A':
        'Kangifakanga isicelo ezinyangeni ezingu-12 ezedlulileyo – fakani N/A kukho konke',
    'This survey is for people aged 18 and over. Thank you for your interest; choosing “Close survey” will end it here.':
        'Lolu hlolo ngolwabantu abaleminyaka eli-18 kusiya phezulu. Siyabonga ngokuba lesifiso; nxa likhetha “Valani uhlolo” luzaphelela lapha.',
    'Choose one option.':
        'Khethani impendulo eyodwa.',
    'Please specify.':
        'Chazani.',
    'Please specify “Other”.':
        'Chazani ukuthi “Okunye” kuyini.',
    'Select exactly 3.':
        'Khethani ezintathu kuphela.',
    'Select at least 1.':
        'Khethani okukodwa loba ngaphezulu.',
    'Choose or type your town.':
        'Khethani kumbe libhale idolobho lenu.',
    'Choose your depot or type it in.':
        'Khethani i-depot yenu kumbe liyibhale.',
    'This question needs an answer.':
        'Lumbuzo udinga impendulo.',
    'Rate every row (choose N/A where it does not apply).':
        'Phendulani umugqa ngamunye (khethani N/A lapho okungaliphathi khona).',
    'Choose a number on the scale.':
        'Khethani inombolo esilinganisweni.',
    'Choose Yes or No.':
        'Khethani Yebo kumbe Hatshi.',
    'Enter a valid email address, for example name@example.com.':
        'Bhalani i-email eqondileyo, isibonelo ibizo@example.com.',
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
    'Our journey this year':
        'Uhambo lwethu kulumnyaka',
    'Start survey':
        'Qalisani uhlolo',
    'Before you start':
        'Lingakaqalisi',
    'Email address':
        'I-email yenu',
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
    'We have already received a response for this email address. We use one response per person. Thank you for your time.':
        'Sesiyitholile impendulo evela kule email. Umuntu ngamunye uphendula kanye kuphela. Siyabonga ngesikhathi senu.',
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
    'Customer care':
        'Ukusizwa kwabathengi',
    'Dial 704 for the ZETDC Contact Centre: faults and enquiries':
        'Fonelani u-704 ku-ZETDC Contact Centre: ama-fault lemibuzo',
    'Maintenance':
        'Ukulungisa',
    'Crews keeping lines and equipment in good order':
        'Abasebenzi abagcina izintambo lemitshini kusesimeni esihle',
    'Distribution':
        'Ukuhanjiswa kwamagetsi',
    'Taking power from the grid to homes and businesses':
        'Ukuhambisa amagetsi emizini lemabhizinesini',
    'Generation':
        'Ukwenziwa kwamagetsi',
    'Hydro, thermal and solar plants powering Zimbabwe':
        'Izindawo ezenza amagetsi ngamanzi, ngamalahle langelanga eZimbabwe',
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
    '1 question left on this page': 'Kusele umbuzo o-1 kuleli khasi',
    '{n} questions left on this page': 'Kusele imibuzo engu-{n} kuleli khasi',
}
