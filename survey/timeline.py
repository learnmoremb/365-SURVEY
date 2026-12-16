"""
Geometry for the landing-page timeline: a 1 January – 31 December axis.

Every node sits on its true date. When two articles on the same side of the
line would overlap, the later article slides right and an elbow connector
joins it back to its node. Positions are worked out for three layouts, and CSS
picks one with breakpoints:

  wide    - desktop, the timeline runs behind the intro card, two lanes
  compact - tablets and phones, a strip under the card, two lanes
  single  - very short screens, one lane under the line
"""
import calendar
from datetime import date

from .headlines import HEADLINES, YEAR

COLOURS = ["navy", "yellow", "red", "cyan", "green"]

LAYOUTS = {
    #          px/day  article width  same-lane gap  lead-in  two lanes
    "wide":    {"ppd": 12, "w": 230, "gap": 250, "pad": 120, "lanes": 2},
    "compact": {"ppd": 7,  "w": 168, "gap": 184, "pad": 60,  "lanes": 2},
    "single":  {"ppd": 6,  "w": 150, "gap": 166, "pad": 48,  "lanes": 1},
}


def _layout(items, cfg):
    last_in_lane = {}
    placed = []
    for i, h in enumerate(items):
        lane = (i % 2) if cfg["lanes"] == 2 else 1  # 0 = above, 1 = below
        node = cfg["pad"] + h["day"] * cfg["ppd"]
        art = node - 14
        if lane in last_in_lane:
            art = max(art, last_in_lane[lane] + cfg["gap"])
        last_in_lane[lane] = art
        elbow_left = min(node, art + 14)
        elbow_w = abs(art + 14 - node)
        placed.append({"lane": lane, "node": node, "art": art,
                       "elbow_left": elbow_left, "elbow_w": elbow_w})
    year_end = cfg["pad"] + 364 * cfg["ppd"]
    last_art = max((p["art"] for p in placed), default=0)
    width = max(year_end, last_art + cfg["w"]) + cfg["pad"] * 2
    return placed, width, year_end


def build():
    start = date(YEAR, 1, 1)
    items = []
    for i, h in enumerate(HEADLINES):
        day = (h["date"] - start).days
        month_index = h["date"].month - 1
        image = h.get("image", "bulb")
        if "." not in image:
            image += ".svg"
        items.append({**h, "day": day, "colour": COLOURS[month_index % len(COLOURS)],
                      "image": f"survey/img/journey/{image}",
                      "photo": not image.endswith(".svg")})

    widths, ends, per_layout = {}, {}, {}
    for name, cfg in LAYOUTS.items():
        placed, widths[name], ends[name] = _layout(items, cfg)
        per_layout[name] = placed

    for i, item in enumerate(items):
        item["geo"] = {name: per_layout[name][i] for name in LAYOUTS}

    # Month segments of the line, each in a crest colour, plus tick labels.
    months = []
    for m in range(1, 13):
        first = (date(YEAR, m, 1) - start).days
        days = calendar.monthrange(YEAR, m)[1]
        months.append({
            "label": calendar.month_abbr[m].upper(),
            "colour": COLOURS[(m - 1) % len(COLOURS)],
            "geo": {name: {"x": cfg["pad"] + first * cfg["ppd"], "w": days * cfg["ppd"]}
                    for name, cfg in LAYOUTS.items()},
        })

    return {
        "year": YEAR,
        "items": items,
        "months": months,
        "width": widths,
        "start": {name: cfg["pad"] for name, cfg in LAYOUTS.items()},
        "end": ends,
    }
