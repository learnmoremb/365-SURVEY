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
from .language import (LANGUAGE_COOKIE, LANGUAGES, language_of, translate,
                       translate_question)
from .models import ContactRequest, DuplicateAttempt, Participant, Response
from .validation import read_section

DEVICE_COOKIE = "zesa_device"
DEVICE_RE = re.compile(r"^[0-9a-f]{32}$")

# Respondents see two numbered steps. Step 1 holds Part A and, below A4, the
# questions for each type of respondent (B, B + C, or D); the page shows only
# the set that matches the A4 answer and swaps it as soon as A4 changes.
# Step 2 is Part E.
PAGES = {"A": ["A", "B", "C", "D"], "E": ["E"]}
STEP_OF = {"A": 1, "E": 2}
TYPE_PARTS = ["B", "C", "D"]
A4_VALUES = {v for v, _ in Q.all_options(next(q for q in Q.SECTIONS["A"]["questions"] if q["id"] == "A4"))}

# Zimbabwe mobile numbers: 07X XXX XXXX, 7X XXX XXXX, 263 7X…, +263 7X…, 00263 7X…
PHONE_CHARS = re.compile(r"[\s().-]")


# --- helpers -----------------------------------------------------------------
def survey_closed():
    return timezone.localdate() > settings.SURVEY_CLOSES


def normalise_identity(text):
    """An email address or mobile number in one canonical form, or None.

    Emails are lower-cased. Phone numbers become +<country code><number>, so
    0772 123 456, 772123456 and +263 772 123 456 count as the same person.
    """
    text = (text or "").strip()
    if "@" in text:
        try:
            validate_email(text)
        except ValidationError:
            return None
        return text.lower()
    number = PHONE_CHARS.sub("", text)
    if number.startswith("00"):
        number = "+" + number[2:]
    if number.startswith("+263"):
        number = number[4:]
    elif number.startswith("+"):
        digits = number[1:]
        return "+" + digits if digits.isdigit() and 8 <= len(digits) <= 15 else None
    elif number.startswith("263") and len(number) == 12:
        number = number[3:]
    number = number[1:] if number.startswith("0") else number
    return "+263" + number if number.isdigit() and len(number) == 9 else None


def identity_hash(identity):
    """Emails hash as before, so earlier participants are still recognised."""
    return keyed_hash(identity if "@" in identity else "tel:" + identity)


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


def route_of(answers_a):
    a4 = (answers_a or {}).get("A4")
    return Q.route_for(a4) if a4 in A4_VALUES else None


def segments_with(letter):
    return [seg for seg, data in Q.SEGMENTS.items() if letter in data["sections"]]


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
        if q.get("route"):
            item["segment_of"] = {v: Q.segment_for(v) for v, _ in Q.all_options(q)}
        if q["type"] == "contact":
            item["contact"] = values.get("_contact", {})
        out.append(item)
    return out


def section_access(request, letter):
    """Return a redirect if this page is not the respondent's to open yet, else None."""
    if letter not in Q.SECTIONS:
        return redirect("survey:start")
    if not request.session.get("pid"):
        return redirect("survey:start")
    if letter in TYPE_PARTS:
        return redirect("survey:section", letter="A")  # these sit on page 1 now
    if letter == "E":
        route = route_of(saved(request).get("A"))
        if not route or any(L not in saved(request) for L in route if L != "E"):
            return redirect("survey:section", letter="A")
    return None


# --- pages -------------------------------------------------------------------
def set_language(request, code):
    """Remember the language and return to the page the respondent was on."""
    back = request.GET.get("next", "")
    if not (back.startswith("/") and url_has_allowed_host_and_scheme(back, allowed_hosts=None)):
        back = "survey:start"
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

    errors, identity_text = {}, ""
    if request.method == "POST":
        identity_text = request.POST.get("identity", "").strip()
        identity = normalise_identity(identity_text)
        device = device_id_for(request)
        if not identity:
            errors["identity"] = "Enter a valid email address or mobile number, for example name@example.com or 0772 123 456."
        if request.POST.get("consent") != "yes":
            errors["consent"] = "Tick the box to agree before you start."

        if not errors:
            h, dh = identity_hash(identity), keyed_hash(device)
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

    return render(request, "survey/start.html", {"errors": errors, "identity": identity_text})


