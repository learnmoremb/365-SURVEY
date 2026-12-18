from django.contrib import admin
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.contrib.auth.decorators import login_not_required
from django.urls import reverse
from django.utils.html import format_html

from .models import ContactRequest, DuplicateAttempt, Participant, Response


class SharedDeviceFilter(admin.SimpleListFilter):
    title = "device"
    parameter_name = "device"

    def lookups(self, request, model_admin):
        return [("shared", "Device used more than once"), ("first", "First response on device")]

    def queryset(self, request, queryset):
        if self.value() == "shared":
            hashes = (Response.objects.filter(device_response_no__gt=1)
                      .values_list("device_hash", flat=True))
            return queryset.filter(device_hash__in=hashes)
        if self.value() == "first":
            return queryset.filter(device_response_no=1)
        return queryset


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ("submitted_at", "segment", "respondent_type", "depot", "language",
                    "duration_seconds", "device_short", "device_response_no", "read_link")
    list_filter = (SharedDeviceFilter, "segment", "respondent_type", "language")
    search_fields = ("depot", "device_hash")
    readonly_fields = [f.name for f in Response._meta.fields]

    @admin.display(description="Answers")
    def read_link(self, obj):
        return format_html('<a href="{}">Read</a>', reverse("survey:response", args=[obj.pk]))

    @admin.display(description="Device")
    def device_short(self, obj):
        return obj.device_hash[:10]


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ("started_at", "status", "finished_at")
    list_filter = ("status",)


@admin.register(DuplicateAttempt)
class DuplicateAttemptAdmin(admin.ModelAdmin):
    list_display = ("attempted_at", "reason", "device_hash", "email_hash")
    list_filter = ("reason",)
    search_fields = ("device_hash", "email_hash")


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ("created_at", "name", "phone", "email")


# Staff who sign in at /admin/ land on the results dashboard. Signing in on
# the way to a particular admin page (?next=/admin/survey/response/…) still
# goes to that page.
_admin_login = admin.site.login


@login_not_required
def login_to_dashboard(request, extra_context=None):
    wanted = request.POST.get(REDIRECT_FIELD_NAME) or request.GET.get(REDIRECT_FIELD_NAME)
    if wanted in (None, "", reverse("admin:index")):
        request.GET = request.GET.copy()
        request.GET[REDIRECT_FIELD_NAME] = reverse("survey:dashboard")
        if REDIRECT_FIELD_NAME in request.POST:
            request.POST = request.POST.copy()
            request.POST[REDIRECT_FIELD_NAME] = reverse("survey:dashboard")
    return _admin_login(request, extra_context)


admin.site.login = login_to_dashboard
admin.site.site_header = "ZESA (Private) Limited · Stakeholder Satisfaction Survey"
admin.site.site_title = "ZESA (Private) Limited survey admin"
