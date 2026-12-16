"""
Server-side reading and checking of one section's answers.

The browser checks the same rules as the respondent works, but the server is
the authority: a section is accepted only when every question in it is filled.
"""
from .questions import SCALE, all_options

SCALE_VALUES = {v for v, _ in SCALE}
MAX_TEXT = 2000


def _clean(text, limit=MAX_TEXT):
    return (text or "").strip()[:limit]


def read_section(section, post):
    """Return (answers, errors) for one section from request.POST."""
    answers, errors = {}, {}
    for q in section["questions"]:
        qid, kind = q["id"], q["type"]

        if kind == "radio":
            val = post.get(qid, "")
            valid = {v for v, _ in all_options(q)}
            if val not in valid:
                errors[qid] = "Choose one option."
                continue
            answers[qid] = val
            if q.get("other") == val:
                other = _clean(post.get(f"{qid}_other"), 200)
                if not other:
                    errors[qid] = "Please specify."
                answers[f"{qid}_other"] = other

        elif kind == "checkbox":
            valid = {v for v, _ in all_options(q)}
            vals = [v for v in post.getlist(qid) if v in valid]
            lo, hi = q.get("min", 1), q.get("max")
            if lo and hi and lo == hi and len(vals) != lo:
                errors[qid] = f"Select exactly {lo}."
            elif len(vals) < lo:
                errors[qid] = f"Select at least {lo}."
            elif hi and len(vals) > hi:
                errors[qid] = f"Select no more than {hi}."
            answers[qid] = vals
            if q.get("other") in vals:
                other = _clean(post.get(f"{qid}_other"), 200)
                if not other:
                    errors[qid] = "Please specify “Other”."
                answers[f"{qid}_other"] = other

        elif kind == "dropdown":
            val = _clean(post.get(qid), 120)
            if not val:
                errors[qid] = "Choose or type your town."
            answers[qid] = val

        elif kind == "depot":
            val = _clean(post.get(qid), 120)
            if val == "__other__":
                val = _clean(post.get(f"{qid}_other"), 120)
                answers[f"{qid}_written"] = True
            if not val:
                errors[qid] = "Choose your depot or type it in."
            answers[qid] = val

        elif kind in ("short", "paragraph"):
            val = _clean(post.get(qid))
            if not val:
                errors[qid] = "This question needs an answer."
            answers[qid] = val

        elif kind == "grid":
            missing = 0
            for i, _ in enumerate(q["items"], start=1):
                key = f"{qid}_{i}"
                val = post.get(key, "")
                if val in SCALE_VALUES:
                    answers[key] = val
                else:
                    missing += 1
            if missing:
                errors[qid] = ("Rate every row (choose N/A where it does not apply)."
                               if len(q["items"]) > 1 else "Choose one option.")

        elif kind == "linear":
            val = post.get(qid, "")
            if not (val.isdigit() and q["min"] <= int(val) <= q["max"]):
                errors[qid] = "Choose a number on the scale."
            else:
                answers[qid] = int(val)

        elif kind == "contact":
            val = post.get(qid, "")
            if val not in ("yes", "no"):
                errors[qid] = "Choose Yes or No."
                continue
            answers[qid] = val
            # Contact details are optional and are stored apart from the answers.
            if val == "yes":
                answers["_contact"] = {
                    "name": _clean(post.get("E7_name"), 120),
                    "phone": _clean(post.get("E7_phone"), 40),
                    "email": _clean(post.get("E7_email"), 254),
                }

    return answers, errors
