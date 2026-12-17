"""
Which language the respondent reads the survey in.

Only the displayed words change. Answers are stored under the same codes in
every language, so the dashboard and the index need no changes.
"""
from . import ndebele, shona

LANGUAGES = [("en", "English"), ("sn", "ChiShona"), ("nd", "isiNdebele")]
LANGUAGE_COOKIE = "zesa_lang"

# For each language: page text, survey.js text and month names, all keyed or
# ordered as in English. English needs no table.
TABLES = {
    "sn": (shona.SHONA, shona.SHONA_JS, shona.MONTHS),
    "nd": (ndebele.NDEBELE, ndebele.NDEBELE_JS, ndebele.MONTHS),
}


def language_of(request):
    # The staff dashboard is English only.
    if request.path.startswith("/dashboard/"):
        return "en"
    code = request.COOKIES.get(LANGUAGE_COOKIE)
    return code if code in dict(LANGUAGES) else "en"


def translate(text, lang):
    """The text in `lang`; English when there is no translation."""
    return TABLES[lang][0].get(text, text) if lang in TABLES else text


def script_texts(lang):
    """Translations for survey.js, which falls back to its own English."""
    return TABLES[lang][1] if lang in TABLES else {}


def long_date(d, lang):
    month = TABLES[lang][2][d.month - 1] if lang in TABLES else d.strftime("%B")
    return f"{d.day} {month} {d.year}"


def translate_question(q, lang):
    """A copy of one question from questions.py with its wording translated."""
    def t(text):
        return translate(text, lang)

    out = dict(q)
    for key in ("label", "help", "min_label", "max_label"):
        if key in q:
            out[key] = t(q[key])
    if "items" in q:
        out["items"] = [t(text) for text in q["items"]]
    if "options" in q:
        out["options"] = [(v, t(text)) for v, text in q["options"]]
    if "groups" in q:
        out["groups"] = [(t(title), [(v, t(text)) for v, text in opts])
                         for title, opts in q["groups"]]
    return out
