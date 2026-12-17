"""
Shona wording, keyed by the exact English text it replaces.

To correct a translation, change the right-hand side only. If the English text
changes in questions.py, a template or survey.js, change the key here and in
ndebele.py to match; tests.py fails when a text shown to respondents has no entry.

Choices made throughout:
* The respectful plural (imi/-nyu) for the respondent; the rating scale answers
  in the first person ("Ndakagutsikana").
* "load shedding", "depot", "SMS" and similar words stay as people say them.
  "Fault" is given with a short gloss that does not hint at the answer to E5.
* \\u00ad is a soft hyphen: invisible, but lets a long word break in the narrow
  rating columns.
"""

MONTHS = ["Ndira", "Kukadzi", "Kurume", "Kubvumbi", "Chivabvu", "Chikumi",
          "Chikunguru", "Nyamavhuvhu", "Gunyana", "Gumiguru", "Mbudzi", "Zvita"]

SHONA = {
    # --- Title, introduction, consent ---------------------------------------
    "2026 Stakeholder Satisfaction Survey":
        "Ongororo Yekugutsikana Kwevanodyidzana neZESA 2026",
    "Thank you for taking part. ZESA has gone 365 days without load shedding, "
    "and we want to know how we are doing on everything else. This survey takes "
    "about 8 minutes. Your answers are confidential and will be reported only in "
    "combined form. Taking part is voluntary, and your answers will not affect "
    "your supply or account. Results will shape our priorities in 2027. The "
    "survey closes on 31 January 2027.":
        "Tinokutendai nekutora chikamu. ZESA yapedza mazuva 365 pasina load shedding, "
        "uye tinoda kuziva kuti tiri kuita sei pane zvimwe zvese. Ongororo iyi inotora "
        "maminitsi anenge 8. Mhinduro dzenyu dzichachengetwa dziri pakavanzika, uye "
        "dzichashumwa chete dzakabatanidzwa nedzevamwe. Kutora chikamu isarudzo yenyu, "
        "uye mhinduro dzenyu hadzikanganisi magetsi enyu kana account yenyu. "
        "Zvichabuda zvichatibatsira kusarudza zvatichakoshesa muna 2027. Ongororo "
        "ichavharwa musi wa31 Ndira 2027.",
    "I agree to take part and for my answers to be used for this purpose, in "
    "line with applicable data protection law.":
        "Ndinobvuma kutora chikamu uye kuti mhinduro dzangu dzishandiswe pachinangwa "
        "ichi, zvichitevedza mutemo wekuchengetedzwa kwemashoko evanhu.",

    # --- Rating scale ---------------------------------------------------------
    "Very dissatisfied": "Handina ku­gutsikana zvachose",
    "Dissatisfied": "Handina ku­gutsikana",
    "Neutral": "Pakati nepakati",
    "Satisfied": "Ndaka­gutsikana",
    "Very satisfied": "Ndaka­gutsikana zvikuru",
    "Not applicable / no experience": "Hazvindibati / handina ruzivo nazvo",
    "None": "Hapana",

    # --- Part A ---------------------------------------------------------------
    "About you": "Nezvenyu",
    "Age group": "Makore enyu ekuberekwa",
    "Under 18": "Pasi pemakore 18",
    "18–24": "18–24", "25–34": "25–34", "35–44": "35–44", "45–54": "45–54", "55–64": "55–64",
    "65 and over": "65 zvichikwira",
    "Prefer not to say": "Handidi kutaura",
    "City or town where you are located": "Guta kana taundi ramuri",
    "Choose from the list or type your town.":
        "Sarudzai pane zvakanyorwa kana kuti nyorai taundi renyu.",
    "Which ZESA depot/service centre services you?":
        "Ndeipi depot kana nzvimbo yebatsiro yeZESA inokushandirai?",
    "Choose from the list, or choose “Not listed” and type it in.":
        "Sarudzai pane zvakanyorwa, kana kuti sarudzai “Haipo pano” monyora zita rayo.",
    "Which best describes you?": "Ndezvipi zvinokutsanangurai zvakanyanya?",
    "Select one.": "Sarudzai chimwe chete.",
    "Customers": "Vatengi",
    "Other stakeholders": "Vamwe vanodyidzana neZESA",
    "Domestic": "Mutengi wepamba",
    "Agricultural": "Zvekurima",
    "Commercial": "Zvebhizinesi",
    "Mining": "Zvemigodhi",
    "Industrial": "Zvemafekitari",
    "Schools, clinics and other institutions": "Zvikoro, makiriniki nemamwe masangano",
    "Regulator": "Sangano rinoona nezvekutevedzwa kwemitemo (regulator)",
    "Supplier": "Vanotitengesera zvinhu kana mabasa (supplier)",
    "Media": "Vezvenhau",
    "Government department": "Bazi rehurumende",
    "Local authority": "Kanzuru",
    "Other (please specify)": "Zvimwe (nyorai kuti chii)",

    # --- Part B ---------------------------------------------------------------
    "Customer service standards": "Mabatirwo atinoita vatengi",
    "Thinking about the last 12 months, how satisfied are you with the "
    "following? Use the standard scale.":
        "Muchifunga nezvemwedzi 12 yapfuura, makagutsikana zvakadii nezvinotevera? "
        "Shandisai chiyero chiri pasi apa.",
    "Supply reliability": "Kuvimbika kwemagetsi",
    "Overall reliability of your electricity supply": "Kuvimbika kwemagetsi enyu pane zvese",
    "How often power is interrupted (frequency)": "Kuti magetsi anoenda kakawanda zvakadii",
    "How long interruptions last (duration)": "Kuti magetsi anotora nguva yakareba sei asati adzoka",
    "Quality of supply, for example voltage dips, surges and flickering":
        "Kunaka kwemagetsi acho, semuenzaniso kuderera kana kukwira kwesimba rawo, uye kubwaira kwemarambi",
    "How planned maintenance interruptions are managed":
        "Mafambisirwo atinoita kudzimwa kwemagetsi kwakarongwa kana pachigadziriswa",
    "Fault reporting and restoration": "Kumhan'ara mafault nekudzoswa kwemagetsi",
    "Ease of reporting a fault": "Kureruka kwekumhan'ara fault",
    "Speed with which our team responded": "Kukurumidza kwakaita vashandi vedu kuuya",
    "Time taken to restore your power": "Nguva yatakatora kudzosa magetsi enyu",
    "Professionalism and courtesy of the technical crews":
        "Hunyanzvi netsika dzevashandi vanogadzira magetsi",
    "Whether we kept you updated until power was restored":
        "Kukuzivisai kwataiita zvaiitika kusvika magetsi adzoka",
    "Communication and information": "Kutaurirana uye mashoko",
    "Advance notice of planned outages":
        "Kukuzivisai nguva ichiripo nezvekudzimwa kwemagetsi kwakarongwa",
    "Information and updates about faults": "Mashoko atinokupai nezvemafault uye pafambira basa",
    "Information that helps you tell load shedding from a fault":
        "Mashoko anokubatsirai kusiyanisa load shedding nefault",
    "Clarity and accuracy of our messages": "Kujeka uye chokwadi chemashoko edu",
    "The channels we use (SMS, WhatsApp, radio, social media, website)":
        "Nzira dzatinoshandisa (SMS, WhatsApp, redhiyo, social media, webhusaiti)",
    "Customer service and contact": "Kubatsirwa kwevatengi nekutibata",
    "Ease of contacting us (call centre, WhatsApp, social media, depot)":
        "Kureruka kwekutibata (call centre, WhatsApp, social media, depot)",
    "Courtesy and respect shown by staff": "Tsika neruremekedzo zvevashandi vedu",
    "Staff knowledge and ability to help": "Ruzivo rwevashandi uye kugona kwavo kukubatsirai",
    "Whether your issue was resolved the first time":
        "Kugadziriswa kwedambudziko renyu pamakangotaura kekutanga",
    "Waiting times at our offices or on the phone":
        "Nguva yamunomirira pamahofisi edu kana panhare",
    "How we handled any complaint you made": "Mabatiro atakaita zvichemo zvenyu",
    "Billing, metering and payments": "Mabhiri, mamita nekubhadhara",
    "Accuracy of your bills, tokens or statements":
        "Kururama kwemabhiri, matokeni kana masitatimendi enyu",
    "How easy bills and statements are to understand":
        "Kureruka kwekunzwisisa mabhiri nemasitatimendi",
    "Convenience of paying or buying tokens": "Kureruka kwekubhadhara kana kutenga matokeni",
    "Reliability of your meter and token system": "Kuvimbika kwemita yenyu nehurongwa hwematokeni",
    "How we handled your billing or meter queries":
        "Mabatiro atakaita mibvunzo yenyu nezvemabhiri kana mita",
    "New connections and services": "Kuiswa kwemagetsi matsva nemamwe mabasa",
    "Answer only if you applied in the last 12 months; otherwise select N/A.":
        "Pindurai chete kana makanyorera mumwedzi 12 yapfuura; kana musina, sarudzai N/A.",
    "Ease of the application process": "Kureruka kwekunyorera",
    "Clarity of the quotation and requirements": "Kujeka kwekotesheni nezvinodiwa",
    "Time taken to connect you": "Nguva yatakatora kukuisirai magetsi",
    "Meter installation, upgrade or relocation service":
        "Basa rekuisa, kuvandudza kana kutamisa mita",
    "Progress updates during your application":
        "Kukuzivisai kuti chikumbiro chenyu chasvika papi",
    "Safety and community": "Kuchengetedzeka nenharaunda",
    "Safety of our network in your area (poles, lines, transformers)":
        "Kuchengetedzeka kwezvivakwa zvedu munharaunda menyu (mapango, waya, matransformer)",
    "Information and awareness on electrical safety":
        "Dzidziso nemashoko ekuchengetedzeka panyaya dzemagetsi",
    "How we respond to dangerous situations such as fallen lines":
        "Matorero atinoita matanho panjodzi dzakadai sewaya dzemagetsi dzadonha",
    "Action against vandalism, theft and illegal connections":
        "Matanho atinotora pakuparadzwa nekubiwa kwezvivakwa, uye kubatanidzwa kwemagetsi zvisiri pamutemo",
    "Value, trust and image": "Kukosha, kuvimbika nechimiro chedu",
    "Value for money for the service you receive":
        "Kuenderana kwebasa ramunowana nemari yamunobhadhara",
    "Trust in ZESA to deliver what it promises": "Kuvimba kuti ZESA inoita zvainovimbisa",
    "Honesty and transparency in how we communicate":
        "Kutaura kwatinoita chokwadi uye pachena",
    "How much we care about customers like you": "Hanya yatinayo nevatengi vakaita semi",
    "Overall": "Pane zvese",
    "Overall, how satisfied are you with ZESA?":
        "Kana mukatarisa zvese, makagutsikana zvakadii neZESA?",
    "How well does our service meet your expectations?":
        "Basa redu rinosvika zvakadii pane zvamunotarisira?",
    "Far below": "Riri pasi zvikuru",
    "Far above": "Rinopfuura zvikuru",
    "Compared with last year, our service is:": "Tichienzanisa negore rapfuura, basa redu:",
    "Much worse": "Radzikira zvikuru",
    "Worse": "Radzikira",
    "The same": "Harina kuchinja",
    "Better": "Riri nani",
    "Much better": "Riri nani zvikuru",
    "How likely are you to recommend us to a friend or business associate?":
        "Mungakurudzira here shamwari kana wamunoita naye bhizinesi kuti ashande nesu?",
    "Not at all likely": "Kwete zvachose",
    "Extremely likely": "Hongu, zvikuru",

    # --- Part C ---------------------------------------------------------------
    "Additional questions for business, industrial, mining and agricultural customers":
        "Mimwe mibvunzo yevatengi vemabhizinesi, mafekitari, migodhi nekurima",
    "Use the standard scale for items 1 to 5.":
        "Shandisai chiyero chiri pasi apa pazvinhu 1 kusvika 5.",
    "Your operations": "Mashandiro ebhizinesi renyu",
    "Responsiveness of your account manager or dedicated contact (N/A if none)":
        "Kukurumidza kukupindurai kweaccount manager kana munhu akatarwa kukubatsirai (N/A kana asipo)",
    "Power quality for your equipment and processes":
        "Kunaka kwemagetsi anoshandiswa nemichina nemabasa enyu",
    "Our handling of planned outages affecting your operations":
        "Mafambisirwo atinoita kudzimwa kwemagetsi kwakarongwa kunokanganisa basa renyu",
    "Support for your energy projects, for example captive power and net metering (N/A if none)":
        "Rutsigiro pazvirongwa zvenyu zvemagetsi, semuenzaniso kuzvigadzirira magetsi nenet metering (N/A kana pasina)",
    "Support during critical periods, such as the irrigation season or production peaks":
        "Rutsigiro panguva dzakakosha, dzakadai senguva yekudiridza kana yekugadzira zvakawanda",
    "What did an hour without power cost your business over the past year?":
        "Mugore rapfuura, awa imwe isina magetsi yaidyira bhizinesi renyu marii?",
    "Under US$100": "Pasi peUS$100",
    "US$100–500": "US$100–500",
    "US$501–2,000": "US$501–2,000",
    "Over US$2,000": "Kupfuura US$2,000",
    "How did you mainly deal with interruptions?":
        "Ndeipi nzira huru yamaishandisa kana magetsi aenda?",
    "Generator": "Jenareta",
    "Solar or battery": "Sora kana bhatiri",
    "Reduced operations": "Taideredza basa",
    "Other (specify)": "Zvimwe (nyorai kuti chii)",

    # --- Part D ---------------------------------------------------------------
    "Use the standard scale.": "Shandisai chiyero chiri pasi apa.",
    "Working with ZESA": "Kushanda neZESA",
    "The working relationship between your organisation and ZESA":
        "Kushandirana kwesangano renyu neZESA",
    "Timeliness and accuracy of the information we provide":
        "Kubuda nenguva uye kururama kwemashoko atinokupai",
    "Transparency in our decisions and reporting":
        "Kuita zvinhu pachena pazvisarudzo zvedu nemishumo yedu",
    "How quickly we respond to your requests and correspondence":
        "Kukurumidza kwatinoita kupindura zvikumbiro netsamba dzenyu",
    "How well we collaborate with you on shared issues and projects":
        "Kushandira pamwe kwatinoita nemi panyaya nezvirongwa zvatinogovana",
    "Our compliance with agreed standards, licence conditions or contracts (N/A if not relevant)":
        "Kutevedzera kwatinoita zviyero zvakabvumiranwa, zvinodiwa nemarezinesi kana zvibvumirano (N/A kana zvisingakubatii)",
    "Ease of dealing with us, for example procurement, payments, access to information and meetings":
        "Kureruka kwekushanda nesu, semuenzaniso pakutenga zvinhu, kubhadhara, kuwana mashoko nemisangano",
    "Our contribution to the community and the economy":
        "Zvatinobatsira nazvo nharaunda neupfumi hwenyika",
    "How likely are you to recommend us as a partner or service provider?":
        "Mungakurudzira here vamwe kuti vashande nesu kana kuti vabatsirwe nesu?",

    # --- Part E ---------------------------------------------------------------
    "Your views": "Maonero enyu",
    "What is the one thing we do well that we should keep doing?":
        "Ndechipi chinhu chimwe chete chatinoita zvakanaka chatinofanira kuramba tichiita?",
    "What is the one thing we must improve in 2027?":
        "Ndechipi chinhu chimwe chete chatinofanira kuvandudza muna 2027?",
    "Which of these should be our top three priorities for 2027?":
        "Pane izvi, ndezvipi zvitatu zvatinofanira kukoshesa zvakanyanya muna 2027?",
    "Faster fault response": "Kukurumidza kuuya kuzogadzira mafault",
    "Better fault communication": "Kuzivisa zviri nani nezvemafault",
    "Fewer interruptions": "Kuderedza kuenda kwemagetsi",
    "Better quality of supply": "Magetsi ane simba rakanaka, risingachinje-chinje",
    "Billing and token services": "Zvemabhiri nematokeni",
    "Faster new connections": "Kukurumidza kuisira vanhu magetsi matsva",
    "Customer service at depots": "Mabatirwo evatengi kumadepot",
    "Safety": "Kuchengetedzeka",
    "Tariffs and value for money": "Mitengo yemagetsi uye kuenderana kwayo nebasa",
    "Renewable and captive power support":
        "Rutsigiro rwemagetsi ezuva nemamwe asingaperi, uye ekuzvigadzirira",
    "Other": "Zvimwe",
    "Do you know the difference between load shedding and a fault?":
        "Munoziva here musiyano uri pakati peload shedding nefault?",
    "Yes, clearly": "Hongu, zvakajeka",
    "Somewhat": "Zvishoma",
    "No": "Kwete",
    "Your last interruption was a sudden outage after a storm, with no notice. Was it:":
        "Ngatiti magetsi enyu akangoerekana aenda mushure memvura ine mheni nemhepo, "
        "pasina kuziviswa. Zvaiva:",
    "Load shedding": "Load shedding",
    "A fault": "Fault (kukanganisika kwemagetsi)",
    "Planned maintenance": "Basa rekugadzirisa rakarongwa",
    "Not sure": "Handina chokwadi",
    "Which channels do you prefer for updates from us?":
        "Munoda kuwana mashoko edu nenzira dzipi?",
    "Select all that apply.": "Sarudzai zvese zvinokuenderai.",
    "SMS": "SMS", "WhatsApp": "WhatsApp", "Radio": "Redhiyo", "TV": "TV",
    "Facebook": "Facebook", "X": "X", "Email": "Email", "Website": "Webhusaiti",
    "Community meetings": "Misangano yenharaunda",
    "May we contact you about your feedback?":
        "Tingakubatai here nezvemaonero amatipa?",
    "If yes: name, phone or email (optional).":
        "Kana mati hongu: zita, nhare kana email (hamumanikidzwi).",
    "Yes": "Hongu",

    # --- Around the questions ---------------------------------------------------
    "Survey progress": "Pasvika ongororo",
    "Step": "Danho",
    "done": "rapera",
    "Standard scale": "Chiyero",
    "Some questions still need an answer. They are marked below.":
        "Pane mibvunzo isati yapindurwa. Yaratidzwa pasi apa.",
    "Back": "Dzokerai",
    "Next": "Enderai mberi",
    "Submit survey": "Tumirai mhinduro",
    "Change": "Chinjai",
    "Change your answer to:": "Chinjai mhinduro yenyu kumubvunzo uyu:",
    "Please specify": "Nyorai kuti chii",
    "Name": "Zita",
    "Phone": "Nhare",
    "These details are kept apart from your answers.":
        "Mashoko aya anochengetwa akasiyana nemhinduro dzenyu.",
    "Choose a depot or service centre": "Sarudzai depot kana nzvimbo yebatsiro",
    "Not listed – I'll type it in": "Haipo pano – ndichainyora",
    "Depot or service centre": "Depot kana nzvimbo yebatsiro",
    "Type your depot or service centre": "Nyorai depot kana nzvimbo yebatsiro yenyu",
    "Start typing your city or town": "Tangai kunyora guta kana taundi renyu",
    "Your answer": "Mhinduro yenyu",
    "I did not apply in the last 12 months – mark all N/A":
        "Handina kunyorera mumwedzi 12 yapfuura – isai N/A pane zvese",
    "This survey is for people aged 18 and over. Thank you for your interest; choosing “Close survey” will end it here.":
        "Ongororo iyi ndeyevanhu vane makore 18 zvichikwira. Tinotenda nekufarira kwenyu; "
        "mukasarudza “Vharai ongororo” inobva yaperera pano.",

    # --- Messages when an answer is missing ------------------------------------
    "Choose one option.": "Sarudzai mhinduro imwe chete.",
    "Please specify.": "Nyorai kuti chii.",
    "Please specify “Other”.": "Nyorai kuti “Zvimwe” zvacho chii.",
    "Select exactly 3.": "Sarudzai zvitatu chete.",
    "Select at least 1.": "Sarudzai chimwe chete kana zvinopfuura.",
    "Choose or type your town.": "Sarudzai kana kunyora taundi renyu.",
    "Choose your depot or type it in.": "Sarudzai depot yenyu kana kuinyora.",
    "This question needs an answer.": "Mubvunzo uyu unoda mhinduro.",
    "Rate every row (choose N/A where it does not apply).":
        "Pindurai mutsara wega wega (sarudzai N/A pane zvisingakubatii).",
    "Choose a number on the scale.": "Sarudzai nhamba pachiyero.",
    "Choose Yes or No.": "Sarudzai Hongu kana Kwete.",
    "Enter a valid email address, for example name@example.com.":
        "Nyorai email yakarurama, semuenzaniso zita@example.com.",
    "Tick the box to agree before you start.": "Isai chiratidzo mubhokisi kuti mabvuma musati matanga.",

    # --- Other pages --------------------------------------------------------------
    "Language": "Mutauro",
    "The survey closes on": "Ongororo ichavharwa musi wa",
    "The survey closed on": "Ongororo yakavharwa musi wa",
    "Privacy and data use": "Kuchengetedzwa nekushandiswa kwemashoko enyu",
    "Our journey this year": "Rwendo rwedu gore rino",
    "Start survey": "Tangai ongororo",
    "Before you start": "Musati matanga",
    "Email address": "Email yenyu",
    "Used only to make sure each person answers once. It is not stored with your answers.":
        "Inongoshandiswa kuona kuti munhu mumwe nemumwe apindura kamwe chete. Haichengetwi pamwe nemhinduro dzenyu.",
    "Consent:": "Mvumo:",
    "Read how we handle your data:": "Verengai mabatiro atinoita mashoko enyu:",
    "Thank you": "Tinotenda",
    "Thank you for your time.": "Tinotenda nenguva yenyu.",
    "Your answers are confidential and will be reported only in combined form. Results will shape our priorities in 2027.":
        "Mhinduro dzenyu dzichachengetwa dziri pakavanzika, uye dzichashumwa chete dzakabatanidzwa "
        "nedzevamwe. Zvichabuda zvichatibatsira kusarudza zvatichakoshesa muna 2027.",
    "Already taken part": "Makatotora chikamu",
    "You have already taken part.": "Makatotora chikamu kare.",
    "The most responses allowed from this device have already been received. If you have not taken part yet, please use another device.":
        "Mhinduro dzinobvumirwa kubva pafoni kana kombiyuta ino dzatokwana. Kana musati matora "
        "chikamu, ndapota shandisai imwe foni kana kombiyuta.",
    "We have already received a response for this email address. We use one response per person. Thank you for your time.":
        "Takatogamuchira mhinduro kubva paemail iyi. Munhu mumwe nemumwe anopindura kamwe chete. "
        "Tinotenda nenguva yenyu.",
    "Survey closed": "Ongororo yavharwa",
    "The survey has closed.": "Ongororo yavharwa.",
    "Thank you for your interest.": "Tinotenda nekufarira kwenyu.",
    "This survey is for people aged 18 and over, so it ends here. Thank you for your time.":
        "Ongororo iyi ndeyevanhu vane makore 18 zvichikwira, saka yaperera pano. Tinotenda nenguva yenyu.",
    "Return to the start page": "Dzokerai kupeji yekutanga",

    # Timeline cards written by ZESA. News headlines stay as they were published.
    "Customer care": "Kubatsirwa kwevatengi",
    "Dial 704 for the ZETDC Contact Centre: faults and enquiries":
        "Fonerai 704 kuZETDC Contact Centre: mafault nemibvunzo",
    "Maintenance": "Kugadzirisa",
    "Crews keeping lines and equipment in good order":
        "Vashandi vanochengetedza waya nemichina zviri pamamiriro akanaka",
    "Distribution": "Kuparadzirwa kwemagetsi",
    "Taking power from the grid to homes and businesses":
        "Kuendesa magetsi kudzimba nekumabhizinesi",
    "Generation": "Kugadzirwa kwemagetsi",
    "Hydro, thermal and solar plants powering Zimbabwe":
        "Magetsi emvura, emarasha neezuva anoshandiswa muZimbabwe",
}

# Texts survey.js writes into the page. {words in braces} are filled in there.
SHONA_JS = {
    "{n} of {max} selected": "Masarudza {n} pa{max}",
    "Saving…": "Tiri kuchengeta…",
    "Saved": "Zvachengetwa",
    "Not saved yet": "Hazvisati zvachengetwa",
    "{done} of {total} questions answered on this page": "Mapindura mibvunzo {done} pa{total} papeji ino",
    "{pct}% of the survey complete": "Mapedza {pct}% yeongororo",
    "Close survey": "Vharai ongororo",
    "1 question left on this page": "Kwasara mubvunzo 1 papeji ino",
    "{n} questions left on this page": "Kwasara mibvunzo {n} papeji ino",
}
