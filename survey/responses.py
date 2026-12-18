"""
Staff pages for reading individual responses (live data only):

* /dashboard/responses/            every response, filtered and searchable
* /dashboard/responses/<id>/       one response, every question in plain words
* /dashboard/said/                 what people wrote: E1, E2 and "Other" answers
* /dashboard/responses.csv         one row per response, for Excel

Answers are stored as codes (see questions.py); here they are shown with the
English wording of the questionnaire. Typed answers are shown as written, in
whatever language the respondent used. Contact details from E7 appear only on
a response's own page.
"""
import csv
import re

from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from . import questions as Q
from .language import LANGUAGES
from .models import Response

REGIONS = [region for region, _ in Q.DEPOTS]
REGION_OF = {d: region for region, depots in Q.DEPOTS for d in depots}
LANGUAGE_NAMES = dict(LANGUAGES)
SCALE = dict(Q.SCALE)
TYPE_LABEL = dict(Q.CUSTOMER_TYPES + Q.STAKEHOLDER_TYPES)
QUESTIONS = {q["id"]: q for L in Q.ORDER for q in Q.SECTIONS[L]["questions"]}
# Typed answers that are worth reading: E1, E2 and every "Other, please specify".
WRITTEN = [("E1", "Keep doing (E1)"), ("E2", "Improve in 2027 (E2)")] + [
    (f"{q['id']}_other", f"“Other” written in, {q['id']}: {q['label']}")
    for L in Q.ORDER for q in Q.SECTIONS[L]["questions"] if q.get("other")]
SPECIFY = re.compile(r"\s*\((please )?specify\)$")
PER_PAGE = 50


def option_text(q, value):
    return SPECIFY.sub("", dict(Q.all_options(q)).get(value, value))


def answer_text(q, answers):
    """One non-grid answer in plain words, or "" if it was not answered."""
    qid, kind = q["id"], q["type"]
    value = answers.get(qid)
    if value in (None, "", []):
        return ""
    if kind == "checkbox":
        text = ", ".join(option_text(q, v) for v in value)
    elif kind in ("radio", "contact"):
        text = option_text(q, value)
    elif kind == "linear":
        text = f"{value} (on a scale of {q['min']} = {q['min_label']} to {q['max']} = {q['max_label']})"
    else:
        text = str(value)
    if answers.get(f"{qid}_other"):
        text += f": {answers[f'{qid}_other']}"
    if kind == "depot" and answers.get(f"{qid}_written"):
        text += " (typed in, not on the list)"
    return text


def readable(answers):
    """The response as parts → questions → answers, in questionnaire order."""
    parts = []
    for letter in Q.ORDER:
        sec, items = Q.SECTIONS[letter], []
        for q in sec["questions"]:
            if q["type"] == "grid":
                rows = []
                for i, label in enumerate(q["items"], start=1):
                    v = answers.get(f"{q['id']}_{i}")
                    if v is not None:
                        rows.append({"label": label, "value": "N/A" if v == "NA" else v,
                                     "word": SCALE.get(v, v), "cls": "sna" if v == "NA" else f"s{v}"})
                if rows:
                    items.append({"id": q["id"], "label": q["label"], "rows": rows})
            else:
                text = answer_text(q, answers)
                if text:
                    items.append({"id": q["id"], "label": q["label"], "text": text,
                                  "long": q["type"] == "paragraph"})
        if items:
            parts.append({"letter": letter, "title": sec.get("short_title", sec["title"]), "items": items})
    return parts


def overall(answers):
    """Overall satisfaction (1-5): B9.1 for customers, D1.10 for stakeholders."""
    v = answers.get("B9_1_1") or answers.get("D1_10_10")
    return None if v in (None, "NA") else int(v)


def recommend(answers):
    v = answers.get("B9_4", answers.get("D11"))
    return None if v is None else int(v)


def _filters(request):
    g = request.GET
    return {
        "segment": g.get("segment") if g.get("segment") in Q.SEGMENTS else "",
        "region": g.get("region") if g.get("region") in REGIONS else "",
        "language": g.get("language") if g.get("language") in LANGUAGE_NAMES else "",
        "q": g.get("q", "").strip()[:100],
        "written": g.get("written") == "1",
    }


def _matching(f):
    """Live responses that pass the filters, newest first."""
    rows = []
    for r in Response.objects.order_by("-submitted_at"):
        a = r.answers
        if f["segment"] and r.segment != f["segment"]:
            continue
        if f["region"] and REGION_OF.get(r.depot) != f["region"]:
            continue
        if f["language"] and (r.language or "en") != f["language"]:
            continue
        written = [(key, a[key]) for key, _ in WRITTEN if a.get(key)]
        if f["written"] and not written:
            continue
        if f["q"]:
            needle = f["q"].lower()
            haystack = " ".join([text for _, text in written] + [r.depot, a.get("A2", "")]).lower()
            if needle not in haystack:
                continue
        rows.append((r, written))
    return rows


