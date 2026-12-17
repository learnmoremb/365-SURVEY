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

Also from the document:
- Margins of error. Every index, % and NPS carries a 95% margin of error
  ("larger samples give narrower margins of error"), so small groups are read
  with care.
- Derived importance. Step 3 suggests deriving the weights "from a regression
  on overall satisfaction (B9.1)". Each dimension's correlation with B9.1 (the
  standardised slope of a one-variable regression) is shown beside its set
  weight. It is advice for setting the weights before launch; it never changes
  the index.
- Rushed completions are screened out of every score ("screen out duplicates
  and rushed completions"); they are still counted under fieldwork quality.

Every function here works on plain dicts, so the same code scores live
responses and the sample data in demo.py.
"""
from collections import Counter, defaultdict
from datetime import timedelta
from math import sqrt
from statistics import mean, median, stdev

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


# --- Margins of error (95%) ----------------------------------------------------
Z95 = 1.96


def _se_mean(values):
    """Standard error of a mean, or None with fewer than two values."""
    values = [v for v in values if v is not None]
    if len(values) < 2:
        return None
    return stdev(values) / sqrt(len(values))


def moe_mean(values):
    se = _se_mean(values)
    return round(Z95 * se, 1) if se is not None else None


def _combine_se(parts):
    """SE of a weighted mean of independent estimates: parts are (se, weight)."""
    parts = [(se, w) for se, w in parts if w]
    wsum = sum(w for _, w in parts)
    if not parts or any(se is None for se, _ in parts) or not wsum:
        return None
    return sqrt(sum((w / wsum) ** 2 * se ** 2 for se, w in parts))


def moe_pct(p, n):
    """p is a percentage (0-100)."""
    if p is None or n < 2:
        return None
    q = p / 100
    return round(Z95 * 100 * sqrt(q * (1 - q) / n), 1)


def moe_nps(pro, det, n):
    """NPS is a difference of two shares from one sample (multinomial variance)."""
    if n < 2:
        return None
    a, b = pro / n, det / n
    return round(Z95 * 100 * sqrt(max(a + b - (a - b) ** 2, 0) / n), 1)


# --- Derived importance (step 3) ---------------------------------------------
def _pearson(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = mean(xs), mean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if not sxx or not syy:
        return None
    return sxy / sqrt(sxx * syy)


def derived_importance(cust_answers):
    """
    How strongly each dimension moves with overall satisfaction (B9.1), and the
    weights that would follow: positive correlations scaled to sum to 100.
    """
    rows = []
    for qid, label, _ in DIMENSIONS:
        xs, ys = [], []
        for a in cust_answers:
            overall = a.get("B9_1_1")
            d = respondent_dimension(a, qid)
            if d is not None and overall not in (None, "", "NA"):
                xs.append(d)
                ys.append(int(overall))
        rows.append({"key": qid, "label": label, "r": _pearson(xs, ys), "n": len(xs)})
    positive = sum(max(r["r"] or 0, 0) for r in rows)
    weights = dimension_weights()
    wtotal = sum(weights.values())
    for r in rows:
        r["derived"] = round(100 * max(r["r"] or 0, 0) / positive, 1) if positive else None
        r["set"] = round(100 * weights[r["key"]] / wtotal, 1)
        r["r"] = round(r["r"], 2) if r["r"] is not None else None
    return rows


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
        "moe": moe_nps(pro, det, len(vals)),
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


def depot_detail(rows, cust_rows):
    """What the map shows when a depot is clicked: who answered, B1-B8, NPS, E3."""
    seg = Counter(r["segment"] for r in rows)
    priorities = option_counts([r["answers"] for r in rows], "E3", multi=True)
    top = sorted((i for i in priorities["items"] if i["value"]), key=lambda i: -i["value"])[:3]
    customer_nps = nps(r["answers"].get("B9_4") for r in cust_rows)
    return {
        "segments": {k: seg.get(k, 0) for k in Q.SEGMENTS},
        "dims": [{"key": qid, "label": label,
                  "value": _avg(respondent_dimension(r["answers"], qid) for r in cust_rows)}
                 for qid, label, _ in DIMENSIONS],
        "nps": customer_nps["score"] if customer_nps else None,
        "priorities": [{"label": i["label"], "pct": i["pct"]} for i in top],
    }


# --- The whole dashboard -------------------------------------------------------
def build(responses, duplicate_attempts=0, contact_requests=0, today=None):
    """
    responses: iterable of dicts with keys segment, respondent_type, depot,
    answers, submitted_at (aware datetime), duration_seconds, device_response_no.
    """
    received = list(responses)
    rushed_limit = getattr(settings, "SURVEY_RUSHED_SECONDS", 180)
    exclude_rushed = getattr(settings, "SURVEY_EXCLUDE_RUSHED", True)

    def is_rushed(r):
        return bool(r.get("duration_seconds")) and r["duration_seconds"] < rushed_limit

    # Rushed completions are screened out of every score; fieldwork figures use all.
    responses = [r for r in received if not (exclude_rushed and is_rushed(r))]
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
        csis = [r["_csi"] for r in rows]
        classes.append({"key": key, "label": label, "value": _avg(csis),
                        "moe": moe_mean(csis), "se": _se_mean(csis),
                        "n": sum(1 for v in csis if v is not None)})
    class_weights = getattr(settings, "SSI_CLASS_WEIGHTS", None)
    if class_weights:
        parts = [(c, float(class_weights.get(c["key"], 0))) for c in classes
                 if c["value"] is not None]
        wsum = sum(w for _, w in parts)
        customer_index = round(sum(c["value"] * w for c, w in parts) / wsum, 1) if wsum else None
        customer_se = _combine_se([(c["se"], w) for c, w in parts])
    else:
        # No class shares set yet: every customer counts equally.
        customer_index = _avg(r["_csi"] for r in customers)
        customer_se = _se_mean(r["_csi"] for r in customers)
    for c in classes:
        del c["se"]
    stakeholder_index = _avg(r["_sri"] for r in stakeholders)
    stakeholder_se = _se_mean(r["_sri"] for r in stakeholders)

    # Step 5: the overall SSI. If one group has no responses, the other stands alone.
    parts = [(customer_index, customer_se, w_cust), (stakeholder_index, stakeholder_se, w_stake)]
    parts = [p for p in parts if p[0] is not None]
    ssi = round(sum(v * w for v, _, w in parts) / sum(w for _, _, w in parts), 1) if parts else None
    ssi_se = _combine_se([(se, w) for _, se, w in parts])

    def moe(se):
        return round(Z95 * se, 1) if se is not None else None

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
                           "moe": moe_mean(scores), "by_segment": by_segment,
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
            depot_moe = moe_mean(r["_csi"] for r in cust_rows)
            lat, lon = geo.DEPOT_COORDS[name]
            depots.append({
                "name": name, "region": region, "lat": lat, "lon": lon,
                "n": len(rows), "n_customers": len(cust_rows), "value": value, "moe": depot_moe,
                "sri": _avg(r.get("_sri") for r in rows),
                "pct_satisfied": pct_satisfied(r["answers"].get("B9_1_1") for r in cust_rows),
                "band": band_for(value), "small": len(rows) < MIN_SAMPLE,
                **depot_detail(rows, cust_rows),
            })
    written = by_depot.get("__written__", [])
    regions = []
    for region, names in Q.DEPOTS:
        rows = [r for n in names for r in by_depot.get(n, [])]
        value = _avg(r.get("_csi") for r in rows)
        regions.append({"label": region, "value": value, "moe": moe_mean(r.get("_csi") for r in rows),
                        "n": len(rows), "band": band_for(value)})

    # Responses over time (cumulative, by day): everything received.
    per_day = Counter(r["submitted_at"].date() for r in received)
    timeline = []
    if per_day:
        day, last, running = min(per_day), max(max(per_day), today or max(per_day)), 0
        while day <= last:
            running += per_day.get(day, 0)
            timeline.append({"date": day.isoformat(), "value": per_day.get(day, 0), "total": running})
            day += timedelta(days=1)

    # Fieldwork quality (sample sizes count the responses that are scored).
    durations = [r["duration_seconds"] for r in received if r.get("duration_seconds")]
    seg_counts = Counter(r["segment"] for r in responses)
    segments = [{"key": k, "label": v["label"], "value": seg_counts.get(k, 0)}
                for k, v in Q.SEGMENTS.items()]

    e5 = option_counts(all_answers, "E5")
    for item in e5["items"]:
        item["correct"] = item["key"] == "fault"

    b91 = [a.get("B9_1_1") for a in cust_answers]
    d10 = [a.get("D1_10_10") for a in stake_answers]
    business_answers = [r["answers"] for r in customers if r["segment"] == "business"]

    sat = pct_satisfied(b91)
    sat_n = sum(1 for r in b91 if r not in (None, "", "NA"))

    return {
        "n": len(responses),
        "n_received": len(received),
        "n_screened": len(received) - len(responses),
        "headline": {
            "ssi": ssi, "ssi_band": band_for(ssi), "ssi_moe": moe(ssi_se),
            "customer_index": customer_index, "customer_band": band_for(customer_index),
            "customer_moe": moe(customer_se),
            "stakeholder_index": stakeholder_index, "stakeholder_band": band_for(stakeholder_index),
            "stakeholder_moe": moe(stakeholder_se),
            "pct_satisfied": sat, "pct_satisfied_moe": moe_pct(sat, sat_n),
            "pct_satisfied_n": sat_n,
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
        "importance": derived_importance(cust_answers),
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
            "rushed": sum(1 for r in received if is_rushed(r)),
            "rushed_excluded": exclude_rushed,
            "rushed_limit_minutes": round(rushed_limit / 60, 1),
            "shared_device": sum(1 for r in received if r.get("device_response_no", 1) > 1),
            "duplicate_attempts": duplicate_attempts,
            "contact_requests": contact_requests,
        },
    }
