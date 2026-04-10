# apps/core/admin.py
from django.contrib import admin
from django.contrib.admin.models import LogEntry
from django.urls import reverse
from django.utils.html import format_html
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'user', 'action_type', 'model_name', 'ip_address']
    list_filter = ['action_type', 'model_name', 'timestamp']
    search_fields = ['user__username', 'ip_address', 'model_name']
    readonly_fields = ['user', 'action_type', 'model_name', 'object_id', 
                       'changes', 'ip_address', 'user_agent', 'timestamp']
    date_hierarchy = 'timestamp'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False


# Customize Django's default admin
admin.site.site_header = 'KALRO Digital Climate Advisory Service'
admin.site.site_title = 'KALRO Admin'
admin.site.index_title = 'System Administration'