# apps/core/models.py
import uuid
import hashlib
from django.db import models
from django.utils import timezone
from django.conf import settings
from django.core.exceptions import ValidationError


class BaseModel(models.Model):
    """
    Abstract base model providing common fields for auditing and soft deletion.
    Aligns with Kenya Data Protection Act audit trail requirements.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True, db_index=True)
    
    # Audit trail fields for Data Protection compliance
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(class)s_created'
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(class)s_updated'
    )
    
    class Meta:
        abstract = True
        ordering = ['-created_at']


class PIIMixin(models.Model):
    """
    Mixin for models containing Personally Identifiable Information.
    Provides methods for data protection compliance.
    """
    class Meta:
        abstract = True
    
    @staticmethod
    def hash_sensitive_data(value: str) -> str:
        """Hash sensitive data using SHA-256."""
        if not value:
            return None
        return hashlib.sha256(value.encode('utf-8')).hexdigest()
    
    @staticmethod
    def mask_phone_number(phone: str) -> str:
        """Mask phone number for logging purposes."""
        if phone and len(phone) > 4:
            return f"{'*' * (len(phone) - 4)}{phone[-4:]}"
        return phone


class AuditLog(BaseModel):
    """Central audit log for all sensitive operations."""
    
    ACTION_TYPES = [
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('VIEW', 'View PII'),
        ('EXPORT', 'Export Data'),
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('CONSENT', 'Consent Change'),
        ('VALIDATION', 'Validation'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='audit_logs'
    )
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES, db_index=True)
    model_name = models.CharField(max_length=100)
    object_id = models.UUIDField(null=True)
    changes = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'action_type', 'timestamp']),
            models.Index(fields=['model_name', 'object_id']),
        ]