def _context(request, f):
    query = request.GET.copy()
    query.pop("page", None)
    return {
        "f": f,
        "segment_choices": [(k, v["label"]) for k, v in Q.SEGMENTS.items()],
        "region_choices": REGIONS,
        "language_choices": LANGUAGES,
        "query": query.urlencode(),
        "filtered": any(f.values()),
    }


@staff_member_required
def response_list(request):
    f = _filters(request)
    matching = _matching(f)
    page = Paginator(matching, PER_PAGE).get_page(request.GET.get("page"))
    rows = []
    for r, written in page:
        a = r.answers
        rows.append({
            "r": r,
            "type": TYPE_LABEL.get(r.respondent_type, r.respondent_type),
            "segment": Q.SEGMENTS.get(r.segment, {}).get("label", r.segment),
            "region": REGION_OF.get(r.depot, ""),
            "language": LANGUAGE_NAMES.get(r.language or "en"),
            "overall": overall(a),
            "recommend": recommend(a),
            "keep": a.get("E1", ""),
            "improve": a.get("E2", ""),
        })
    return render(request, "survey/responses.html", {
        **_context(request, f), "page": page, "rows": rows, "total": Response.objects.count(),
        "nav": "responses",
    })


@staff_member_required
def response_detail(request, pk):
    r = get_object_or_404(Response, pk=pk)
    return render(request, "survey/response_detail.html", {
        "r": r,
        "parts": readable(r.answers),
        "type": TYPE_LABEL.get(r.respondent_type, r.respondent_type),
        "segment": Q.SEGMENTS.get(r.segment, {}).get("label", r.segment),
        "region": REGION_OF.get(r.depot, ""),
        "language": LANGUAGE_NAMES.get(r.language or "en"),
        "contact": getattr(r, "contact", None),
        "back": request.GET.get("back", "") if request.GET.get("back", "").startswith("/dashboard/") else "",
        "nav": "responses",
    })


@staff_member_required
def said(request):
    """Every typed answer, grouped by question, newest first."""
    f = _filters(request)
    f["written"] = False
    matching = _matching(f)
    groups = []
    for key, title in WRITTEN:
        entries = [{"r": r, "text": text,
                    "type": TYPE_LABEL.get(r.respondent_type, r.respondent_type),
                    "region": REGION_OF.get(r.depot, ""),
                    "language": LANGUAGE_NAMES.get(r.language or "en")}
                   for r, written in matching for k, text in written if k == key]
        if entries or key in ("E1", "E2"):
            groups.append({"key": key, "title": title, "entries": entries})
    return render(request, "survey/said.html", {
        **_context(request, f), "groups": groups, "nav": "said",
    })


def csv_columns():
    """(column heading, function answers → cell) for every question."""
    cols = []
    for letter in Q.ORDER:
        for q in Q.SECTIONS[letter]["questions"]:
            if q["type"] == "grid":
                for i, label in enumerate(q["items"], start=1):
                    key = f"{q['id']}_{i}"
                    cols.append((f"{key} {label}", lambda a, key=key: a.get(key, "")))
            else:
                cols.append((f"{q['id']} {q['label']}", lambda a, q=q: answer_text(q, a)))
    return cols


@staff_member_required
def export_responses(request):
    """One row per response with every answer in words (ratings as 1-5 or NA)."""
    f = _filters(request)
    cols = csv_columns()
    out = HttpResponse(content_type="text/csv; charset=utf-8")
    out["Content-Disposition"] = 'attachment; filename="zesa-responses-2026.csv"'
    out.write("﻿")  # so Excel reads it as UTF-8
    w = csv.writer(out)
    w.writerow(["Response", "Submitted", "Language", "Respondent type", "Group", "Depot", "Region",
                "Minutes taken", "Response no. on this device"] + [c for c, _ in cols])
    for r, _ in _matching(f):
        w.writerow([
            r.pk, timezone.localtime(r.submitted_at).strftime("%Y-%m-%d %H:%M"),
            LANGUAGE_NAMES.get(r.language or "en"),
            TYPE_LABEL.get(r.respondent_type, r.respondent_type),
            Q.SEGMENTS.get(r.segment, {}).get("label", r.segment), r.depot, REGION_OF.get(r.depot, ""),
            round(r.duration_seconds / 60, 1) if r.duration_seconds else "", r.device_response_no,
        ] + [cell(r.answers) for _, cell in cols])
    return out
