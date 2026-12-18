import re
from datetime import date, datetime
from pathlib import Path

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import analytics as A
from . import questions as Q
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
        a = {"B4_1": "5", "B4_2": "NA", "B4_3": "NA"}       # B4_4 skipped
        self.assertIsNone(A.respondent_dimension(a, "B4"))  # 1 of 4
        a["B4_3"] = "3"
        self.assertAlmostEqual(A.respondent_dimension(a, "B4"), 75)  # 2 of 4

    def test_missing_b6_weight_is_spread(self):
        weights = A.dimension_weights()
        # All rated 5 except B6 missing: still 100, not 95.
        self.assertEqual(A.respondent_csi(customer("5"), weights), 100)
        # B6 rated 1 (score 0) costs exactly its 5% weight.
        self.assertAlmostEqual(A.respondent_csi(customer("5", b6="1"), weights), 95)

    def test_overall_ssi_and_supporting_measures(self):
        stake = {f"D1_10_{i}": "3" for i in range(1, 11)}
        rows = [
            row(customer("5", B9_1_1="5")),
            row(customer("4", B9_1_1="2")),
            row(stake, segment="stakeholder", rtype="regulator"),
        ]
        r = A.build(rows)
        h = r["headline"]
        self.assertEqual(h["customer_index"], 87.5)       # mean of 100 and 75
        self.assertEqual(h["stakeholder_index"], 50.0)
        self.assertEqual(h["ssi"], 80.0)                  # 87.5 × 0.8 + 50 × 0.2
        self.assertEqual(h["ssi_band"]["label"], "Good")
        self.assertEqual(h["pct_satisfied"], 50.0)
        self.assertNotIn("nps_customers", h)

    def test_bands(self):
        self.assertEqual(A.band_for(85)["label"], "Excellent")
        self.assertEqual(A.band_for(84.9)["label"], "Good")
        self.assertEqual(A.band_for(39.9)["label"], "Critical")

    @override_settings(SSI_SEGMENT_WEIGHTS={"customers": 50, "stakeholders": 50})
    def test_segment_weights_from_settings(self):
        stake = {f"D1_10_{i}": "1" for i in range(1, 11)}
        r = A.build([row(customer("5")), row(stake, segment="stakeholder", rtype="media")])
        self.assertEqual(r["headline"]["ssi"], 50.0)


class ExtraMeasureTests(TestCase):
    def test_margin_of_error_of_a_mean(self):
        # Scores 0 and 100: sd 70.71, se 50, so ±98.0.
        self.assertEqual(A.moe_mean([0, 100]), 98.0)
        self.assertIsNone(A.moe_mean([50]))

    def test_margin_of_error_of_a_percentage(self):
        self.assertEqual(A.moe_pct(50, 400), 4.9)   # the textbook ±4.9 at n = 400
        self.assertIsNone(A.moe_pct(50, 1))

    def test_ssi_margin_combines_both_groups(self):
        stake = lambda v: {f"D1_10_{i}": v for i in range(1, 11)}
        rows = [row(customer("5")), row(customer("1")),
                row(stake("5"), segment="stakeholder", rtype="media"),
                row(stake("1"), segment="stakeholder", rtype="media")]
        h = A.build(rows)["headline"]
        self.assertEqual(h["customer_moe"], 98.0)
        self.assertEqual(h["stakeholder_moe"], 98.0)
        # sqrt(0.8² × 50² + 0.2² × 50²) × 1.96
        self.assertEqual(h["ssi_moe"], 80.8)

    def test_rushed_responses_are_left_out_of_scores(self):
        fast = row(customer("1"))
        fast["duration_seconds"] = 60
        r = A.build([row(customer("5")), fast])
        self.assertEqual(r["headline"]["customer_index"], 100.0)
        self.assertEqual(r["n"], 1)
        self.assertEqual(r["n_received"], 2)
        self.assertEqual(r["quality"]["rushed"], 1)
        self.assertEqual(r["timeline"][-1]["total"], 2)

    @override_settings(SURVEY_EXCLUDE_RUSHED=False)
    def test_rushed_screening_can_be_turned_off(self):
        fast = row(customer("1"))
        fast["duration_seconds"] = 60
        self.assertEqual(A.build([row(customer("5")), fast])["headline"]["customer_index"], 50.0)

    def test_derived_importance(self):
        # B1 moves with B9.1, every other dimension stays at 3: all weight goes to B1.
        rows = []
        for v in ("1", "3", "5"):
            a = customer("3", B9_1_1=v)
            for i in range(1, len(A.grid_items("B1")) + 1):
                a[f"B1_{i}"] = v
            rows.append(a)
        imp = {d["key"]: d for d in A.derived_importance(rows)}
        self.assertEqual(imp["B1"]["r"], 1.0)
        self.assertEqual(imp["B1"]["derived"], 100.0)
        self.assertEqual(imp["B2"]["derived"], 0.0)
        self.assertEqual(imp["B1"]["set"], 20.0)


