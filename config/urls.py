from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

site = [
    path("admin/", admin.site.urls),
    path("", include("survey.urls")),
]

if settings.URL_PREFIX:
    # The site lives under /<prefix>/; the bare root just points there.
    urlpatterns = [
        path(f"{settings.URL_PREFIX}/", include(site)),
        path("", RedirectView.as_view(url=f"/{settings.URL_PREFIX}/")),
    ]
else:
    urlpatterns = site
