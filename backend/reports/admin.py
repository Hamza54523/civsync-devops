from django.contrib import admin

from reports.data.models import EvidencePhoto, Report, ReportStatusChange


class PhotoInline(admin.TabularInline):
    model = EvidencePhoto
    extra = 0
    readonly_fields = ["image", "content_type", "size_bytes", "uploaded_at"]


class HistoryInline(admin.TabularInline):
    model = ReportStatusChange
    extra = 0
    readonly_fields = ["status", "note", "changed_by", "created_at"]


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["reference", "category", "service_area", "status", "citizen", "created_at"]
    list_filter = ["status", "category", "service_area"]
    search_fields = ["reference", "description"]
    inlines = [PhotoInline, HistoryInline]
