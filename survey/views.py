import hashlib
import hmac
import re
import time
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from . import questions as Q
from . import timeline
from .language import (LANGUAGE_COOKIE, LANGUAGES, language_of, translate,
                       translate_question)
from .models import ContactRequest, DuplicateAttempt, Participant, Response
from .validation import read_section

DEVICE_COOKIE = "zesa_device"
DEVICE_RE = re.compile(r"^[0-9a-f]{32}$")

# Respondents see three numbered steps. Which parts sit behind step 2
# (B, B + C, or D) is decided from A4 and never shown.
STEP_OF = {"A": 1, "B": 2, "C": 2, "D": 2, "E": 3}
STEP_COUNT = 3


# --- helpers -----------------------------------------------------------------
def survey_closed():
    return timezone.localdate() > settings.SURVEY_CLOSES


def keyed_hash(value):
    key = settings.SURVEY_EMAIL_PEPPER.encode()
    return hmac.new(key, value.strip().lower().encode(), hashlib.sha256).hexdigest()


def device_id_for(request):
    """Device code from the form (mirrored in localStorage), else the cookie, else new."""
    for candidate in (request.POST.get("device_id", ""), request.COOKIES.get(DEVICE_COOKIE, "")):
        if DEVICE_RE.match(candidate):
            return candidate
    return uuid.uuid4().hex


def remember_device(response, device_id):
    response.set_cookie(DEVICE_COOKIE, device_id, max_age=60 * 60 * 24 * 365,
                        samesite="Lax", secure=not settings.DEBUG, httponly=False)
    return response


def saved(request):
    return request.session.setdefault("answers", {})


def drafts(request):
    return request.session.setdefault("drafts", {})


def current_route(request):
    a = saved(request).get("A", {})
    a4 = a.get("A4")
    # Until A4 is answered, count progress as the shortest (domestic) path.
    return Q.route_for(a4) if a4 else Q.SEGMENTS["domestic"]["sections"]


def item_count(letter):
    """How many answers a part needs: every grid row counts as one question."""
    return sum(len(q["items"]) if q["type"] == "grid" else 1
               for q in Q.SECTIONS[letter]["questions"])


def score_class(value, lo, hi):
    """Colour band s1 (dissatisfied, red) … s5 (satisfied, green)."""
    return f"s{1 + round((value - lo) / (hi - lo) * 4)}"


def rating_scale(lang):
    return [(v, translate(word, lang), f"s{v}" if v != "NA" else "sna") for v, word in Q.SCALE]


def build_questions(section, values, errors, lang):
    """Attach the current value, any error and display data to each question."""
    out = []
    for n, q in enumerate(section["questions"], start=1):
        item = translate_question(q, lang)
        qid = q["id"]
        item["n"] = n
        item["error"] = translate(errors.get(qid), lang)
        item["value"] = values.get(qid, [] if q["type"] == "checkbox" else "")
        item["other_value"] = values.get(f"{qid}_other", "")
        if q["type"] == "checkbox":
            item["hint"] = translate(Q.checkbox_hint(q), lang)
        if q["type"] == "grid":
            item["rows"] = [
                {"name": f"{qid}_{i}", "label": text, "value": values.get(f"{qid}_{i}", "")}
                for i, text in enumerate(item["items"], start=1)
            ]
            item["scale"] = rating_scale(lang)
        if q["type"] == "linear":
            item["points"] = [{"v": str(p), "cls": score_class(p, q["min"], q["max"])}
                              for p in range(q["min"], q["max"] + 1)]
            item["value"] = str(values.get(qid, ""))
        if q["type"] == "depot":
            item["depots"] = Q.DEPOTS
            known = {d for _, ds in Q.DEPOTS for d in ds}
            item["written"] = bool(item["value"]) and item["value"] not in known
        if q["type"] == "contact":
            item["contact"] = values.get("_contact", {})
        out.append(item)
    return out


def section_access(request, letter):
    """Return a redirect if this part is not the respondent's to open yet, else None."""
    if letter not in Q.SECTIONS:
        return redirect("survey:landing")
    if not request.session.get("pid"):
        return redirect("survey:start")
    route = current_route(request) if saved(request).get("A") else ["A"]
    done = set(saved(request))
    first_open = next((L for L in route if L not in done), route[-1])
    if letter not in route or route.index(letter) > route.index(first_open):
        return redirect("survey:section", letter=first_open)
    return None


# --- pages -------------------------------------------------------------------
def landing(request):
    return render(request, "survey/landing.html", {
        "tl": timeline.build(),
        "closed": survey_closed(),
    })


