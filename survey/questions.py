"""
The questionnaire, copied from "2026 Stakeholder Satisfaction Survey
Questionnaire and Index Method". "[Company name]" is replaced with ZESA.

Question types (named after their Google Forms equivalents):
  radio      Multiple choice: exactly one option
  checkbox   Checkboxes: `min` / `max` limits are enforced and shown
  dropdown   Dropdown with a write-in fallback
  short      Short answer, one line
  paragraph  Paragraph, several lines
  grid       Multiple choice grid on the standard 1-5 + N/A scale
  linear     Linear scale (e.g. 0-10) with end labels
"""

# --- Standard rating scale -------------------------------------------------
SCALE = [
    ("1", "Very dissatisfied"),
    ("2", "Dissatisfied"),
    ("3", "Neutral"),
    ("4", "Satisfied"),
    ("5", "Very satisfied"),
    ("NA", "Not applicable / no experience"),
]

INTRO = (
    "Thank you for taking part. ZESA (Private) Limited has gone 365 days without load shedding, "
    "and we want to know how we are doing on everything else. This survey takes "
    "about 8 minutes. Your answers are confidential and will be reported only in "
    "combined form. Taking part is voluntary, and your answers will not affect "
    "your supply or account. Results will shape our priorities in 2027. The "
    "survey closes on 31 January 2027."
)

CONSENT = (
    "I agree to take part and for my answers to be used for this purpose, in "
    "line with applicable data protection law."
)

# --- Depots (ZESA Customer Service Centres document) ------------------------
DEPOTS = [
    ("Harare Region", ["CBD", "Borrowdale", "Mabvuku", "Ruwa", "Makoni", "Zengeza",
                       "Mabelreign", "Kuwadzana", "Warren Park", "Waterfalls",
                       "Southerton", "Glenview"]),
    ("Eastern Region", ["Rusape", "Nyanga", "Mutare Urban", "Mutare Environs",
                        "Chimanimani", "Chipinge", "Middle Sabbi", "Chiredzi",
                        "Masvingo Urban", "Masvingo Environs", "Mashava", "Gutu",
                        "Rutenga"]),
    ("Northern Region", ["Bindura", "Concession", "Mt Darwin", "Mvurwi", "Centenary",
                         "Marondera", "Bromley", "Mutoko", "Juru", "Kadoma", "Chegutu",
                         "Beatrice", "Norton", "Chinhoyi", "Mutorashanga", "Mhangura",
                         "Karoi", "Kariba"]),
    ("Southern Region", ["Gweru Urban", "Gweru Environs", "Kwekwe", "Redcliff",
                         "Zvishavane", "Mataga", "Shurugwi", "Chivhu", "Mvuma",
                         "Nkayi", "Gokwe", "Nembudziya"]),
    ("Western Region", ["Western Area", "Byo Environs", "Plumtree", "Maphisa",
                        "Tsholotsho Sub Depot", "Gwanda", "Esigodini", "Filabusi",
                        "Beitbridge", "Turk Mine", "Hwange", "Binga", "Vic Falls",
                        "Lupane Sub Depot"]),
]

# Suggestions for A2; anyone can still type their own town.
TOWNS = sorted([
    "Harare", "Bulawayo", "Chitungwiza", "Mutare", "Gweru", "Epworth", "Kwekwe",
    "Kadoma", "Masvingo", "Chinhoyi", "Marondera", "Norton", "Chegutu", "Bindura",
    "Ruwa", "Beitbridge", "Redcliff", "Victoria Falls", "Hwange", "Rusape",
    "Chiredzi", "Kariba", "Karoi", "Chipinge", "Gokwe", "Shurugwi", "Zvishavane",
    "Gwanda", "Plumtree", "Lupane", "Binga", "Nyanga", "Mutoko", "Mt Darwin",
    "Murehwa", "Chivhu", "Mvuma", "Gutu", "Esigodini", "Filabusi", "Beatrice",
    "Concession", "Mvurwi", "Centenary", "Mhangura", "Chimanimani", "Mashava",
])

