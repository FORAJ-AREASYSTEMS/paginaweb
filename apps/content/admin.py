from django import forms
from django.contrib import admin
from django.db import models

from .models import (
    Event,
    FrequentlyAskedQuestion,
    InstitutionalContent,
    TeamMember,
    VolunteerOpportunity,
    VolunteerResource,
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


@admin.register(VolunteerResource)
class VolunteerResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "resource_type", "publication_status", "updated_at")
    list_filter = ("resource_type", "publication_status", "updated_at")
    search_fields = ("title", "description", "slug")
    readonly_fields = ("updated_at",)
    prepopulated_fields = {"slug": ("title",)}
    formfield_overrides = {
        models.FileField: {"widget": forms.FileInput},
    }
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


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "instagram_handle", "display_order", "is_published")
    list_filter = ("is_published",)
    search_fields = ("name", "nickname", "role", "instagram_handle", "quote")
    list_editable = ("display_order", "is_published")
    list_per_page = 50