def set_language(request, code):
    """Remember the language and return to the page the respondent was on."""
    back = request.GET.get("next", "")
    if not (back.startswith("/") and url_has_allowed_host_and_scheme(back, allowed_hosts=None)):
        back = "survey:landing"
    response = redirect(back)
    if code in dict(LANGUAGES):
        response.set_cookie(LANGUAGE_COOKIE, code, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return response


def privacy(request):
    return render(request, "survey/privacy.html")


@require_http_methods(["GET", "POST"])
def start(request):
    if survey_closed():
        return render(request, "survey/closed.html")

    errors, email = {}, ""
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        device = device_id_for(request)
        try:
            validate_email(email)
        except ValidationError:
            errors["email"] = "Enter a valid email address, for example name@example.com."
        if request.POST.get("consent") != "yes":
            errors["consent"] = "Tick the box to agree before you start."

        if not errors:
            h, dh = keyed_hash(email), keyed_hash(device)
            existing = Participant.objects.filter(email_hash=h).first()
            if existing and existing.status != "started":
                DuplicateAttempt.objects.create(reason="email", email_hash=h, device_hash=dh)
                return render(request, "survey/already.html", {"reason": "email"})
            device_uses = Response.objects.filter(device_hash=dh).count()
            if not existing and device_uses >= settings.SURVEY_MAX_RESPONSES_PER_DEVICE:
                DuplicateAttempt.objects.create(reason="device", email_hash=h, device_hash=dh)
                return render(request, "survey/already.html", {"reason": "device"})

            participant = existing or Participant.objects.create(email_hash=h, device_hash=dh)
            request.session.cycle_key()
            request.session["pid"] = participant.pk
            request.session["device_hash"] = dh
            request.session["answers"] = {}
            request.session["drafts"] = {}
            request.session["started"] = int(time.time())
            return remember_device(redirect("survey:section", letter="A"), device)

    return render(request, "survey/start.html", {"errors": errors, "email": email})


@require_http_methods(["GET", "POST"])
def section(request, letter):
    letter = letter.upper()
    if survey_closed():
        return render(request, "survey/closed.html")
    blocked = section_access(request, letter)
    if blocked:
        return blocked

    sec = Q.section(letter)
    # A draft is always newer than the accepted answers: accepting a part clears it.
    values = drafts(request).get(letter) or saved(request).get(letter, {})
    errors = {}

    if request.method == "POST":
        if letter == "A" and request.POST.get("A1") == "under18":
            return _accept_section(request, "A", {"A1": "under18"})
        values, errors = read_section(sec, request.POST)
        if not errors:
            return _accept_section(request, letter, values)

    route = current_route(request)
    idx = route.index(letter) if letter in route else 0
    prev_letter = route[idx - 1] if idx > 0 else None
    total = sum(item_count(L) for L in route)
    before = sum(item_count(L) for L in route[:idx])
    step = STEP_OF[letter]
    return render(request, "survey/section.html", {
        "section": sec,
        "questions": build_questions(sec, values, errors, language_of(request)),
        "steps": [{"n": n, "current": n == step, "done": n < step} for n in range(1, STEP_COUNT + 1)],
        "prev_letter": prev_letter,
        "is_last": letter == "E",
        "has_errors": bool(errors),
        "items_before": before,
        "items_total": total,
        "show_scale": letter in "BCD",
        "scale": rating_scale(language_of(request)),
    })


@require_POST
def save_draft(request, letter):
    """Autosave: keep whatever is filled in so far, without validating it."""
    letter = letter.upper()
    if section_access(request, letter) is not None:
        return JsonResponse({"ok": False}, status=409)
    values, _ = read_section(Q.section(letter), request.POST)
    drafts(request)[letter] = values
    request.session.modified = True
    return JsonResponse({"ok": True, "saved_at": timezone.localtime().strftime("%H:%M")})


def _accept_section(request, letter, values):
    answers = saved(request)

    if letter == "A" and values.get("A1") == "under18":
        Participant.objects.filter(pk=request.session["pid"]).update(
            status="ineligible", finished_at=timezone.now())
        request.session.flush()
        return redirect("survey:ineligible")

    answers[letter] = values
    drafts(request).pop(letter, None)
    if letter == "A":
        # A changed answer to A4 can change the route; drop parts no longer on it.
        route = Q.route_for(values.get("A4"))
        for L in list(answers):
            if L not in route:
                del answers[L]
    request.session.modified = True

    if letter == "E":
        return _finish(request)
    route = current_route(request)
    return redirect("survey:section", letter=route[route.index(letter) + 1])


@transaction.atomic
def _finish(request):
    answers = saved(request)
    a = answers.get("A", {})
    contact = answers.get("E", {}).pop("_contact", None)
    flat = {k: v for L in Q.ORDER for k, v in answers.get(L, {}).items()}
    started = request.session.get("started")
    dh = request.session.get("device_hash", "")
    earlier = Response.objects.filter(device_hash=dh).count() if dh else 0

    resp = Response.objects.create(
        segment=Q.segment_for(a.get("A4")),
        respondent_type=a.get("A4", ""),
        depot=a.get("A3", ""),
        answers=flat,
        duration_seconds=int(time.time()) - started if started else None,
        device_hash=dh,
        device_response_no=earlier + 1,
    )
    if contact and any(contact.values()):
        ContactRequest.objects.create(response=resp, **contact)
    Participant.objects.filter(pk=request.session["pid"]).update(
        status="completed", finished_at=timezone.now())
    request.session.flush()
    return redirect("survey:thanks")


def thanks(request):
    return render(request, "survey/thanks.html")


def ineligible(request):
    return render(request, "survey/ineligible.html")
