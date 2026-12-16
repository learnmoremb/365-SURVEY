from django.conf import settings

from .questions import CONSENT, INTRO


def survey_meta(request):
    return {
        "SURVEY_TITLE": "2026 Stakeholder Satisfaction Survey",
        "SURVEY_INTRO": INTRO,
        "SURVEY_CONSENT": CONSENT,
        "SURVEY_CLOSES": settings.SURVEY_CLOSES,
        # Bump ASSET_VERSION on deploy so browsers fetch the new CSS and JS.
        "ASSET_VERSION": getattr(settings, "ASSET_VERSION", "1"),
    }
