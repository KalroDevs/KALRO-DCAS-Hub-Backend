# apps/analytics/admin.py
from django.contrib import admin
from .models import AdvisoryEffectiveness, FarmerActivityLog, CropConditionReport


@admin.register(AdvisoryEffectiveness)
class AdvisoryEffectivenessAdmin(admin.ModelAdmin):
    list_display = ['advisory', 'farmer', 'feedback_source', 'advisory_followed', 'satisfaction_rating', 'created_at']
    list_filter = ['feedback_source', 'advisory_followed', 'satisfaction_rating', 'created_at']
    search_fields = ['advisory__id', 'farmer__farmer_name', 'farmer_comments']
    autocomplete_fields = ['advisory', 'farmer', 'verified_by_agent']
    date_hierarchy = 'created_at'


@admin.register(FarmerActivityLog)
class FarmerActivityLogAdmin(admin.ModelAdmin):
    list_display = ['farmer', 'activity_type', 'channel', 'timestamp']
    list_filter = ['activity_type', 'channel', 'timestamp']
    search_fields = ['farmer__farmer_name']
    autocomplete_fields = ['farmer']
    date_hierarchy = 'timestamp'
    readonly_fields = [field.name for field in FarmerActivityLog._meta.fields if field.name != 'id']


@admin.register(CropConditionReport)
class CropConditionReportAdmin(admin.ModelAdmin):
    list_display = ['farmer', 'farm_plot', 'report_date', 'crop_health', 'requires_follow_up']
    list_filter = ['crop_health', 'pest_observed', 'disease_observed', 'requires_follow_up', 'report_date']
    search_fields = ['farmer__farmer_name', 'pest_type', 'disease_type']
    autocomplete_fields = ['farmer', 'farm_plot']
    date_hierarchy = 'report_date'