# --- A4 options and the three respondent types ------------------------------
CUSTOMER_TYPES = [
    ("domestic", "Domestic"),
    ("agricultural", "Agricultural"),
    ("commercial", "Commercial"),
    ("mining", "Mining"),
    ("industrial", "Industrial"),
    ("institution", "Schools, clinics and other institutions"),
]
STAKEHOLDER_TYPES = [
    ("regulator", "Regulator"),
    ("supplier", "Supplier"),
    ("media", "Media"),
    ("government", "Government department"),
    ("local_authority", "Local authority"),
    ("other", "Other (please specify)"),
]

# "Business, industrial, mining and agricultural customers also go to Part C."
BUSINESS = {"agricultural", "commercial", "mining", "industrial"}
CUSTOMERS = {k for k, _ in CUSTOMER_TYPES}

SEGMENTS = {
    "domestic": {"label": "Domestic customer", "sections": ["A", "B", "E"]},
    "business": {"label": "Business customer", "sections": ["A", "B", "C", "E"]},
    "stakeholder": {"label": "Stakeholder", "sections": ["A", "D", "E"]},
}


def segment_for(a4_value):
    """Map an A4 answer to one of the three respondent types."""
    if a4_value in BUSINESS:
        return "business"
    if a4_value in CUSTOMERS:
        return "domestic"
    if a4_value:
        return "stakeholder"
    return None


def route_for(a4_value):
    seg = segment_for(a4_value)
    return SEGMENTS[seg]["sections"] if seg else ["A", "B", "C", "D", "E"]


# --- Sections ----------------------------------------------------------------
LAST_12 = ("Thinking about the last 12 months, how satisfied are you with the "
           "following? Use the standard scale.")

