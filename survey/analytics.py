"""
Results for the staff dashboard, following the "Calculating the 2026
Stakeholder Satisfaction Index" section of the questionnaire document.

Step 1  Each rating becomes a 0-100 score: (rating - 1) / 4 * 100. N/A is left out.
Step 2  A respondent gets a dimension score if they answered at least half of
        its items; the segment's dimension score is the mean across respondents.
Step 3  Dimension weights give each customer's Customer Satisfaction Index.
        A missing dimension (usually B6) has its weight spread across the
        others in proportion to their weights.
Step 4  A Customer Satisfaction Index per customer class; for other
        stakeholders, the Stakeholder Relationship Index is the mean of D1-D10.
Step 5  Overall SSI = customer index x customer weight
                      + stakeholder index x stakeholder weight.

Supporting measures: % satisfied (4 or 5) on B9.1, NPS from B9.4 (and D11),
scores by dimension, customer class and depot, and the E3 priorities.

Every function here works on plain dicts, so the same code scores live
responses and the sample data in demo.py.
"""
from collections import Counter, defaultdict
from datetime import timedelta
from statistics import mean, median

from django.conf import settings

from . import geo
from . import questions as Q

# --- Weights (document, step 3 and step 5) -----------------------------------
DIMENSIONS = [  # (question id, label, default weight)
    ("B1", "Supply reliability", 20),
    ("B2", "Fault reporting and restoration", 20),
    ("B3", "Communication and information", 15),
    ("B4", "Customer service and contact", 15),
    ("B5", "Billing, metering and payments", 10),
    ("B6", "New connections and services", 5),
    ("B7", "Safety and community", 5),
    ("B8", "Value, trust and image", 10),
]

BANDS = [  # (lowest score, meaning, colour class)
    (85, "Excellent", "s5"),
    (70, "Good", "s4"),
    (55, "Fair, needs improvement", "s3"),
    (40, "Poor", "s2"),
    (0, "Critical", "s1"),
]

MIN_SAMPLE = 30          # fieldwork guideline: at least 30 per segment and depot
DOMESTIC_TARGET = 400    # ... and about 400 domestic responses overall


def dimension_weights():
    custom = getattr(settings, "SSI_DIMENSION_WEIGHTS", None) or {}
    return {qid: float(custom.get(qid, w)) for qid, _, w in DIMENSIONS}


def segment_weights():
    w = getattr(settings, "SSI_SEGMENT_WEIGHTS", None) or {"customers": 80, "stakeholders": 20}
    return float(w["customers"]), float(w["stakeholders"])


def band_for(score):
    if score is None:
        return {"label": "No data", "cls": "sna"}
    for lo, label, cls in BANDS:
        if score >= lo:
            return {"label": label, "cls": cls}
    return {"label": BANDS[-1][1], "cls": BANDS[-1][2]}


# --- Step 1 and 2 --------------------------------------------------------------
def to_score(rating):
    if rating in (None, "", "NA"):
        return None
    return (int(rating) - 1) / 4 * 100


def grid_items(qid):
    q = next(q for L in Q.ORDER for q in Q.SECTIONS[L]["questions"] if q["id"] == qid)
    return q["items"]


def respondent_dimension(answers, qid):
    """Mean 0-100 score for one grid, or None if under half its items were rated."""
    n_items = len(grid_items(qid))
    scores = [s for s in (to_score(answers.get(f"{qid}_{i}")) for i in range(1, n_items + 1))
              if s is not None]
    if not scores or len(scores) * 2 < n_items:
        return None
    return mean(scores)


# --- Step 3 and 4 --------------------------------------------------------------
def respondent_csi(answers, weights):
    """Weighted Customer Satisfaction Index for one customer, missing dimensions re-spread."""
    total = used = 0.0
    for qid, w in weights.items():
        d = respondent_dimension(answers, qid)
        if d is not None:
            total += d * w
            used += w
    return total / used if used else None


def respondent_sri(answers):
    return respondent_dimension(answers, "D1_10")


def _avg(values):
    values = [v for v in values if v is not None]
    return round(mean(values), 1) if values else None


# --- Supporting measures -------------------------------------------------------
def pct_satisfied(ratings):
    vals = [r for r in ratings if r not in (None, "", "NA")]
    if not vals:
        return None
    return round(100 * sum(1 for r in vals if int(r) >= 4) / len(vals), 1)


def nps(values):
    vals = [int(v) for v in values if v not in (None, "")]
    if not vals:
        return None
    pro = sum(1 for v in vals if v >= 9)
    det = sum(1 for v in vals if v <= 6)
    return {
        "score": round(100 * (pro - det) / len(vals)),
        "n": len(vals),
        "parts": [
            {"key": "detractors", "label": "Detractors (0–6)", "value": det, "cls": "s1"},
            {"key": "passives", "label": "Passives (7–8)", "value": len(vals) - pro - det, "cls": "s3"},
            {"key": "promoters", "label": "Promoters (9–10)", "value": pro, "cls": "s5"},
        ],
    }


