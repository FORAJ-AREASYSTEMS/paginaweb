from django.contrib import admin

from .models import (
    Event,
    FrequentlyAskedQuestion,
    InstitutionalContent,
    VolunteerOpportunity,
)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("name", "event_date", "status", "is_published")
    list_filter = ("status", "is_published", "event_date")
    search_fields = ("name", "description", "location")
    list_per_page = 50


@admin.register(VolunteerOpportunity)
class VolunteerOpportunityAdmin(admin.ModelAdmin):
    list_display = ("name", "registration_status", "published_at", "is_published")
    list_filter = ("registration_status", "is_published", "published_at")
    search_fields = ("name", "description", "requirements")
    list_per_page = 50


@admin.register(FrequentlyAskedQuestion)
class FrequentlyAskedQuestionAdmin(admin.ModelAdmin):
    list_display = ("question", "category", "is_published", "created_at")
    list_filter = ("category", "is_published", "created_at")
    search_fields = ("question", "answer")
    readonly_fields = ("created_at",)
    list_per_page = 50


@admin.register(InstitutionalContent)
class InstitutionalContentAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "publication_status", "updated_at")
    list_filter = ("category", "publication_status", "updated_at")
    search_fields = ("title", "description")
    readonly_fields = ("updated_at",)
    list_per_page = 50
