from django.urls import path

from . import dashboard, views

app_name = "survey"

urlpatterns = [
    path("dashboard/", dashboard.dashboard, name="dashboard"),
    path("dashboard/export.csv", dashboard.export_csv, name="dashboard_export"),
    path("", views.landing, name="landing"),
    path("start/", views.start, name="start"),
    path("survey/<str:letter>/", views.section, name="section"),
    path("survey/<str:letter>/save/", views.save_draft, name="save"),
    path("thank-you/", views.thanks, name="thanks"),
    path("closed/", views.ineligible, name="ineligible"),
    path("language/<str:code>/", views.set_language, name="language"),
    path("privacy/", views.privacy, name="privacy"),
]
