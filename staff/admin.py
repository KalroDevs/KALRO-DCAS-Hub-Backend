# apps/staff/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import ResearchStation, Staff, StaffSchedule


@admin.register(ResearchStation)
class ResearchStationAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'contact_email', 'contact_phone', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'contact_email']
    filter_horizontal = ['specializations_primary_crops', 'specializations_primary_livestock']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'code', 'is_active')
        }),
        ('Location', {
            'fields': ('location_latitude', 'location_longitude', 'physical_address')
        }),
        ('Contact', {
            'fields': ('contact_email', 'contact_phone')
        }),
        ('Specializations', {
            'fields': ('specializations_primary_crops', 'specializations_primary_livestock')
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Staff)
class StaffAdmin(UserAdmin):
    list_display = [
        'staff_id', 'username', 'get_full_name', 'staff_role', 
        'directorate', 'research_station', 'validation_level', 
        'is_active', 'is_on_duty'
    ]
    list_filter = [
        'staff_role', 'directorate', 'research_station', 
        'validation_level', 'is_on_duty', 'is_active'
    ]
    search_fields = [
        'staff_id', 'username', 'first_name', 'last_name', 
        'email', 'specialization_profile'
    ]
    autocomplete_fields = ['research_station']
    filter_horizontal = [
        'expertise_crops', 'expertise_livestock', 
        'groups', 'user_permissions'
    ]
    
    fieldsets = (
        ('Account Information', {
            'fields': ('username', 'password', 'staff_id', 'title', 'staff_role')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'email', 'phone_number')
        }),
        ('Professional Information', {
            'fields': ('research_station', 'directorate', 'department', 
                      'specialization_profile', 'office_location')
        }),
        ('Expertise', {
            'fields': ('expertise_crops', 'expertise_livestock', 'expertise_other')
        }),
        ('Validation Permissions', {
            'fields': ('validation_level', 'can_approve_urgent', 
                      'can_override_validation', 'max_approval_risk_level', 
                      'max_daily_reviews')
        }),
        ('Status', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_on_duty')
        }),
        ('Performance Metrics', {
            'fields': ('total_validations', 'average_validation_time_minutes', 
                      'approval_rate', 'current_workload'),
            'classes': ('collapse',)
        }),
        ('Security', {
            'fields': ('last_password_change', 'account_locked_until', 
                      'failed_login_attempts'),
            'classes': ('collapse',)
        }),
        ('Groups & Permissions', {
            'fields': ('groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'first_name', 'last_name', 
                      'staff_role', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = [
        'total_validations', 'average_validation_time_minutes', 
        'approval_rate', 'current_workload', 'last_password_change'
    ]
    
    def get_readonly_fields(self, request, obj=None):
        if obj and not request.user.is_superuser:
            return self.readonly_fields + [
                'validation_level', 'can_approve_urgent', 'can_override_validation'
            ]
        return self.readonly_fields
    
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if not request.user.is_superuser:
            if 'is_superuser' in form.base_fields:
                form.base_fields['is_superuser'].disabled = True
        return form


@admin.register(StaffSchedule)
class StaffScheduleAdmin(admin.ModelAdmin):
    list_display = ['staff_member', 'date', 'shift_type', 'is_primary', 'is_active']
    list_filter = ['shift_type', 'is_primary', 'date', 'is_active']
    search_fields = ['staff_member__first_name', 'staff_member__last_name', 'notes']
    autocomplete_fields = ['staff_member', 'backup_for']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Schedule Information', {
            'fields': ('staff_member', 'date', 'shift_type', 'is_primary')
        }),
        ('Additional Information', {
            'fields': ('backup_for', 'notes')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )