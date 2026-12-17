"""
Staff dashboard: the SSI and its supporting measures as charts, plus a CSV
download of the same figures. Only staff accounts (see /admin/) can open it.

?data=sample shows generated sample responses (never saved), so the layout
can be reviewed before fieldwork; the page says so at the top.
"""
import csv

from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from . import analytics, demo, geo
from . import questions as Q
from .models import ContactRequest, DuplicateAttempt, Response

REGIONS = [region for region, _ in Q.DEPOTS]
REGION_OF = {d: region for region, depots in Q.DEPOTS for d in depots}


def _filters(request):
    seg = request.GET.get("segment", "")
    region = request.GET.get("region", "")
    return {
        "sample": request.GET.get("data") == "sample",
        "segment": seg if seg in Q.SEGMENTS else "",
        "region": region if region in REGIONS else "",
    }


def _responses(f):
    if f["sample"]:
        rows = demo.responses()
    else:
        rows = list(Response.objects.values(
            "segment", "respondent_type", "depot", "answers", "submitted_at",
            "duration_seconds", "device_response_no"))
        for r in rows:
            r["submitted_at"] = timezone.localtime(r["submitted_at"])
    if f["segment"]:
        rows = [r for r in rows if r["segment"] == f["segment"]]
    if f["region"]:
        rows = [r for r in rows if REGION_OF.get(r["depot"]) == f["region"]]
    return rows


def _results(f):
    rows = _responses(f)
    if f["sample"]:
        dupes, contacts = 41, sum(1 for r in rows if r["answers"].get("E7") == "yes")
    else:
        dupes, contacts = DuplicateAttempt.objects.count(), ContactRequest.objects.count()
    results = analytics.build(rows, duplicate_attempts=dupes, contact_requests=contacts,
                              today=timezone.localdate())
    return rows, results


def _comments(rows, qid, limit=8):
    latest = sorted((r for r in rows if r["answers"].get(qid)),
                    key=lambda r: r["submitted_at"], reverse=True)[:limit]
    return [{"text": r["answers"][qid], "segment": Q.SEGMENTS[r["segment"]]["label"],
             "date": r["submitted_at"]} for r in latest]


@staff_member_required
def dashboard(request):
    f = _filters(request)
    rows, results = _results(f)
    query = request.GET.urlencode()
    return render(request, "survey/dashboard.html", {
        "f": f,
        "r": results,
        "chart_data": {**results, "map": geo.map_data()},
        "segment_choices": [(k, v["label"]) for k, v in Q.SEGMENTS.items()],
        "region_choices": REGIONS,
        "comments_keep": [] if f["sample"] else _comments(rows, "E1"),
        "comments_improve": [] if f["sample"] else _comments(rows, "E2"),
        "export_query": query,
        "generated": timezone.localtime(),
    })


@staff_member_required
def export_csv(request):
    """Every figure on the dashboard as rows: measure, group, value, responses."""
    f = _filters(request)
    _, r = _results(f)
    h = r["headline"]
    out = HttpResponse(content_type="text/csv; charset=utf-8")
    name = "zesa-ssi-2026" + ("-sample" if f["sample"] else "") + ".csv"
    out["Content-Disposition"] = f'attachment; filename="{name}"'
    out.write("﻿")  # so Excel reads it as UTF-8
    w = csv.writer(out)
    w.writerow(["Measure", "Group", "Value", "Responses"])
    w.writerow(["Filter", "Segment", f["segment"] or "All", ""])
    w.writerow(["Filter", "Region", f["region"] or "All", ""])
    if f["sample"]:
        w.writerow(["Note", "Sample data, not real responses", "", ""])
    w.writerow(["Responses received", "All", r["n_received"], ""])
    w.writerow(["Rushed responses left out of the scores", "All", r["n_screened"], ""])
    w.writerow(["Overall SSI (0-100)", "All", h["ssi"], r["n"]])
    w.writerow(["Overall SSI, 95% margin of error (+/-)", "All", h["ssi_moe"], r["n"]])
    w.writerow(["SSI meaning", "All", h["ssi_band"]["label"], ""])
    w.writerow(["Customer Satisfaction Index", "Customers", h["customer_index"], h["n_customers"]])
    w.writerow(["Customer Satisfaction Index, 95% margin of error (+/-)", "Customers", h["customer_moe"],
                h["n_customers"]])
    w.writerow(["Stakeholder Relationship Index", "Other stakeholders", h["stakeholder_index"],
                h["n_stakeholders"]])
    w.writerow(["Stakeholder Relationship Index, 95% margin of error (+/-)", "Other stakeholders",
                h["stakeholder_moe"], h["n_stakeholders"]])
    w.writerow(["% satisfied (4 or 5) on B9.1", "Customers", h["pct_satisfied"], h["pct_satisfied_n"]])
    w.writerow(["% satisfied, 95% margin of error (+/- points)", "Customers", h["pct_satisfied_moe"],
                h["pct_satisfied_n"]])
    for key, label in (("nps_customers", "Customers (B9.4)"), ("nps_stakeholders", "Stakeholders (D11)")):
        if h[key]:
            w.writerow(["Net Promoter Score", label, h[key]["score"], h[key]["n"]])
            w.writerow(["Net Promoter Score, 95% margin of error (+/-)", label, h[key]["moe"], h[key]["n"]])
    for d in r["dimensions"]:
        w.writerow([f"Dimension score (weight {d['weight']}%)", f"{d['key']} {d['label']}", d["value"], d["n"]])
        w.writerow(["Dimension score, 95% margin of error (+/-)", f"{d['key']} {d['label']}", d["moe"], d["n"]])
    for d in r["importance"]:
        w.writerow(["Correlation with overall satisfaction B9.1", f"{d['key']} {d['label']}", d["r"], d["n"]])
        w.writerow(["Weight suggested by B9.1 (%), set weight is " + f"{d['set']:g}%",
                    f"{d['key']} {d['label']}", d["derived"], d["n"]])
    for c in r["classes"]:
        w.writerow(["Customer Satisfaction Index by class", c["label"], c["value"], c["n"]])
        w.writerow(["Customer Satisfaction Index by class, 95% margin of error (+/-)", c["label"], c["moe"], c["n"]])
    for g in r["regions"]:
        w.writerow(["Customer Satisfaction Index by region", g["label"], g["value"], g["n"]])
    for d in r["depots"]:
        w.writerow(["Customer Satisfaction Index by depot", f"{d['region']} / {d['name']}", d["value"], d["n"]])
        w.writerow(["Customer Satisfaction Index by depot, 95% margin of error (+/-)",
                    f"{d['region']} / {d['name']}", d["moe"], d["n"]])
    for i in r["views"]["e3"]["items"]:
        w.writerow(["E3 priority for 2027 (% of respondents)", i["label"], i["pct"], i["value"]])
    for i in r["stakeholders"]["items"]:
        w.writerow(["Stakeholder item score", i["label"], i["value"], i["n"]])
    for i in r["business"]["items"]:
        w.writerow(["Business item score (Part C, not in the index)", i["label"], i["value"], i["n"]])
    return out
