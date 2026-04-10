# apps/agents/admin.py
from django.contrib import admin
from .models import FieldAgent, FarmerInteraction, AgentActivityLog


@admin.register(FieldAgent)
class FieldAgentAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'agent_type', 'organization', 'verification_status', 'farmers_registered', 'is_active']
    list_filter = ['agent_type', 'verification_status', 'is_active', 'assigned_counties']
    search_fields = ['full_name', 'email', 'organization']
    filter_horizontal = ['assigned_wards', 'assigned_counties', 'expertise_crops', 'expertise_livestock']
    autocomplete_fields = ['supervisor', 'verified_by']
    readonly_fields = ['agent_uuid', 'phone_hash', 'farmers_registered', 'advisories_delivered', 'feedback_collected', 'average_rating']


@admin.register(FarmerInteraction)
class FarmerInteractionAdmin(admin.ModelAdmin):
    list_display = ['farmer', 'agent', 'interaction_type', 'interaction_date', 'satisfaction_rating']
    list_filter = ['interaction_type', 'interaction_date', 'satisfaction_rating']
    search_fields = ['farmer__farmer_name', 'agent__full_name', 'notes']
    autocomplete_fields = ['farmer', 'agent', 'related_advisory']
    date_hierarchy = 'interaction_date'


@admin.register(AgentActivityLog)
class AgentActivityLogAdmin(admin.ModelAdmin):
    list_display = ['agent', 'activity_type', 'timestamp', 'app_version']
    list_filter = ['activity_type', 'timestamp']
    search_fields = ['agent__full_name']
    autocomplete_fields = ['agent']
    date_hierarchy = 'timestamp'
    readonly_fields = [field.name for field in AgentActivityLog._meta.fields]