from django.contrib import admin
from django.utils import timezone

from .models import DebatePost, DebateReport, DebateTopic


@admin.register(DebateTopic)
class DebateTopicAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "published_at")
    list_filter = ("category", "status")
    search_fields = ("title", "prompt")
    prepopulated_fields = {"slug": ("title",)}
    list_per_page = 50

    def save_model(self, request, obj, form, change):
        if (
            obj.status in (DebateTopic.Status.OPEN, DebateTopic.Status.CLOSED)
            and not obj.published_at
        ):
            obj.published_at = timezone.now()
        super().save_model(request, obj, form, change)


@admin.register(DebatePost)
class DebatePostAdmin(admin.ModelAdmin):
    list_display = ("author_alias", "topic", "parent", "status", "created_at")
    list_filter = ("status", "topic__category", "created_at")
    search_fields = ("author_alias", "body", "topic__title")
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 50


@admin.register(DebateReport)
class DebateReportAdmin(admin.ModelAdmin):
    list_display = ("post", "reason", "status", "created_at", "reviewed_at")
    list_filter = ("status", "reason", "created_at")
    search_fields = ("post__author_alias", "post__body", "post__topic__title")
    readonly_fields = ("created_at",)
    list_editable = ("status",)
    list_per_page = 50

    def save_model(self, request, obj, form, change):
        if obj.status != DebateReport.Status.OPEN and not obj.reviewed_at:
            obj.reviewed_at = timezone.now()
        super().save_model(request, obj, form, change)
