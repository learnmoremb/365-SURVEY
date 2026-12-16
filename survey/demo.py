"""
Sample responses for previewing the dashboard before real data arrives.

They are generated in memory on each request (never saved), with a fixed
seed so the charts look the same every time. The dashboard says plainly when
it is showing them.
"""
import random
from datetime import datetime, time, timedelta

from django.utils import timezone

from . import questions as Q

TYPE_MIX = [("domestic", 52), ("institution", 6), ("agricultural", 7), ("commercial", 10),
            ("mining", 3), ("industrial", 4), ("regulator", 2), ("supplier", 5), ("media", 2),
            ("government", 4), ("local_authority", 3), ("other", 2)]
AGES = [("18-24", 12), ("25-34", 27), ("35-44", 25), ("45-54", 17), ("55-64", 10),
        ("65+", 5), ("pnts", 4)]
# How each dimension tends to score in the sample (mean rating, 1-5).
LEAN = {"B1": 3.9, "B2": 3.1, "B3": 3.3, "B4": 3.4, "B5": 3.8, "B6": 3.0, "B7": 3.5,
        "B8": 3.2, "B9_1": 3.6, "C1_5": 3.3, "D1_10": 3.5}


# Small differences between customer classes, so the class chart is not flat.
CLASS_TILT = {"domestic": -0.1, "institution": 0.15, "agricultural": -0.25, "commercial": 0.1,
              "mining": 0.3, "industrial": 0.2}


def _pick(rng, weighted):
    keys, weights = zip(*weighted)
    return rng.choices(keys, weights=weights)[0]


PRIORITIES = [("fault_response", 30), ("fault_comms", 18), ("fewer_interruptions", 26),
              ("quality", 14), ("billing", 12), ("connections", 15), ("depots", 9),
              ("safety", 7), ("tariffs", 24), ("renewables", 10), ("other", 2)]
CHANNELS = [("sms", 30), ("whatsapp", 34), ("radio", 14), ("tv", 8), ("facebook", 16),
            ("x", 5), ("email", 9), ("website", 6), ("community", 7)]


def _several(rng, weighted, k):
    """k different keys, drawn by weight."""
    pool, chosen = list(weighted), []
    for _ in range(k):
        key = _pick(rng, pool)
        chosen.append(key)
        pool = [p for p in pool if p[0] != key]
    return chosen


def _rating(rng, mu, na=0.04):
    if rng.random() < na:
        return "NA"
    return str(min(5, max(1, round(rng.gauss(mu, 0.95)))))


def _grid(rng, answers, qid, mu, na=0.04):
    q = next(q for L in Q.ORDER for q in Q.SECTIONS[L]["questions"] if q["id"] == qid)
    for i in range(1, len(q["items"]) + 1):
        answers[f"{qid}_{i}"] = _rating(rng, mu, na)


def responses(count=2400, start=None, days=30):
    rng = random.Random(2026)
    depots = [(region, d) for region, ds in Q.DEPOTS for d in ds]
    # Each depot gets its own tilt so the map shows variety.
    tilt = {d: rng.gauss(0, 0.45) for _, d in depots}
    depot_weight = [8 if region == "Harare Region" else 3 + rng.random() * 4 for region, _ in depots]
    tz = timezone.get_current_timezone()
    start = start or timezone.localdate() - timedelta(days=days - 1)
    out = []
    for n in range(count):
        # Front-loaded, like most surveys after launch.
        day = start + timedelta(days=min(days - 1, int(rng.expovariate(1 / 9))))
        moment = timezone.make_aware(datetime.combine(day, time(rng.randint(7, 20), rng.randint(0, 59))), tz)
        rtype = _pick(rng, TYPE_MIX)
        segment = Q.segment_for(rtype)
        _, depot = rng.choices(depots, weights=depot_weight)[0]
        shift = tilt[depot] + CLASS_TILT.get(rtype, 0)
        a = {"A1": _pick(rng, AGES), "A2": "", "A3": depot, "A4": rtype}
        if segment in ("domestic", "business"):
            for qid in ("B1", "B2", "B3", "B4", "B5", "B7", "B8", "B9_1"):
                _grid(rng, a, qid, LEAN[qid] + shift)
            _grid(rng, a, "B6", LEAN["B6"] + shift, na=0.7)
            overall = LEAN["B9_1"] + shift
            a["B9_2"] = min(5, max(1, round(rng.gauss(overall - 0.2, 0.9))))
            a["B9_3"] = _pick(rng, [("much_worse", 4), ("worse", 8), ("same", 30),
                                    ("better", 40), ("much_better", 18)])
            a["B9_4"] = min(10, max(0, round(rng.gauss(overall * 2 - 0.3, 2.1))))
        if segment == "business":
            _grid(rng, a, "C1_5", LEAN["C1_5"] + shift, na=0.15)
            a["C6"] = _pick(rng, [("lt100", 25), ("100-500", 33), ("501-2000", 20),
                                  ("gt2000", 12), ("pnts", 10)])
            a["C7"] = _pick(rng, [("generator", 45), ("solar", 30), ("reduced", 20), ("other", 5)])
        if segment == "stakeholder":
            _grid(rng, a, "D1_10", LEAN["D1_10"] + shift / 2, na=0.06)
            a["D11"] = min(10, max(0, round(rng.gauss(7.2, 1.8))))
        a["E3"] = _several(rng, PRIORITIES, 3)
        if "other" in a["E3"]:
            a["E3_other"] = "Sample answer"
        a["E4"] = _pick(rng, [("clearly", 55), ("somewhat", 33), ("no", 12)])
        a["E5"] = _pick(rng, [("load_shedding", 22), ("fault", 54), ("maintenance", 6), ("not_sure", 18)])
        a["E6"] = _several(rng, CHANNELS, rng.randint(1, 3))
        a["E7"] = "yes" if rng.random() < 0.3 else "no"
        out.append({
            "segment": segment, "respondent_type": rtype, "depot": depot, "answers": a,
            "submitted_at": moment,
            "duration_seconds": max(90, int(rng.gauss(510, 160))),
            "device_response_no": 2 if rng.random() < 0.05 else 1,
        })
    return out
