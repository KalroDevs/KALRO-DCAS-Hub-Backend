# apps/reports/admin.py
from django.contrib import admin
from .models import AdvisoryReport, StaffProductivityReport, ChannelPerformanceReport, FarmerEngagementReport


@admin.register(AdvisoryReport)
class AdvisoryReportAdmin(admin.ModelAdmin):
    list_display = ['report_date', 'report_period', 'county', 'total_advisories_sent', 'total_farmers_reached', 'advisory_follow_rate']
    list_filter = ['report_period', 'report_date', 'county']
    search_fields = ['county__name']
    autocomplete_fields = ['county', 'sub_county', 'ward']
    date_hierarchy = 'report_date'
    readonly_fields = [field.name for field in AdvisoryReport._meta.fields if field.name not in ['id', 'created_by', 'updated_by']]


@admin.register(StaffProductivityReport)
class StaffProductivityReportAdmin(admin.ModelAdmin):
    list_display = ['staff', 'report_date', 'advisories_reviewed', 'advisories_approved', 'average_review_time_minutes', 'urgent_advisories_handled']
    list_filter = ['report_period', 'report_date', 'staff__research_station']
    search_fields = ['staff__first_name', 'staff__last_name']
    autocomplete_fields = ['staff']
    date_hierarchy = 'report_date'
    readonly_fields = [field.name for field in StaffProductivityReport._meta.fields if field.name not in ['id', 'created_by', 'updated_by']]


@admin.register(ChannelPerformanceReport)
class ChannelPerformanceReportAdmin(admin.ModelAdmin):
    list_display = ['channel', 'report_date', 'messages_sent', 'delivery_rate', 'response_rate', 'follow_rate', 'total_cost_ksh']
    list_filter = ['channel', 'report_period', 'report_date']
    search_fields = ['channel']
    date_hierarchy = 'report_date'
    readonly_fields = [field.name for field in ChannelPerformanceReport._meta.fields if field.name not in ['id', 'created_by', 'updated_by']]


@admin.register(FarmerEngagementReport)
class FarmerEngagementReportAdmin(admin.ModelAdmin):
    list_display = ['report_date', 'county', 'total_registered_farmers', 'active_farmers', 'retention_rate_30d', 'new_farmers']
    list_filter = ['report_period', 'report_date', 'county']
    search_fields = ['county__name']
    autocomplete_fields = ['county']
    date_hierarchy = 'report_date'
    readonly_fields = [field.name for field in FarmerEngagementReport._meta.fields if field.name not in ['id', 'created_by', 'updated_by']]