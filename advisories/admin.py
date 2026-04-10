# apps/advisories/admin.py
from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from django.db.models import Count
from .models import (
    GrowthStage,
    WeatherParameter,
    WeatherCondition,
    AdvisoryRule,
    AdvisoryMessageTemplate,
    GeneratedAdvisory,
)


@admin.register(GrowthStage)
class GrowthStageAdmin(admin.ModelAdmin):
    """Admin configuration for GrowthStage."""
    
    list_display = ['name', 'description_preview', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def description_preview(self, obj):
        """Show truncated description."""
        if obj.description:
            return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
        return '-'
    description_preview.short_description = 'Description'


@admin.register(WeatherParameter)
class WeatherParameterAdmin(admin.ModelAdmin):
    """Admin configuration for WeatherParameter."""
    
    list_display = ['name', 'parameter_code', 'unit_name', 'unit_symbol', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'parameter_code', 'unit_name', 'description']
    ordering = ['name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'parameter_code', 'description')
        }),
        ('Units', {
            'fields': ('unit_name', 'unit_symbol')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']


@admin.register(WeatherCondition)
class WeatherConditionAdmin(admin.ModelAdmin):
    """Admin configuration for WeatherCondition."""
    
    list_display = ['name', 'condition_code', 'description_preview', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'condition_code', 'description']
    ordering = ['name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'condition_code', 'description')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def description_preview(self, obj):
        """Show truncated description."""
        if obj.description:
            return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
        return '-'
    description_preview.short_description = 'Description'


@admin.register(AdvisoryRule)
class AdvisoryRuleAdmin(admin.ModelAdmin):
    """Admin configuration for AdvisoryRule."""
    
    list_display = [
        'unique_message_code',
        'crop_type',
        'crop_variety_category',
        'growth_stage',
        'growth_stage_order',
        'weather_parameter',
        'get_weather_condition',
        'message_priority',
        'get_char_counts',
        'is_verified',
        'is_active'
    ]
    list_filter = [
        'crop_type',
        'crop_variety_category',
        'growth_stage',
        'growth_stage_order',
        'weather_parameter',
        'weather_condition',
        'message_priority',
        'is_verified',
        'is_active'
    ]
    search_fields = [
        'unique_message_code',
        'crop_type__name',
        'advisory_message_english',
        'advisory_message_kiswahili',
        'notes'
    ]
    ordering = ['crop_type__name', 'growth_stage_order', 'message_priority']
    
    # FIXED: Remove or use only models that are registered
    autocomplete_fields = ['crop_type', 'growth_stage', 'weather_parameter']
    
    fieldsets = (
        ('Rule Identification', {
            'fields': ('unique_message_code', 'message_priority')
        }),
        ('Crop Information', {
            'fields': ('crop_type', 'crop_variety_category')
        }),
        ('Growth Stage', {
            'fields': ('growth_stage', 'growth_stage_order', 'growth_stage_days_approximate')
        }),
        ('Weather Triggers', {
            'fields': ('weather_parameter', 'weather_condition', 'weather_min_range', 'weather_max_range')
        }),
        ('Advisory Message - English', {
            'fields': ('advisory_message_english', 'message_english_char_count'),
            'classes': ('wide',)
        }),
        ('Advisory Message - Kiswahili', {
            'fields': ('advisory_message_kiswahili', 'message_kiswahili_char_count'),
            'classes': ('wide',)
        }),
        ('Other Languages', {
            'fields': (
                'advisory_message_kikuyu', 'message_kikuyu_char_count',
                'advisory_message_kalenjin', 'message_kalenjin_char_count',
                'advisory_message_meru', 'message_meru_char_count',
                'advisory_message_dholuo', 'message_dholuo_char_count',
                'advisory_message_kikamba', 'message_kikamba_char_count',
                'advisory_message_luhya', 'message_luhya_char_count',
                'advisory_message_maasai', 'message_maasai_char_count',
                'advisory_message_somali', 'message_somali_char_count',
            ),
            'classes': ('collapse',)
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_by', 'verified_at', 'notes')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = [
        'message_english_char_count',
        'message_kiswahili_char_count',
        'message_kikuyu_char_count',
        'message_kalenjin_char_count',
        'message_meru_char_count',
        'message_dholuo_char_count',
        'message_kikamba_char_count',
        'message_luhya_char_count',
        'message_maasai_char_count',
        'message_somali_char_count',
        'created_at',
        'updated_at'
    ]
    
    def get_weather_condition(self, obj):
        """Display weather condition."""
        return obj.get_weather_condition_display()
    get_weather_condition.short_description = 'Condition'
    get_weather_condition.admin_order_field = 'weather_condition'
    
    def get_char_counts(self, obj):
        """Display character counts for main languages."""
        return format_html(
            'EN: {} | SW: {}',
            obj.message_english_char_count,
            obj.message_kiswahili_char_count
        )
    get_char_counts.short_description = 'Char Counts'
    
    actions = ['mark_as_verified', 'mark_as_unverified', 'duplicate_rules']
    
    def mark_as_verified(self, request, queryset):
        """Mark selected rules as verified."""
        updated = queryset.update(
            is_verified=True,
            verified_by=request.user,
            verified_at=timezone.now()
        )
        self.message_user(request, f'{updated} rule(s) marked as verified.')
    mark_as_verified.short_description = 'Mark selected as verified'
    
    def mark_as_unverified(self, request, queryset):
        """Mark selected rules as unverified."""
        updated = queryset.update(is_verified=False, verified_by=None, verified_at=None)
        self.message_user(request, f'{updated} rule(s) marked as unverified.')
    mark_as_unverified.short_description = 'Mark selected as unverified'
    
    def duplicate_rules(self, request, queryset):
        """Duplicate selected rules."""
        count = 0
        for rule in queryset:
            rule.pk = None
            rule.unique_message_code = f"{rule.unique_message_code}_COPY"
            rule.is_verified = False
            rule.verified_by = None
            rule.verified_at = None
            rule.save()
            count += 1
        self.message_user(request, f'{count} rule(s) duplicated.')
    duplicate_rules.short_description = 'Duplicate selected rules'


@admin.register(AdvisoryMessageTemplate)
class AdvisoryMessageTemplateAdmin(admin.ModelAdmin):
    """Admin configuration for AdvisoryMessageTemplate."""
    
    list_display = ['name', 'template_type', 'description_preview', 'is_active']
    list_filter = ['template_type', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'template_english', 'template_kiswahili']
    ordering = ['template_type', 'name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'template_type', 'description')
        }),
        ('Template - English', {
            'fields': ('template_english',),
            'classes': ('wide',)
        }),
        ('Template - Kiswahili', {
            'fields': ('template_kiswahili',),
            'classes': ('wide',)
        }),
        ('Template - Other Languages', {
            'fields': ('template_kikuyu', 'template_kalenjin', 'template_meru'),
            'classes': ('collapse',)
        }),
        ('Variables', {
            'fields': ('required_variables',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def description_preview(self, obj):
        """Show truncated description."""
        if obj.description:
            return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
        return '-'
    description_preview.short_description = 'Description'


@admin.register(GeneratedAdvisory)
class GeneratedAdvisoryAdmin(admin.ModelAdmin):
    """Admin configuration for GeneratedAdvisory."""
    
    list_display = [
        'id',
        'get_farmer_name',
        'get_crop_name',
        'get_unique_code',
        'status',
        'language_delivered',
        'scheduled_for',
        'sent_at',
        'was_helpful'
    ]
    list_filter = [
        'status',
        'language_delivered',
        'was_helpful',
        'scheduled_for',
        'sent_at',
        'created_at',
    ]
    search_fields = [
        'farmer__farmer_name',
        'farmer__farmer_uuid',
        'advisory_rule__unique_message_code',
        'message_delivered',
        'farmer_feedback'
    ]
    ordering = ['-created_at']
    
    # FIXED: Removed autocomplete_fields or use only registered models
    # autocomplete_fields = ['advisory_rule', 'farmer', 'farm_plot', 'validated_by']
    raw_id_fields = ['advisory_rule', 'farmer', 'farm_plot', 'validated_by']
    
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Advisory Information', {
            'fields': ('advisory_rule', 'farmer', 'farm_plot')
        }),
        ('Delivered Message', {
            'fields': ('message_delivered', 'language_delivered')
        }),
        ('Status & Validation', {
            'fields': ('status', 'validated_by', 'validated_at')
        }),
        ('Delivery Tracking', {
            'fields': ('scheduled_for', 'sent_at', 'delivered_at')
        }),
        ('Feedback', {
            'fields': ('was_helpful', 'farmer_feedback')
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def get_farmer_name(self, obj):
        """Display farmer name."""
        if obj.farmer:
            return obj.farmer.farmer_name
        return 'Unknown'
    get_farmer_name.short_description = 'Farmer'
    get_farmer_name.admin_order_field = 'farmer__farmer_name'
    
    def get_crop_name(self, obj):
        """Display crop name from advisory rule."""
        if obj.advisory_rule and obj.advisory_rule.crop_type:
            return obj.advisory_rule.crop_type.name
        return '-'
    get_crop_name.short_description = 'Crop'
    
    def get_unique_code(self, obj):
        """Display unique message code."""
        if obj.advisory_rule:
            return obj.advisory_rule.unique_message_code
        return '-'
    get_unique_code.short_description = 'Message Code'
    
    def get_queryset(self, request):
        """Optimize queryset with related fields."""
        return super().get_queryset(request).select_related(
            'advisory_rule',
            'advisory_rule__crop_type',
            'farmer',
            'farm_plot',
            'validated_by'
        )
    
    def has_add_permission(self, request):
        """Disable manual creation of advisories."""
        return False
    
    actions = ['approve_selected', 'mark_as_sent', 'mark_as_delivered', 'mark_as_failed']
    
    def approve_selected(self, request, queryset):
        """Approve selected advisories for dispatch."""
        updated = queryset.filter(status='VALIDATED').update(
            status='APPROVED',
            validated_by=request.user,
            validated_at=timezone.now()
        )
        self.message_user(request, f'{updated} advisory(s) approved for dispatch.')
    approve_selected.short_description = 'Approve selected for dispatch'
    
    def mark_as_sent(self, request, queryset):
        """Mark selected advisories as sent."""
        updated = queryset.filter(status__in=['APPROVED', 'PENDING']).update(
            status='SENT',
            sent_at=timezone.now()
        )
        self.message_user(request, f'{updated} advisory(s) marked as sent.')
    mark_as_sent.short_description = 'Mark selected as sent'
    
    def mark_as_delivered(self, request, queryset):
        """Mark selected advisories as delivered."""
        updated = queryset.filter(status='SENT').update(
            status='DELIVERED',
            delivered_at=timezone.now()
        )
        self.message_user(request, f'{updated} advisory(s) marked as delivered.')
    mark_as_delivered.short_description = 'Mark selected as delivered'
    
    def mark_as_failed(self, request, queryset):
        """Mark selected advisories as failed."""
        updated = queryset.filter(status__in=['PENDING', 'SENT']).update(status='FAILED')
        self.message_user(request, f'{updated} advisory(s) marked as failed.')
    mark_as_failed.short_description = 'Mark selected as failed'