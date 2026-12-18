from django.urls import path
from django.views.generic import RedirectView

from . import dashboard, responses, tiles, views

app_name = "survey"

urlpatterns = [
    path("dashboard/", dashboard.dashboard, name="dashboard"),
    path("dashboard/export.csv", dashboard.export_csv, name="dashboard_export"),
    path("dashboard/responses/", responses.response_list, name="responses"),
    path("dashboard/responses/<uuid:pk>/", responses.response_detail, name="response"),
    path("dashboard/responses.csv", responses.export_responses, name="responses_export"),
    path("dashboard/said/", responses.said, name="said"),
    path("dashboard/tiles/<int:z>/<int:x>/<int:y>.png", tiles.tile, name="tile"),
    # The survey opens on the consent page; /start/ stays for old links.
    path("", views.start, name="start"),
    path("start/", RedirectView.as_view(pattern_name="survey:start", query_string=True)),
    path("survey/<str:letter>/", views.section, name="section"),
    path("survey/<str:letter>/save/", views.save_draft, name="save"),
    path("thank-you/", views.thanks, name="thanks"),
    path("closed/", views.ineligible, name="ineligible"),
    path("language/<str:code>/", views.set_language, name="language"),
    path("privacy/", views.privacy, name="privacy"),
]