class DepotDetailTests(TestCase):
    def test_depot_popup_figures(self):
        a = customer("5", B9_1_1="5", E3=["fault_response", "billing"])
        b = customer("1", B9_1_1="1", E3=["fault_response"])
        d = next(x for x in A.build([row(a), row(b)])["depots"] if x["name"] == "CBD")
        self.assertEqual(d["segments"]["domestic"], 2)
        self.assertEqual(d["dims"][0]["key"], "B1")
        self.assertEqual(d["dims"][0]["value"], 50.0)
        self.assertEqual(d["priorities"][0]["pct"], 100.0)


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
                                answers=customer("4", B9_1_1="4", B1D="3-6h", E1="Quick fault repairs"))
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

    def test_templates(self):
        for path in (self.here / "templates").rglob("*.html"):
            self.assertTranslated(re.findall(r'{% t "([^"]+)" %}', path.read_text()))

    def test_error_messages(self):
        for name in ("validation.py", "views.py"):
            src = (self.here / name).read_text()
            found = re.findall(r'errors\[[^\]]+\] = \(?"([^"]+)"', src)
            self.assertTrue(found)
            self.assertTranslated(found)
        self.assertTranslated(["Select up to 3."])

    def test_script(self):
        src = (self.here / "static/survey/js/survey.js").read_text()
        for lang, (_, script, _) in TABLES.items():
            self.assertEqual(set(re.findall(r'say\("([^"]+)"', src)), set(script), lang)
            for english, text in script.items():
                self.assertEqual(set(re.findall(r"{\w+}", english)), set(re.findall(r"{\w+}", text)))


@override_settings(SURVEY_CLOSES=date(2099, 1, 31))
class LanguageSwitchTests(TestCase):
    def test_consent_page_is_the_home_page(self):
        self.assertContains(self.client.get("/"), 'id="start-form"')
        self.assertRedirects(self.client.get("/start/"), "/")

    def test_switch_and_return(self):
        res = self.client.get(reverse("survey:language", args=["sn"]) + "?next=/")
        self.assertRedirects(res, "/")
        self.assertContains(self.client.get("/"), "Musati matanga")
        self.client.get(reverse("survey:language", args=["nd"]))
        self.assertContains(self.client.get("/"), "Lingakaqalisi")
        self.client.get(reverse("survey:language", args=["en"]))
        self.assertContains(self.client.get("/"), "Before you start")

    def test_never_leaves_the_site(self):
        for bad in ("https://example.com/", "//example.com/", "nowhere"):
            res = self.client.get(reverse("survey:language", args=["sn"]), {"next": bad})
            self.assertRedirects(res, reverse("survey:start"))

    def test_every_page_renders_in_each_language(self):
        for lang in TABLES:
            self.client.cookies["zesa_lang"] = lang
            for name in ("start", "privacy", "thanks", "ineligible"):
                self.assertContains(self.client.get(reverse(f"survey:{name}")), f'<html lang="{lang}">')
        self.assertContains(self.client.get(reverse("survey:privacy")), "Esikuthathayo")

    def test_same_codes_and_answers_kept(self):
        self.client.cookies["zesa_lang"] = "sn"
        self.client.post("/", {"identity": "a@example.com", "consent": "yes"})
        self.assertContains(self.client.get("/survey/A/"), "Mutengi wepamba")
        self.client.post("/survey/A/save/", {"A1": "25-34", "A3": "CBD"})
        self.client.get(reverse("survey:language", args=["en"]))
        self.assertContains(self.client.get("/survey/A/"), 'value="25-34" checked')
        self.client.get(reverse("survey:language", args=["sn"]))
        self.assertContains(self.client.post("/survey/A/", {}), "Sarudzai mhinduro imwe chete.")
        res = self.client.post("/survey/A/", fill("A", A4="domestic") | fill("B"))
        self.assertRedirects(res, "/survey/E/")
        self.assertEqual(self.client.session["answers"]["A"]["A4"], "domestic")
        self.assertContains(self.client.get("/survey/A/"), "Kuvimbika kwemagetsi")


