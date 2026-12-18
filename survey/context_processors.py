from django.conf import settings

from .language import LANGUAGES, language_of, long_date, script_texts, translate
from .questions import CONSENT, INTRO


def survey_meta(request):
    lang = language_of(request)
    return {
        "LANG": lang,
        "LANGUAGES": LANGUAGES,
        "SCRIPT_TEXTS": script_texts(lang),
        "SURVEY_TITLE": translate("2026 Stakeholder Satisfaction Survey", lang),
        "SURVEY_INTRO": translate(INTRO, lang),
        "SURVEY_CONSENT": translate(CONSENT, lang),
        "SURVEY_CLOSES": long_date(settings.SURVEY_CLOSES, lang),
        # Bump ASSET_VERSION on deploy so browsers fetch the new CSS and JS.
        "ASSET_VERSION": getattr(settings, "ASSET_VERSION", "1"),
    }
