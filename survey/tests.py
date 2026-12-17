import re
from datetime import date, datetime
from pathlib import Path

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import analytics as A
from . import questions as Q
from .headlines import THEMES
from .models import Response
from .language import TABLES
from .ndebele import NDEBELE
from .shona import SHONA


def customer(ratings, b6=None, **extra):
    """Answers with every B1-B8 item rated `ratings`, B6 optional."""
    a = {}
    for qid, _, _ in A.DIMENSIONS:
        n = len(A.grid_items(qid))
        value = b6 if qid == "B6" else ratings
        for i in range(1, n + 1):
            a[f"{qid}_{i}"] = value if value is not None else "NA"
    a.update(extra)
    return a


def row(answers, segment="domestic", rtype="domestic", depot="CBD"):
    return {"segment": segment, "respondent_type": rtype, "depot": depot, "answers": answers,
            "submitted_at": timezone.make_aware(datetime(2027, 1, 5, 10)),
            "duration_seconds": 400, "device_response_no": 1}


class ScoringTests(TestCase):
    def test_rating_to_score(self):
        self.assertEqual(A.to_score("1"), 0)
        self.assertEqual(A.to_score("3"), 50)
        self.assertEqual(A.to_score("5"), 100)
        self.assertIsNone(A.to_score("NA"))

    def test_dimension_needs_half_the_items(self):
        a = {"B1_1": "5", "B1_2": "5", "B1_3": "NA", "B1_4": "NA", "B1_5": "NA"}
        self.assertIsNone(A.respondent_dimension(a, "B1"))  # 2 of 5
        a["B1_3"] = "3"
        self.assertAlmostEqual(A.respondent_dimension(a, "B1"), 250 / 3)  # 3 of 5

    def test_missing_b6_weight_is_spread(self):
        weights = A.dimension_weights()
        # All rated 5 except B6 missing: still 100, not 95.
        self.assertEqual(A.respondent_csi(customer("5"), weights), 100)
        # B6 rated 1 (score 0) costs exactly its 5% weight.
        self.assertAlmostEqual(A.respondent_csi(customer("5", b6="1"), weights), 95)

    def test_overall_ssi_and_supporting_measures(self):
        stake = {f"D1_10_{i}": "3" for i in range(1, 11)}
        stake["D11"] = 10
        rows = [
            row(customer("5", B9_1_1="5", B9_4=10)),
            row(customer("4", B9_1_1="2", B9_4=3)),
            row(stake, segment="stakeholder", rtype="regulator"),
        ]
        r = A.build(rows)
        h = r["headline"]
        self.assertEqual(h["customer_index"], 87.5)       # mean of 100 and 75
        self.assertEqual(h["stakeholder_index"], 50.0)
        self.assertEqual(h["ssi"], 80.0)                  # 87.5 × 0.8 + 50 × 0.2
        self.assertEqual(h["ssi_band"]["label"], "Good")
        self.assertEqual(h["pct_satisfied"], 50.0)
        self.assertEqual(h["nps_customers"]["score"], 0)  # one promoter, one detractor
        self.assertEqual(h["nps_stakeholders"]["score"], 100)

    def test_bands(self):
        self.assertEqual(A.band_for(85)["label"], "Excellent")
        self.assertEqual(A.band_for(84.9)["label"], "Good")
        self.assertEqual(A.band_for(39.9)["label"], "Critical")

    @override_settings(SSI_SEGMENT_WEIGHTS={"customers": 50, "stakeholders": 50})
    def test_segment_weights_from_settings(self):
        stake = {f"D1_10_{i}": "1" for i in range(1, 11)}
        r = A.build([row(customer("5")), row(stake, segment="stakeholder", rtype="media")])
        self.assertEqual(r["headline"]["ssi"], 50.0)


class DashboardPageTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user("staff", password="x", is_staff=True)

    def test_staff_only(self):
        res = self.client.get(reverse("survey:dashboard"))
        self.assertEqual(res.status_code, 302)
        self.client.force_login(User.objects.create_user("plain", password="x"))
        self.assertEqual(self.client.get(reverse("survey:dashboard")).status_code, 302)

    def test_empty_live_and_sample(self):
        self.client.force_login(self.staff)
        res = self.client.get(reverse("survey:dashboard"))
        self.assertContains(res, "No responses yet")
        res = self.client.get(reverse("survey:dashboard") + "?data=sample&segment=business&region=Harare+Region")
        self.assertContains(res, "Sample data.")
        self.assertContains(res, 'id="dash-data"')

    def test_live_and_csv(self):
        Response.objects.create(segment="domestic", respondent_type="domestic", depot="CBD",
                                answers=customer("4", B9_1_1="4", B9_4=9, E1="Quick fault repairs"))
        self.client.force_login(self.staff)
        res = self.client.get(reverse("survey:dashboard"))
        self.assertContains(res, "Quick fault repairs")
        csv = self.client.get(reverse("survey:dashboard_export")).content.decode("utf-8-sig")
        self.assertIn("Overall SSI (0-100),All,75.0,1", csv)