def rating_distribution(ratings):
    """Counts of 1-5 (N/A left out), coloured red → green like the survey."""
    c = Counter(r for r in ratings if r not in (None, "", "NA"))
    return [{"key": v, "label": word, "value": c.get(v, 0), "cls": f"s{v}"}
            for v, word in Q.SCALE if v != "NA"]


def option_counts(rows, qid, multi=False):
    q = next(q for L in Q.ORDER for q in Q.SECTIONS[L]["questions"] if q["id"] == qid)
    c = Counter()
    n = 0
    for a in rows:
        v = a.get(qid)
        if v in (None, "", []):
            continue
        n += 1
        for x in (v if multi else [v]):
            c[x] += 1
    return {"n": n, "items": [{"key": k, "label": label, "value": c.get(k, 0),
                               "pct": round(100 * c.get(k, 0) / n, 1) if n else 0}
                              for k, label in Q.all_options(q)]}


def item_scores(rows, qid):
    """Mean 0-100 score per grid row, with its 1-5 distribution."""
    out = []
    for i, text in enumerate(grid_items(qid), start=1):
        ratings = [a.get(f"{qid}_{i}") for a in rows]
        scores = [to_score(r) for r in ratings]
        out.append({"label": text, "value": _avg(scores),
                    "n": sum(1 for s in scores if s is not None),
                    "parts": rating_distribution(ratings)})
    return out