def parts_to_check(letter, post_or_values_a):
    """The parts of a page that must be answered: on page 1, A plus the A4 route."""
    if letter == "E":
        return ["E"]
    route = route_of(post_or_values_a) or []
    return ["A"] + [L for L in TYPE_PARTS if L in route]


@require_http_methods(["GET", "POST"])
def section(request, letter):
    letter = letter.upper()
    if survey_closed():
        return render(request, "survey/closed.html")
    blocked = section_access(request, letter)
    if blocked:
        return blocked

    parts = PAGES[letter]
    # A draft is always newer than the accepted answers: accepting a page clears it.
    values = {L: drafts(request).get(L) or saved(request).get(L, {}) for L in parts}
    errors = {}

    if request.method == "POST":
        if letter == "A" and request.POST.get("A1") == "under18":
            return _accept(request, {"A": {"A1": "under18"}})
        values, errors = {}, {}
        for L in parts_to_check(letter, request.POST):
            values[L], errors[L] = read_section(Q.section(L), request.POST)
        if not any(errors.values()):
            return _accept(request, values)

    lang = language_of(request)
    segment = Q.segment_for(values.get("A", {}).get("A4")) if letter == "A" else None
    blocks, n = [], 0
    for L in parts:
        sec = Q.section(L)
        segs = segments_with(L) if L in TYPE_PARTS else []
        shown = not segs or segment in segs
        questions = build_questions(sec, values.get(L, {}), errors.get(L, {}), lang)
        if shown:
            for q in questions:
                n += 1
                q["n"] = n
        blocks.append({
            "letter": L, "title": sec["title"], "intro": sec.get("intro"),
            "segments": " ".join(segs), "shown": shown, "questions": questions,
            "show_scale": L in TYPE_PARTS,
        })

    if letter == "A":
        before, after = 0, item_count("E")
    else:
        route = route_of(saved(request).get("A"))
        before, after = sum(item_count(L) for L in route if L != "E"), 0
    step = STEP_OF[letter]
    return render(request, "survey/section.html", {
        "section": Q.section(letter),
        "blocks": blocks,
        "awaiting_type": letter == "A" and not segment,
        "steps": [{"n": n, "current": n == step, "done": n < step} for n in range(1, len(STEP_OF) + 1)],
        "prev_letter": "A" if letter == "E" else None,
        "is_last": letter == "E",
        "has_errors": any(errors.values()),
        "items_before": before,
        "items_after": after,
        "scale": rating_scale(lang),
    })


@require_POST
def save_draft(request, letter):
    """Autosave: keep whatever is filled in so far, without validating it.

    The browser sends only the parts on show, so drafts for the other types of
    respondent are dropped when A4 changes.
    """
    letter = letter.upper()
    if section_access(request, letter) is not None:
        return JsonResponse({"ok": False}, status=409)
    keep = parts_to_check(letter, request.POST)
    for L in PAGES[letter]:
        if L in keep:
            drafts(request)[L], _ = read_section(Q.section(L), request.POST)
        else:
            drafts(request).pop(L, None)
    request.session.modified = True
    return JsonResponse({"ok": True, "saved_at": timezone.localtime().strftime("%H:%M")})


def _accept(request, page_values):
    answers = saved(request)

    if page_values.get("A", {}).get("A1") == "under18":
        Participant.objects.filter(pk=request.session["pid"]).update(
            status="ineligible", finished_at=timezone.now())
        request.session.flush()
        return redirect("survey:ineligible")

    if "A" in page_values:
        # A changed answer to A4 changes the route: drop parts no longer on it.
        route = route_of(page_values["A"])
        for L in list(answers):
            if L not in route:
                del answers[L]
        for L in TYPE_PARTS:
            if L not in route:
                drafts(request).pop(L, None)
    for L, v in page_values.items():
        answers[L] = v
        drafts(request).pop(L, None)
    request.session.modified = True

    if "E" in page_values:
        return _finish(request)
    return redirect("survey:section", letter="E")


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
        language=language_of(request),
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
