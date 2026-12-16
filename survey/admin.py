from django.contrib import admin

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
    list_display = ("submitted_at", "segment", "respondent_type", "depot",
                    "duration_seconds", "device_short", "device_response_no")
    list_filter = (SharedDeviceFilter, "segment", "respondent_type")
    search_fields = ("depot", "device_hash")
    readonly_fields = [f.name for f in Response._meta.fields]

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