# --- The whole dashboard -------------------------------------------------------
def build(responses, duplicate_attempts=0, contact_requests=0, today=None):
    """
    responses: iterable of dicts with keys segment, respondent_type, depot,
    answers, submitted_at (aware datetime), duration_seconds, device_response_no.
    """
    responses = list(responses)
    weights = dimension_weights()
    w_cust, w_stake = segment_weights()

    customers = [r for r in responses if r["segment"] in ("domestic", "business")]
    stakeholders = [r for r in responses if r["segment"] == "stakeholder"]
    cust_answers = [r["answers"] for r in customers]
    stake_answers = [r["answers"] for r in stakeholders]
    all_answers = [r["answers"] for r in responses]

    for r in customers:
        r["_csi"] = respondent_csi(r["answers"], weights)
    for r in stakeholders:
        r["_sri"] = respondent_sri(r["answers"])

    # Step 4: one index per customer class (the A4 answers).
    classes = []
    for key, label in Q.CUSTOMER_TYPES:
        rows = [r for r in customers if r["respondent_type"] == key]
        classes.append({"key": key, "label": label, "value": _avg(r["_csi"] for r in rows),
                        "n": len(rows)})
    class_weights = getattr(settings, "SSI_CLASS_WEIGHTS", None)
    if class_weights:
        parts = [(c["value"], float(class_weights.get(c["key"], 0))) for c in classes
                 if c["value"] is not None]
        wsum = sum(w for _, w in parts)
        customer_index = round(sum(v * w for v, w in parts) / wsum, 1) if wsum else None
    else:
        # No class shares set yet: every customer counts equally.
        customer_index = _avg(r["_csi"] for r in customers)
    stakeholder_index = _avg(r["_sri"] for r in stakeholders)

    # Step 5: the overall SSI. If one group has no responses, the other stands alone.
    parts = [(customer_index, w_cust), (stakeholder_index, w_stake)]
    parts = [(v, w) for v, w in parts if v is not None]
    ssi = round(sum(v * w for v, w in parts) / sum(w for _, w in parts), 1) if parts else None

    # Dimensions (step 2), shown with their weights.
    wtotal = sum(weights.values())
    dimensions = []
    for qid, label, _ in DIMENSIONS:
        scores = [respondent_dimension(a, qid) for a in cust_answers]
        ratings = [a.get(f"{qid}_{i}") for a in cust_answers
                   for i in range(1, len(grid_items(qid)) + 1)]
        by_segment = {seg: _avg(respondent_dimension(r["answers"], qid)
                                for r in customers if r["segment"] == seg)
                      for seg in ("domestic", "business")}
        dimensions.append({"key": qid, "label": label, "value": _avg(scores),
                           "by_segment": by_segment,
                           "n": sum(1 for s in scores if s is not None),
                           "weight": round(100 * weights[qid] / wtotal),
                           "parts": rating_distribution(ratings)})

    # Depots and regions (customers' index; stakeholders' index alongside).
    region_of = {d: region for region, depots in Q.DEPOTS for d in depots}
    by_depot = defaultdict(list)
    for r in responses:
        by_depot[r["depot"] if r["depot"] in region_of else "__written__"].append(r)
    depots = []
    for region, names in Q.DEPOTS:
        for name in names:
            rows = by_depot.get(name, [])
            cust_rows = [r for r in rows if "_csi" in r]
            value = _avg(r["_csi"] for r in cust_rows)
            lat, lon = geo.DEPOT_COORDS[name]
            depots.append({
                "name": name, "region": region, "lat": lat, "lon": lon,
                "n": len(rows), "n_customers": len(cust_rows), "value": value,
                "sri": _avg(r.get("_sri") for r in rows),
                "pct_satisfied": pct_satisfied(r["answers"].get("B9_1_1") for r in cust_rows),
                "band": band_for(value), "small": len(rows) < MIN_SAMPLE,
            })
    written = by_depot.get("__written__", [])
    regions = []
    for region, names in Q.DEPOTS:
        rows = [r for n in names for r in by_depot.get(n, [])]
        value = _avg(r.get("_csi") for r in rows)
        regions.append({"label": region, "value": value, "n": len(rows), "band": band_for(value)})

    # Responses over time (cumulative, by day).
    per_day = Counter(r["submitted_at"].date() for r in responses)
    timeline = []
    if per_day:
        day, last, running = min(per_day), max(max(per_day), today or max(per_day)), 0
        while day <= last:
            running += per_day.get(day, 0)
            timeline.append({"date": day.isoformat(), "value": per_day.get(day, 0), "total": running})
            day += timedelta(days=1)

    # Fieldwork quality.
    durations = [r["duration_seconds"] for r in responses if r.get("duration_seconds")]
    rushed_limit = getattr(settings, "SURVEY_RUSHED_SECONDS", 180)
    seg_counts = Counter(r["segment"] for r in responses)
    segments = [{"key": k, "label": v["label"], "value": seg_counts.get(k, 0)}
                for k, v in Q.SEGMENTS.items()]

    e5 = option_counts(all_answers, "E5")
    for item in e5["items"]:
        item["correct"] = item["key"] == "fault"

    b91 = [a.get("B9_1_1") for a in cust_answers]
    d10 = [a.get("D1_10_10") for a in stake_answers]
    business_answers = [r["answers"] for r in customers if r["segment"] == "business"]

    return {
        "n": len(responses),
        "headline": {
            "ssi": ssi, "ssi_band": band_for(ssi),
            "customer_index": customer_index, "customer_band": band_for(customer_index),
            "stakeholder_index": stakeholder_index, "stakeholder_band": band_for(stakeholder_index),
            "pct_satisfied": pct_satisfied(b91),
            "pct_satisfied_n": sum(1 for r in b91 if r not in (None, "", "NA")),
            "nps_customers": nps(a.get("B9_4") for a in cust_answers),
            "nps_stakeholders": nps(a.get("D11") for a in stake_answers),
            "weights": {"customers": w_cust, "stakeholders": w_stake},
            "class_weights_set": bool(class_weights),
            "n_customers": len(customers), "n_stakeholders": len(stakeholders),
        },
        "bands": [{"from": lo, "label": label, "cls": cls,
                   "range": f"{lo}–{hi}" if lo else f"Below {hi + 1}"}
                  for (lo, label, cls), hi in zip(BANDS, [100] + [b[0] - 1 for b in BANDS[:-1]])],
        "dimensions": dimensions,
        "classes": classes,
        "segments": segments,
        "timeline": timeline,
        "regions": regions,
        "depots": depots,
        "written_depots": len(written),
        "overall": {
            "b91": rating_distribution(b91),
            "b92": [{"key": str(v), "label": label, "value": c, "cls": f"s{v}"}
                    for (v, label), c in zip(
                        [(1, "1 Far below"), (2, "2"), (3, "3"), (4, "4"), (5, "5 Far above")],
                        [sum(1 for a in cust_answers if a.get("B9_2") == v) for v in range(1, 6)])],
            "b93": [{**i, "cls": cls} for i, cls in zip(
                option_counts(cust_answers, "B9_3")["items"], ["s1", "s2", "s3", "s4", "s5"])],
        },
        "business": {
            "n": len(business_answers),
            "items": item_scores(business_answers, "C1_5"),
            "c6": option_counts(business_answers, "C6"),
            "c7": option_counts(business_answers, "C7"),
        },
        "stakeholders": {
            "n": len(stakeholders),
            "items": item_scores(stake_answers, "D1_10"),
            "pct_satisfied": pct_satisfied(d10),
            "types": [{"label": label, "value": sum(1 for r in stakeholders if r["respondent_type"] == k)}
                      for k, label in Q.STAKEHOLDER_TYPES],
        },
        "views": {
            "e3": option_counts(all_answers, "E3", multi=True),
            "e4": option_counts(all_answers, "E4"),
            "e5": e5,
            "e6": option_counts(all_answers, "E6", multi=True),
        },
        "profile": {
            "age": option_counts(all_answers, "A1"),
            "types": option_counts(all_answers, "A4"),
        },
        "quality": {
            "segments": [{**s, "short": s["value"] < MIN_SAMPLE} for s in segments],
            "domestic_target": DOMESTIC_TARGET,
            "min_sample": MIN_SAMPLE,
            "depots_below": sum(1 for d in depots if d["small"]),
            "depots_total": len(depots),
            "median_minutes": round(median(durations) / 60, 1) if durations else None,
            "rushed": sum(1 for d in durations if d < rushed_limit),
            "rushed_limit_minutes": round(rushed_limit / 60, 1),
            "shared_device": sum(1 for r in responses if r.get("device_response_no", 1) > 1),
            "duplicate_attempts": duplicate_attempts,
            "contact_requests": contact_requests,
        },
    }