def questionnaire_texts():
    """Every English text from questions.py that a respondent sees."""
    yield from (Q.INTRO, Q.CONSENT)
    yield from (word for _, word in Q.SCALE)
    for sec in Q.SECTIONS.values():
        yield sec["title"]
        if "intro" in sec:
            yield sec["intro"]
        for q in sec["questions"]:
            yield from (q[k] for k in ("label", "help", "min_label", "max_label") if k in q)
            yield from q.get("items", [])
            yield from (title for title, _ in q.get("groups", []))
            yield from (text for _, text in Q.all_options(q))
            if q["type"] == "checkbox":
                yield Q.checkbox_hint(q)


class ShonaWordingTests(SimpleTestCase):
    here = Path(__file__).parent

    def assertTranslated(self, texts):
        texts = list(texts)
        for lang, (table, _, months) in TABLES.items():
            self.assertEqual([x for x in texts if x not in table], [], lang)
            self.assertEqual(len(months), 12, lang)

    def test_languages_in_step(self):
        self.assertEqual(list(NDEBELE), list(SHONA))
        for lang in TABLES:
            self.assertTrue((self.here / f"templates/survey/_privacy_{lang}.html").exists(), lang)

    def test_questionnaire(self):
        self.assertTranslated(questionnaire_texts())
        self.assertTranslated(t[k] for t in THEMES for k in ("title", "blurb"))

    def test_templates(self):
        for path in (self.here / "templates").rglob("*.html"):
            self.assertTranslated(re.findall(r'{% t "([^"]+)" %}', path.read_text()))

    def test_error_messages(self):
        for name in ("validation.py", "views.py"):
            src = (self.here / name).read_text()
            found = re.findall(r'errors\[[^\]]+\] = \(?"([^"]+)"', src)
            self.assertTrue(found)
            self.assertTranslated(found)
        self.assertTranslated(["Select exactly 3.", "Select at least 1."])

    def test_script(self):
        src = (self.here / "static/survey/js/survey.js").read_text()
        for lang, (_, script, _) in TABLES.items():
            self.assertEqual(set(re.findall(r'say\("([^"]+)"', src)), set(script), lang)
            for english, text in script.items():
                self.assertEqual(set(re.findall(r"{\w+}", english)), set(re.findall(r"{\w+}", text)))


@override_settings(SURVEY_CLOSES=date(2099, 1, 31))
class LanguageSwitchTests(TestCase):
    def test_switch_and_return(self):
        res = self.client.get(reverse("survey:language", args=["sn"]) + "?next=/start/")
        self.assertRedirects(res, "/start/")
        self.assertContains(self.client.get("/start/"), "Musati matanga")
        self.client.get(reverse("survey:language", args=["nd"]))
        self.assertContains(self.client.get("/start/"), "Lingakaqalisi")
        self.client.get(reverse("survey:language", args=["en"]))
        self.assertContains(self.client.get("/start/"), "Before you start")

    def test_never_leaves_the_site(self):
        for bad in ("https://example.com/", "//example.com/", "nowhere"):
            res = self.client.get(reverse("survey:language", args=["sn"]), {"next": bad})
            self.assertRedirects(res, reverse("survey:landing"))

    def test_every_page_renders_in_each_language(self):
        for lang in TABLES:
            self.client.cookies["zesa_lang"] = lang
            for name in ("landing", "start", "privacy", "thanks", "ineligible"):
                self.assertContains(self.client.get(reverse(f"survey:{name}")), f'<html lang="{lang}">')
        self.assertContains(self.client.get(reverse("survey:privacy")), "Esikuthathayo")

    def test_same_codes_and_answers_kept(self):
        self.client.cookies["zesa_lang"] = "sn"
        self.client.post("/start/", {"email": "a@example.com", "consent": "yes"})
        self.assertContains(self.client.get("/survey/A/"), "Mutengi wepamba")
        self.client.post("/survey/A/save/", {"A1": "25-34", "A2": "Harare"})
        self.client.get(reverse("survey:language", args=["en"]))
        self.assertContains(self.client.get("/survey/A/"), 'value="25-34" checked')
        self.client.get(reverse("survey:language", args=["sn"]))
        self.assertContains(self.client.post("/survey/A/", {}), "Sarudzai mhinduro imwe chete.")
        self.client.post("/survey/A/", {"A1": "25-34", "A2": "Harare", "A3": "CBD", "A4": "domestic"})
        self.assertEqual(self.client.session["answers"]["A"]["A4"], "domestic")
        self.assertContains(self.client.get("/survey/B/"), "Kuvimbika kwemagetsi")
