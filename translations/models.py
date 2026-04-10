# apps/translations/models.py
from django.db import models
from django.db.models import JSONField
from core.models import BaseModel


class TranslationCache(BaseModel):
    """Cache translations for performance."""
    
    source_text_hash = models.CharField(max_length=64, db_index=True)
    source_text = models.TextField()
    source_language = models.CharField(max_length=10)
    
    target_language = models.CharField(max_length=10, db_index=True)
    translated_text = models.TextField()
    
    translation_engine = models.CharField(
        max_length=50,
        default='GOOGLE_TRANSLATE',
        choices=[
            ('GOOGLE_TRANSLATE', 'Google Translate'),
            ('DEEP_TRANSLATOR', 'Deep Translator'),
            ('MICROSOFT', 'Microsoft Translator'),
            ('CUSTOM', 'Custom Translation'),
        ]
    )
    
    confidence_score = models.FloatField(null=True, blank=True)
    
    # Usage tracking
    times_used = models.IntegerField(default=1)
    last_used = models.DateTimeField(auto_now=True)
    
    # Human verification
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey('staff.Staff', on_delete=models.PROTECT, null=True, blank=True)
    verified_translation = models.TextField(blank=True)
    
    # Context
    domain = models.CharField(max_length=50, blank=True, help_text="Agriculture, Weather, etc.")
    
    class Meta:
        unique_together = ['source_text_hash', 'target_language']
        indexes = [
            models.Index(fields=['source_text_hash', 'target_language']),
            models.Index(fields=['is_verified']),
            models.Index(fields=['domain', 'target_language']),
        ]
        verbose_name_plural = "Translation Cache"
    
    def __str__(self):
        return f"{self.source_language} → {self.target_language}: {self.source_text[:50]}..."


class LocalizedContent(BaseModel):
    """Pre-approved localized content for common messages."""
    
    CONTENT_TYPES = [
        ('ADVISORY_TITLE', 'Advisory Title'),
        ('ADVISORY_BODY', 'Advisory Body'),
        ('WEATHER_ALERT', 'Weather Alert'),
        ('PEST_ALERT', 'Pest Alert'),
        ('MENU_ITEM', 'Menu Item'),
        ('ERROR_MESSAGE', 'Error Message'),
        ('SUCCESS_MESSAGE', 'Success Message'),
        ('HELP_TEXT', 'Help Text'),
    ]
    
    key = models.CharField(max_length=100, db_index=True)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    
    # Content in different languages
    content_english = models.TextField()
    content_swahili = models.TextField()
    content_dholuo = models.TextField(blank=True)
    content_kikamba = models.TextField(blank=True)
    content_kikuyu = models.TextField(blank=True)
    content_kalenjin = models.TextField(blank=True)
    content_luhya = models.TextField(blank=True)
    content_meru = models.TextField(blank=True)
    
    # Additional translations
    other_translations = JSONField(default=dict)
    
    # Variables
    has_variables = models.BooleanField(default=False)
    variable_names = JSONField(default=list)
    
    # Usage
    times_used = models.IntegerField(default=0)
    
    # Approval
    is_approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey('staff.Staff', on_delete=models.PROTECT, null=True, blank=True)
    
    class Meta:
        unique_together = ['key', 'content_type']
        indexes = [
            models.Index(fields=['key']),
            models.Index(fields=['content_type', 'is_approved']),
        ]
        verbose_name_plural = "Localized Content"
    
    def __str__(self):
        return f"{self.key} ({self.content_type})"
    
    def get_content(self, language_code):
        """Get content for specific language."""
        language_map = {
            'en': self.content_english,
            'sw': self.content_swahili,
            'dho': self.content_dholuo,
            'kam': self.content_kikamba,
            'kik': self.content_kikuyu,
            'kal': self.content_kalenjin,
            'luy': self.content_luhya,
            'mer': self.content_meru,
        }
        content = language_map.get(language_code, self.content_swahili)
        if not content:
            content = self.content_english
        return content


class Language(BaseModel):
    """Supported languages configuration."""
    
    code = models.CharField(max_length=10, unique=True, db_index=True)
    name = models.CharField(max_length=50)
    native_name = models.CharField(max_length=50)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    # Capabilities
    supports_sms = models.BooleanField(default=True)
    supports_ussd = models.BooleanField(default=True)
    supports_voice = models.BooleanField(default=False)
    
    # Fallback
    fallback_language = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Statistics
    speaker_count_kenya = models.IntegerField(null=True, blank=True)
    primary_regions = JSONField(default=list)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"