SECTIONS = {
    "A": {
        "title": "About you",
        "audience": "All respondents",
        "questions": [
            {"id": "A1", "type": "radio", "label": "Age group",
             "options": [("under18", "Under 18"), ("18-24", "18–24"), ("25-34", "25–34"),
                         ("35-44", "35–44"), ("45-54", "45–54"), ("55-64", "55–64"),
                         ("65+", "65 and over"), ("pnts", "Prefer not to say")],
             "stop": "under18"},
            {"id": "A2", "type": "dropdown", "label": "City or town where you are located",
             "help": "Choose from the list or type your town.", "suggest": TOWNS},
            {"id": "A3", "type": "depot",
             "label": "Which ZESA depot/service centre services you?",
             "help": "Choose from the list, or choose “Not listed” and type it in."},
            {"id": "A4", "type": "radio", "label": "Which best describes you?",
             "help": "Select one.",
             "groups": [("Customers", CUSTOMER_TYPES), ("Other stakeholders", STAKEHOLDER_TYPES)],
             "other": "other", "route": True},
        ],
    },
    "B": {
        "title": "Customer service standards",
        "audience": "Customers",
        "intro": LAST_12,
        "questions": [
            {"id": "B1", "type": "grid", "label": "Supply reliability", "items": [
                "Overall reliability of your electricity supply",
                "How often power is interrupted (frequency)",
                "How long interruptions last (duration)",
                "Quality of supply, for example voltage dips, surges and flickering",
                "How planned maintenance interruptions are managed"]},
            {"id": "B2", "type": "grid", "label": "Fault reporting and restoration", "items": [
                "Ease of reporting a fault",
                "Speed with which our team responded",
                "Time taken to restore your power",
                "Professionalism and courtesy of the technical crews",
                "Whether we kept you updated until power was restored"]},
            {"id": "B3", "type": "grid", "label": "Communication and information", "items": [
                "Advance notice of planned outages",
                "Information and updates about faults",
                "Information that helps you tell load shedding from a fault",
                "Clarity and accuracy of our messages",
                "The channels we use (SMS, WhatsApp, radio, social media, website)"]},
            {"id": "B4", "type": "grid", "label": "Customer service and contact", "items": [
                "Ease of contacting us (call centre, WhatsApp, social media, depot)",
                "Courtesy and respect shown by staff",
                "Staff knowledge and ability to help",
                "Whether your issue was resolved the first time",
                "Waiting times at our offices or on the phone",
                "How we handled any complaint you made"]},
            {"id": "B5", "type": "grid", "label": "Billing, metering and payments", "items": [
                "Accuracy of your bills, tokens or statements",
                "How easy bills and statements are to understand",
                "Convenience of paying or buying tokens",
                "Reliability of your meter and token system",
                "How we handled your billing or meter queries"]},
            {"id": "B6", "type": "grid", "label": "New connections and services",
             "help": "Answer only if you applied in the last 12 months; otherwise select N/A.",
             "na_all": True, "items": [
                "Ease of the application process",
                "Clarity of the quotation and requirements",
                "Time taken to connect you",
                "Meter installation, upgrade or relocation service",
                "Progress updates during your application"]},
            {"id": "B7", "type": "grid", "label": "Safety and community", "items": [
                "Safety of our network in your area (poles, lines, transformers)",
                "Information and awareness on electrical safety",
                "How we respond to dangerous situations such as fallen lines",
                "Action against vandalism, theft and illegal connections"]},
            {"id": "B8", "type": "grid", "label": "Value, trust and image", "items": [
                "Value for money for the service you receive",
                "Trust in ZESA to deliver what it promises",
                "Honesty and transparency in how we communicate",
                "How much we care about customers like you"]},
            {"id": "B9_1", "type": "grid", "label": "Overall",
             "items": ["Overall, how satisfied are you with ZESA?"]},
            {"id": "B9_2", "type": "linear",
             "label": "How well does our service meet your expectations?",
             "min": 1, "max": 5, "min_label": "Far below", "max_label": "Far above"},
            {"id": "B9_3", "type": "radio", "label": "Compared with last year, our service is:",
             "inline": True,
             "options": [("much_worse", "Much worse"), ("worse", "Worse"), ("same", "The same"),
                         ("better", "Better"), ("much_better", "Much better")]},
            {"id": "B9_4", "type": "linear",
             "label": "How likely are you to recommend us to a friend or business associate?",
             "min": 0, "max": 10, "min_label": "Not at all likely",
             "max_label": "Extremely likely"},
        ],
    },
    "C": {
        "title": "Additional questions for business, industrial, mining and agricultural customers",
        "short_title": "Business customers",
        "audience": "Business, industrial, mining and agricultural customers",
        "intro": "Use the standard scale for items 1 to 5.",
        "questions": [
            {"id": "C1_5", "type": "grid", "label": "Your operations", "items": [
                "Responsiveness of your account manager or dedicated contact (N/A if none)",
                "Power quality for your equipment and processes",
                "Our handling of planned outages affecting your operations",
                "Support for your energy projects, for example captive power and net metering (N/A if none)",
                "Support during critical periods, such as the irrigation season or production peaks"]},
            {"id": "C6", "type": "radio",
             "label": "What did an hour without power cost your business over the past year?",
             "options": [("lt100", "Under US$100"), ("100-500", "US$100–500"),
                         ("501-2000", "US$501–2,000"), ("gt2000", "Over US$2,000"),
                         ("pnts", "Prefer not to say")]},
            {"id": "C7", "type": "radio", "label": "How did you mainly deal with interruptions?",
             "options": [("generator", "Generator"), ("solar", "Solar or battery"),
                         ("reduced", "Reduced operations"), ("other", "Other (specify)")],
             "other": "other"},
        ],
    },
    "D": {
        "title": "Other stakeholders",
        "audience": "Regulators, suppliers, media, government departments, local authorities, other",
        "intro": "Use the standard scale.",
        "questions": [
            {"id": "D1_10", "type": "grid", "label": "Working with ZESA", "items": [
                "The working relationship between your organisation and ZESA",
                "Timeliness and accuracy of the information we provide",
                "Transparency in our decisions and reporting",
                "How quickly we respond to your requests and correspondence",
                "How well we collaborate with you on shared issues and projects",
                "Our compliance with agreed standards, licence conditions or contracts (N/A if not relevant)",
                "Ease of dealing with us, for example procurement, payments, access to information and meetings",
                "Our contribution to the community and the economy",
                "Trust in ZESA to deliver what it promises",
                "Overall, how satisfied are you with ZESA?"]},
            {"id": "D11", "type": "linear",
             "label": "How likely are you to recommend us as a partner or service provider?",
             "min": 0, "max": 10, "min_label": "Not at all likely",
             "max_label": "Extremely likely"},
        ],
    },
    "E": {
        "title": "Your views",
        "audience": "All respondents",
        "questions": [
            {"id": "E1", "type": "paragraph",
             "label": "What is the one thing we do well that we should keep doing?"},
            {"id": "E2", "type": "paragraph",
             "label": "What is the one thing we must improve in 2027?"},
            {"id": "E3", "type": "checkbox",
             "label": "Which of these should be our top three priorities for 2027?",
             "min": 3, "max": 3,
             "options": [("fault_response", "Faster fault response"),
                         ("fault_comms", "Better fault communication"),
                         ("fewer_interruptions", "Fewer interruptions"),
                         ("quality", "Better quality of supply"),
                         ("billing", "Billing and token services"),
                         ("connections", "Faster new connections"),
                         ("depots", "Customer service at depots"),
                         ("safety", "Safety"),
                         ("tariffs", "Tariffs and value for money"),
                         ("renewables", "Renewable and captive power support"),
                         ("other", "Other")],
             "other": "other"},
            {"id": "E4", "type": "radio",
             "label": "Do you know the difference between load shedding and a fault?",
             "inline": True,
             "options": [("clearly", "Yes, clearly"), ("somewhat", "Somewhat"), ("no", "No")]},
            {"id": "E5", "type": "radio",
             "label": "Your last interruption was a sudden outage after a storm, with no notice. Was it:",
             "options": [("load_shedding", "Load shedding"), ("fault", "A fault"),
                         ("maintenance", "Planned maintenance"), ("not_sure", "Not sure")]},
            {"id": "E6", "type": "checkbox",
             "label": "Which channels do you prefer for updates from us?",
             "help": "Select all that apply.", "min": 1,
             "options": [("sms", "SMS"), ("whatsapp", "WhatsApp"), ("radio", "Radio"),
                         ("tv", "TV"), ("facebook", "Facebook"), ("x", "X"),
                         ("email", "Email"), ("website", "Website"),
                         ("community", "Community meetings")]},
            {"id": "E7", "type": "contact",
             "label": "May we contact you about your feedback?",
             "help": "If yes: name, phone or email (optional).",
             "options": [("yes", "Yes"), ("no", "No")]},
        ],
    },
}

ORDER = ["A", "B", "C", "D", "E"]


def section(letter):
    data = SECTIONS[letter]
    return {"letter": letter, **data}


def all_options(q):
    if "groups" in q:
        return [opt for _, opts in q["groups"] for opt in opts]
    return q.get("options", [])


def checkbox_hint(q):
    """Plain-language note on how many boxes to tick."""
    lo, hi = q.get("min"), q.get("max")
    if lo and hi and lo == hi:
        return f"Select exactly {lo}."
    if lo and hi:
        return f"Select {lo} to {hi}."
    if hi:
        return f"Select up to {hi}."
    if lo and lo > 1:
        return f"Select at least {lo}."
    return q.get("help", "Select all that apply.")