def fill(letter, **override):
    """A complete, valid POST for one part of the questionnaire."""
    data = {}
    for q in Q.SECTIONS[letter]["questions"]:
        kind, qid = q["type"], q["id"]
        if kind == "grid":
            data.update({f"{qid}_{i}": "4" for i in range(1, len(q["items"]) + 1)})
        elif kind == "linear":
            data[qid] = str(q["max"])
        elif kind == "checkbox":
            data[qid] = [v for v, _ in Q.all_options(q)][: q.get("max") or 1]
        elif kind in ("radio", "contact"):
            data[qid] = next(v for v, _ in Q.all_options(q) if v not in ("under18", "other"))
        elif kind == "depot":
            data[qid] = "CBD"
        else:
            data[qid] = "Sample answer"
    data.update(override)
    return data


class IdentityTests(SimpleTestCase):
    def test_email_and_phone_forms(self):
        from .views import normalise_identity as norm
        self.assertEqual(norm(" Name@Example.com "), "name@example.com")
        for same in ("0772 123 456", "772123456", "+263 772 123 456", "263772123456",
                     "00263772123456", "+263 (0)772-123-456"):
            self.assertEqual(norm(same), "+263772123456", same)
        self.assertEqual(norm("+44 7700 900123"), "+447700900123")
        for bad in ("", "name@", "12345", "0772 123", "hello"):
            self.assertIsNone(norm(bad), bad)


@override_settings(SURVEY_CLOSES=date(2099, 1, 31))
class SamePageRoutingTests(TestCase):
    def setUp(self):
        self.client.post("/", {"identity": "0772 123 456", "consent": "yes"})

    def test_phone_formats_are_one_person(self):
        from .models import Participant
        self.client.post("/", {"identity": "+263772123456", "consent": "yes"})
        self.assertEqual(Participant.objects.count(), 1)
        res = self.client.post("/", {"identity": "not a number", "consent": "yes"})
        self.assertContains(res, "Enter a valid email address or mobile number")

    def test_every_type_on_page_one(self):
        page = self.client.get("/survey/A/").content.decode()
        self.assertIn('data-segments="domestic business"', page)  # B
        self.assertIn('data-segments="business"', page)           # C
        self.assertIn('data-segments="stakeholder"', page)        # D
        self.assertIn('data-segment="business"', page)            # on the A4 options
        self.assertIn('id="type-wait"', page)
        # The old part addresses lead back to page 1, and E waits for page 1.
        for part in ("B", "C", "D", "E"):
            self.assertRedirects(self.client.get(f"/survey/{part}/"), "/survey/A/")

    def test_only_a4_is_required(self):
        res = self.client.post("/survey/A/", {"A1": "25-34"})
        self.assertContains(res, "Choose one option.")  # A4 decides what follows
        # Everything else may be skipped, and skipped rows are simply not stored.
        res = self.client.post("/survey/A/", {"A4": "mining", "B1_1": "4"})
        self.assertRedirects(res, "/survey/E/")
        self.assertEqual(sorted(self.client.session["answers"]), ["A", "B", "C"])
        self.assertEqual(self.client.session["answers"]["B"], {"B1_1": "4"})
        res = self.client.post("/survey/E/", {})
        self.assertRedirects(res, reverse("survey:thanks"))
        r = Response.objects.get()
        self.assertEqual((r.segment, r.answers["B1_1"]), ("business", "4"))

    def test_answers_given_must_be_valid(self):
        self.client.post("/survey/A/", {"A4": "domestic"})
        res = self.client.post("/survey/E/", {"E3": ["safety", "billing", "depots", "tariffs"]})
        self.assertContains(res, "Select up to 3.")

    def test_changing_type_swaps_and_drops_answers(self):
        self.client.post("/survey/A/", fill("A", A4="domestic") | fill("B"))
        res = self.client.post("/survey/A/", fill("A", A4="media") | fill("B") | fill("D"))
        self.assertRedirects(res, "/survey/E/")
        self.assertEqual(sorted(self.client.session["answers"]), ["A", "D"])
        # Autosave keeps drafts only for the type on show.
        self.client.post("/survey/A/save/", fill("A", A4="domestic") | fill("B"))
        self.assertIn("B", self.client.session["drafts"])
        self.client.post("/survey/A/save/", fill("A", A4="regulator"))
        self.assertNotIn("B", self.client.session["drafts"])

    def test_full_response_saved(self):
        self.client.post("/survey/A/", fill("A", A4="government") | fill("D"))
        res = self.client.post("/survey/E/", fill("E", E7="no"))
        self.assertRedirects(res, reverse("survey:thanks"))
        r = Response.objects.get()
        self.assertEqual((r.segment, r.respondent_type), ("stakeholder", "government"))
        self.assertIn("D1_10_10", r.answers)
        self.assertNotIn("B1_1", r.answers)


class AdminLoginTests(TestCase):
    def setUp(self):
        User.objects.create_user("staff", password="pw-for-tests-only", is_staff=True)
        self.login = {"username": "staff", "password": "pw-for-tests-only"}

    def test_sign_in_goes_to_dashboard(self):
        for url in ("/admin/login/", "/admin/login/?next=/admin/"):
            res = self.client.post(url, self.login)
            self.assertRedirects(res, reverse("survey:dashboard"), fetch_redirect_response=False)
            self.client.logout()

    def test_other_admin_pages_still_reached(self):
        res = self.client.post("/admin/login/?next=/admin/survey/response/", self.login)
        self.assertRedirects(res, "/admin/survey/response/", fetch_redirect_response=False)

    def test_dashboard_link_on_admin(self):
        self.client.post("/admin/login/", self.login)
        self.assertContains(self.client.get("/admin/"), 'href="/dashboard/"')
        # Any admin page this staff account may open (it has no model permissions).
        self.assertContains(self.client.get("/admin/password_change/"), "Results dashboard")


