"""
Server-side reading and checking of one section's answers.

The browser checks the same rules as the respondent works, but the server is
the authority. Respondents may skip any question except those marked
"required" (A4, which decides the questions that follow); an answer that is
given must still be valid.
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
        required = q.get("required", False)

        if kind == "radio":
            val = post.get(qid, "")
            valid = {v for v, _ in all_options(q)}
            if val not in valid:
                if required:
                    errors[qid] = "Choose one option."
                continue
            answers[qid] = val
            if q.get("other") == val:
                answers[f"{qid}_other"] = _clean(post.get(f"{qid}_other"), 200)

        elif kind == "checkbox":
            valid = {v for v, _ in all_options(q)}
            vals = [v for v in post.getlist(qid) if v in valid]
            hi = q.get("max")
            if hi and len(vals) > hi:
                errors[qid] = f"Select up to {hi}."
            answers[qid] = vals
            if q.get("other") in vals:
                answers[f"{qid}_other"] = _clean(post.get(f"{qid}_other"), 200)

        elif kind == "depot":
            val = _clean(post.get(qid), 120)
            if val == "__other__":
                val = _clean(post.get(f"{qid}_other"), 120)
                answers[f"{qid}_written"] = True
            answers[qid] = val

        elif kind in ("short", "paragraph"):
            answers[qid] = _clean(post.get(qid))

        elif kind == "grid":
            # Rows left blank are skipped; the index treats them like N/A.
            for i, _ in enumerate(q["items"], start=1):
                key = f"{qid}_{i}"
                val = post.get(key, "")
                if val in SCALE_VALUES:
                    answers[key] = val

        elif kind == "linear":
            val = post.get(qid, "")
            if not val:
                continue
            if not (val.isdigit() and q["min"] <= int(val) <= q["max"]):
                errors[qid] = "Choose a number on the scale."
            else:
                answers[qid] = int(val)

        elif kind == "contact":
            val = post.get(qid, "")
            if val not in ("yes", "no"):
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
