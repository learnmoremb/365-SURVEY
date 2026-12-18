"""
Storage is split, as the questionnaire's privacy guideline asks:

* Participant      - who has taken part: keyed hashes of the email address and
                     device code, used only to stop duplicate responses.
* Response         - the answers, plus a hashed device code and its sequence
                     number on that device, for data cleaning. No email or name.
* ContactRequest   - optional details from E7, kept in their own table.
* DuplicateAttempt - every blocked attempt to answer again, for data cleaning.

Scoring (the SSI) is deliberately not implemented yet.
"""
import uuid

from django.db import models


class Participant(models.Model):
    STATUS = [("started", "Started"), ("completed", "Completed"), ("ineligible", "Under 18")]

    email_hash = models.CharField(max_length=64, unique=True)
    device_hash = models.CharField(max_length=64, db_index=True)
    status = models.CharField(max_length=12, choices=STATUS, default="started")
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.email_hash[:10]}… ({self.status})"


class Response(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    segment = models.CharField(max_length=12)          # domestic / business / stakeholder
    respondent_type = models.CharField(max_length=20)  # the A4 answer
    depot = models.CharField(max_length=120, blank=True)
    language = models.CharField(blank=True, default="", max_length=2,
                                help_text="Language the survey was answered in: en, sn or nd")
    answers = models.JSONField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    duration_seconds = models.PositiveIntegerField(null=True, blank=True)
    # Data cleaning: responses sharing a device_hash came from the same browser.
    device_hash = models.CharField(max_length=64, blank=True, db_index=True)
    device_response_no = models.PositiveSmallIntegerField(
        default=1, help_text="1 for the first response from this device, 2 for the second, …")

    class Meta:
        ordering = ["-submitted_at"]

    @property
    def shared_device(self):
        return self.device_response_no > 1

    def __str__(self):
        return f"{self.segment} · {self.depot} · {self.submitted_at:%Y-%m-%d}"


class ContactRequest(models.Model):
    response = models.OneToOneField(Response, on_delete=models.CASCADE, related_name="contact")
    name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.CharField(max_length=254, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class DuplicateAttempt(models.Model):
    REASONS = [("email", "Email already used"), ("device", "Device limit reached")]

    reason = models.CharField(max_length=10, choices=REASONS)
    email_hash = models.CharField(max_length=64, db_index=True)
    device_hash = models.CharField(max_length=64, db_index=True)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-attempted_at"]
