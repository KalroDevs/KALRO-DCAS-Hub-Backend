# apps/farmers/admin.py
from django.contrib import admin
from django.utils.html import format_html
from .models import Farmer, ConsentRecord, FarmPlot, Cooperative, FarmerGroup


@admin.register(Cooperative)
class CooperativeAdmin(admin.ModelAdmin):
    list_display = ['name', 'registration_number', 'ward', 'total_members', 'is_active']
    list_filter = ['ward__sub_county__county', 'is_active']
    search_fields = ['name', 'registration_number']
    autocomplete_fields = ['ward']


@admin.register(FarmerGroup)
class FarmerGroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'ward', 'cooperative', 'member_count', 'is_active']
    list_filter = ['ward__sub_county__county', 'is_active']
    search_fields = ['name', 'ward__name']
    autocomplete_fields = ['ward', 'cooperative', 'group_leader']


@admin.register(Farmer)
class FarmerAdmin(admin.ModelAdmin):
    list_display = [
        'farmer_uuid',
        'farmer_name',
        'ward',
        'get_consent_status',
        'is_active'
    ]
    list_filter = [
        'gender',
        'is_active'
    ]
    search_fields = ['farmer_uuid', 'farmer_name', 'ward__name']
    autocomplete_fields = ['ward', 'cooperative', 'farmer_group']
    
    readonly_fields = [
        'farmer_uuid',  
        'created_at', 'updated_at', 'get_consent_history'
    ]
    
    fieldsets = (
        ('Public Information', {
            'fields': ('farmer_uuid', 'farmer_name', 'gender', 'year_of_birth')
        }),
        ('Location & Groups', {
            'fields': ('ward', 'cooperative', 'farmer_group')
        }),
        ('Contact & Channels', {
            'fields': ( 'preferred_channels', 'whatsapp_registered', 'preferred_language')
        }),
        ('Profile', {
            'fields': ('literacy_level', 'device_type')
        }),
        ('Compliance', {
            'fields': ('national_id_hash', 'farmer_mobile_number_hash', 'kiamis_id', 'onboarding_channel')
        }),
        ('Audit Trail', {
            'fields': ('created_at', 'updated_at', 'get_consent_history'),
            'classes': ('collapse',)
        }),
    )
    
    def get_masked_phone(self, obj):
        return obj.get_masked_mobile()
    get_masked_phone.short_description = 'Phone'
    
    def get_consent_status(self, obj):
        if obj.has_active_consent():
            return format_html('<span style="color: green;">✓ Active</span>')
        return format_html('<span style="color: red;">✗ None</span>')
    get_consent_status.short_description = 'Consent'
    
    def get_consent_history(self, obj):
        consents = obj.consent_records.all()[:5]
        html = "<ul>"
        for c in consents:
            html += f"<li>{c.consent_purpose}: {c.consent_status}</li>"
        html += "</ul>"
        return format_html(html)
    get_consent_history.short_description = 'Recent Consent History'
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ConsentRecord)
class ConsentRecordAdmin(admin.ModelAdmin):
    list_display = [
        'farmer', 'consent_purpose', 'consent_status',
        'consent_given_at', 'consent_expiry'
    ]
    list_filter = ['consent_purpose', 'consent_status', 'consent_method']
    search_fields = ['farmer__farmer_name', 'farmer__farmer_uuid']
    readonly_fields = [field.name for field in ConsentRecord._meta.fields]
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(FarmPlot)
class FarmPlotAdmin(admin.ModelAdmin):
    list_display = [
        'plot_name', 'farmer', 'value_chain_name',
        'size_hectares', 'plantingDate', 'is_active_plot'
    ]
    list_filter = [
        'value_chain_category', 'is_active_plot', 'irrigation_available',
        'farmer__ward__sub_county__county'
    ]
    search_fields = ['farmer__farmer_name', 'value_chain_name']
    autocomplete_fields = ['farmer', 'crop_type', 'crop_variety', 'livestock_type', 'soil_type']