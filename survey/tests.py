from datetime import datetime

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import analytics as A
from .models import Response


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