class ResponsePagesTests(TestCase):
    def setUp(self):
        answers = fill("A", A4="commercial", A4_other="") | fill("B") | fill("C", C7="other")
        answers |= fill("E", E1="Quick fault repairs", E2="Tokens take too long")
        answers["C7_other"] = "Borrowed a neighbour's generator"
        answers["B2_2"] = "NA"
        self.r = Response.objects.create(segment="business", respondent_type="commercial", depot="Gweru Urban",
                                         answers=answers, language="sn", duration_seconds=420)
        Response.objects.create(segment="stakeholder", respondent_type="media", depot="CBD",
                                answers=fill("A", A4="media") | fill("D") | fill("E", E1="Good updates"))
        self.client.force_login(User.objects.create_user("staff", password="x", is_staff=True))

    def test_staff_only(self):
        self.client.logout()
        for url in ("/dashboard/responses/", f"/dashboard/responses/{self.r.pk}/", "/dashboard/said/",
                    "/dashboard/responses.csv"):
            self.assertEqual(self.client.get(url).status_code, 302, url)

    def test_list_and_filters(self):
        res = self.client.get("/dashboard/responses/")
        self.assertContains(res, "2 of 2 responses")
        self.assertContains(res, "Tokens take too long")
        self.assertContains(res, "ChiShona")
        res = self.client.get("/dashboard/responses/?q=token")
        self.assertContains(res, "1 of 2 responses")
        res = self.client.get("/dashboard/responses/?segment=stakeholder&region=Harare+Region")
        self.assertContains(res, "Good updates")
        self.assertNotContains(res, "Tokens take too long")

    def test_detail_reads_in_words(self):
        res = self.client.get(f"/dashboard/responses/{self.r.pk}/")
        self.assertContains(res, "Commercial")
        self.assertContains(res, "Overall reliability of your electricity supply")
        self.assertContains(res, "Not applicable / no experience")
        self.assertContains(res, "Other: Borrowed a neighbour&#x27;s generator")
        self.assertContains(res, "5 (on a scale of 1 = Far below to 5 = Far above)")
        self.assertContains(res, "Up to 3 hours")
        self.assertContains(res, "Answered in ChiShona")

    def test_what_people_said(self):
        res = self.client.get("/dashboard/said/")
        self.assertContains(res, "Quick fault repairs")
        self.assertContains(res, "Good updates")
        self.assertContains(res, "Borrowed a neighbour")
        self.assertContains(self.client.get("/dashboard/said/?language=en"), "Good updates")
        self.assertNotContains(self.client.get("/dashboard/said/?language=en"), "Quick fault repairs")

    def test_csv_one_row_per_response(self):
        text = self.client.get("/dashboard/responses.csv").content.decode("utf-8-sig")
        lines = text.strip().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertIn("B1_1 Overall reliability of your electricity supply", lines[0])
        self.assertIn("Tokens take too long", text)
        self.assertIn("ChiShona", text)

    def test_admin_links_to_readable_page(self):
        self.client.force_login(User.objects.create_superuser("admin", password="x"))
        self.assertContains(self.client.get("/admin/survey/response/"), f"/dashboard/responses/{self.r.pk}/")


@override_settings(SURVEY_CLOSES=date(2099, 1, 31))
class LanguageRecordedTests(TestCase):
    def test_response_keeps_its_language(self):
        self.client.cookies["zesa_lang"] = "nd"
        self.client.post("/", {"identity": "b@example.com", "consent": "yes"})
        self.client.post("/survey/A/", fill("A", A4="media") | fill("D"))
        self.client.post("/survey/E/", fill("E", E7="no"))
        self.assertEqual(Response.objects.get().language, "nd")


class TileCacheTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_user("staff", password="x", is_staff=True))

    def test_fetched_once_then_served_from_disk(self):
        import tempfile
        from unittest import mock
        from . import tiles
        with tempfile.TemporaryDirectory() as d, override_settings(MAP_TILE_CACHE_DIR=Path(d)), \
                mock.patch.object(tiles, "_fetch", return_value=b"\x89PNG tile") as fetch:
            url = reverse("survey:tile", args=[7, 74, 70])     # Harare
            for _ in range(2):
                res = self.client.get(url)
                self.assertEqual(b"".join(res.streaming_content), b"\x89PNG tile")
            self.assertEqual(fetch.call_count, 1)
            self.assertIn("max-age", res["Cache-Control"])
            # Outside Zimbabwe, or a zoom the map does not use: never fetched.
            self.assertEqual(self.client.get(reverse("survey:tile", args=[7, 10, 10])).status_code, 404)
            self.assertEqual(self.client.get(reverse("survey:tile", args=[2, 2, 2])).status_code, 404)
            self.assertEqual(fetch.call_count, 1)

    def test_staff_only(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("survey:tile", args=[7, 74, 70])).status_code, 302)
