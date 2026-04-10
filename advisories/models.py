# apps/advisories/models.py
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import BaseModel
from django.utils import timezone 

class GrowthStage(BaseModel):
    """
    Standardized growth stages for crops.
    Used to organize and order growth stages across different crops.
    """ 
    name = models.CharField(max_length=50, unique=True, db_index=True)
    description = models.TextField(blank=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Growth Stage"
        verbose_name_plural = "Growth Stages"
    
    def __str__(self):
        return f"{self.name}"


class WeatherParameter(BaseModel):
    """
    Weather parameters used for advisory rules.
    """
    
    WEATHER_PARAMETER_CHOICES = [
        ('P_PET', 'P/PET - Precipitation to Potential Evapotranspiration Ratio'),
        ('RAINFALL', 'Rainfall'),
        ('TEMPERATURE', 'Temperature'),
        ('RELATIVE_HUMIDITY', 'Relative Humidity'),
        ('WIND_SPEED', 'Wind Speed'),
    ]
    
    name = models.CharField(max_length=50, unique=True, db_index=True)
    parameter_code = models.CharField(
        max_length=20,
        choices=WEATHER_PARAMETER_CHOICES,
        unique=True,
        db_index=True
    )
    unit_name = models.CharField(max_length=50, help_text="e.g., Millimeters, Degree Centigrade, Percentage")
    unit_symbol = models.CharField(max_length=10, help_text="e.g., mm, °C, %")
    description = models.TextField(blank=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Weather Parameter"
        verbose_name_plural = "Weather Parameters"
    
    def __str__(self):
        return f"{self.name} ({self.unit_symbol})"


class WeatherCondition(BaseModel):
    """
    Weather condition categories for advisory rules.
    """
    
    CONDITION_CHOICES = [
        ('LOW', 'Low'),
        ('OPTIMAL', 'Optimal'),
        ('HIGH', 'High'),
        ('DEFICIT', 'Deficit'),
        ('SURPLUS', 'Surplus'),
        ('NORMAL', 'Normal'),
        ('ABOVE_NORMAL', 'Above Normal'),
        ('BELOW_NORMAL', 'Below Normal'),
    ]
    
    name = models.CharField(max_length=50, unique=True, db_index=True)
    condition_code = models.CharField(
        max_length=20,
        choices=CONDITION_CHOICES,
        unique=True,
        db_index=True
    )
    description = models.TextField(blank=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Weather Condition"
        verbose_name_plural = "Weather Conditions"
    
    def __str__(self):
        return self.name


class AdvisoryRule(BaseModel):
    """
    Rule-based advisory system mapping crop, variety, growth stage, 
    and weather conditions to specific advisory messages.
    """
    
    MESSAGE_PRIORITY_CHOICES = [
        (1, 'Priority 1 - Critical'),
        (2, 'Priority 2 - High'),
        (3, 'Priority 3 - Medium'),
        (4, 'Priority 4 - Low'),
        (5, 'Priority 5 - Informational'),
    ]

    MATURITY_CHOICES = [
        ('EARLY', 'Early Maturing'),
        ('MEDIUM', 'Medium Maturing'),
        ('LATE', 'Late Maturing'),
    ]
    STAGE_ORDER_CHOICES = [
        (1, 'Stage 1 - e.g. Germination'),
        (2, 'Stage 2 - e.g. Establishment'),
        (3, 'Stage 3 - e.g. Vegetative'),
        (4, 'Stage 4 - e.g. Flowering/Tasseling'),
        (5, 'Stage 5 - e.g. Grain/Fruit Filling'),
        (6, 'Stage 6 - e.g. Maturity'),
        (7, 'Stage 7 - e.g. Harvest'),
    ]

    WEATHER_CONDITION_CHOICES = [
        ('LOW', 'Low'),
        ('OPTIMAL', 'Optimal'),
        ('HIGH', 'High'),
        ('DEFICIT', 'Deficit'),
        ('SURPLUS', 'Surplus'),
        ('NORMAL', 'Normal'),
        ('ABOVE_NORMAL', 'Above Normal'),
        ('BELOW_NORMAL', 'Below Normal'),
    ]
    
    # Crop and variety references
    crop_type = models.ForeignKey(
        'agriculture.CropType',
        on_delete=models.PROTECT,
        related_name='advisory_rules',
        help_text="Target crop for this advisory"
    )
    crop_variety_category = models.CharField(
        max_length=50,
        choices=MATURITY_CHOICES,
        blank=True,
        help_text="e.g., Early Maturing, Late Maturing"
    )
    
    # Growth stage reference
    growth_stage = models.ForeignKey(
        GrowthStage,
        on_delete=models.PROTECT,
        related_name='advisory_rules'
    )
    growth_stage_order = models.IntegerField(
        validators=[MinValueValidator(1)],
        choices=STAGE_ORDER_CHOICES,
        help_text="Numerical order of growth stage"
    )
    growth_stage_days_approximate = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Approximate days the crop takes to complete this stage"
    )
    
    # Weather parameters and conditions
    weather_parameter = models.ForeignKey(
        WeatherParameter,
        on_delete=models.PROTECT,
        related_name='advisory_rules'

    )
    weather_condition = models.CharField(
        max_length=20,
        choices=WEATHER_CONDITION_CHOICES,
        blank=True,
        db_index=True
    )
    
    # Range values for triggering this rule
    weather_min_range = models.FloatField(
        null=True,
        blank=True,
        help_text="Minimum threshold value (inclusive)"
    )
    weather_max_range = models.FloatField(
        null=True,
        blank=True,
        help_text="Maximum threshold value (exclusive, use Inf for unlimited)"
    )
    
    # Message identification
    unique_message_code = models.CharField(
        max_length=20,
        unique=True,
        db_index=True,
        help_text="Unique identifier for this advisory message"
    )
    message_priority = models.IntegerField(
        choices=MESSAGE_PRIORITY_CHOICES,
        default=3,
        db_index=True
    )
    
    # Advisory messages in different languages
    advisory_message_english = models.TextField(
        help_text="Advisory message in English"
    )
    message_english_char_count = models.IntegerField(
        editable=False,
        help_text="Character count of English message"
    )
    
    advisory_message_kiswahili = models.TextField(
        blank=True,
        help_text="Advisory message in Kiswahili"
    )
    message_kiswahili_char_count = models.IntegerField(
        default=0,
        editable=False
    )
    
    advisory_message_kikuyu = models.TextField(
        blank=True,
        help_text="Advisory message in Kikuyu"
    )
    message_kikuyu_char_count = models.IntegerField(
        default=0,
        editable=False
    )
    
    advisory_message_kalenjin = models.TextField(
        blank=True,
        help_text="Advisory message in Kalenjin"
    )
    message_kalenjin_char_count = models.IntegerField(
        default=0,
        editable=False
    )
    
    advisory_message_meru = models.TextField(
        blank=True,
        help_text="Advisory message in Meru"
    )
    message_meru_char_count = models.IntegerField(
        default=0,
        editable=False
    )
    
    # Additional advisory messages for other languages
    advisory_message_dholuo = models.TextField(blank=True)
    message_dholuo_char_count = models.IntegerField(default=0, editable=False)
    
    advisory_message_kikamba = models.TextField(blank=True)
    message_kikamba_char_count = models.IntegerField(default=0, editable=False)
    
    advisory_message_luhya = models.TextField(blank=True)
    message_luhya_char_count = models.IntegerField(default=0, editable=False)
    
    advisory_message_maasai = models.TextField(blank=True)
    message_maasai_char_count = models.IntegerField(default=0, editable=False)
    
    advisory_message_somali = models.TextField(blank=True)
    message_somali_char_count = models.IntegerField(default=0, editable=False)
    
    # Metadata
    is_active = models.BooleanField(default=True, db_index=True)
    is_verified = models.BooleanField(default=False, db_index=True)
    verified_by = models.ForeignKey(
        'staff.Staff',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='verified_advisory_rules'
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    
    notes = models.TextField(blank=True, help_text="Internal notes about this rule")
    
    class Meta:
        ordering = ['crop_type__name', 'growth_stage_order', 'message_priority', 'unique_message_code']
        verbose_name = "Advisory Rule"
        verbose_name_plural = "Advisory Rules"
        indexes = [
            models.Index(fields=['crop_type', 'growth_stage', 'weather_parameter', 'weather_condition']),
            models.Index(fields=['unique_message_code']),
            models.Index(fields=['is_active', 'is_verified']),
            models.Index(fields=['message_priority']),
        ]
    
    def __str__(self):
        return f"{self.crop_type.name} - {self.growth_stage.name} - ({self.unique_message_code})"
    
    def save(self, *args, **kwargs):
        """Auto-calculate character counts on save."""
        self.message_english_char_count = len(self.advisory_message_english) if self.advisory_message_english else 0
        self.message_kiswahili_char_count = len(self.advisory_message_kiswahili) if self.advisory_message_kiswahili else 0
        self.message_kikuyu_char_count = len(self.advisory_message_kikuyu) if self.advisory_message_kikuyu else 0
        self.message_kalenjin_char_count = len(self.advisory_message_kalenjin) if self.advisory_message_kalenjin else 0
        self.message_meru_char_count = len(self.advisory_message_meru) if self.advisory_message_meru else 0
        self.message_dholuo_char_count = len(self.advisory_message_dholuo) if self.advisory_message_dholuo else 0
        self.message_kikamba_char_count = len(self.advisory_message_kikamba) if self.advisory_message_kikamba else 0
        self.message_luhya_char_count = len(self.advisory_message_luhya) if self.advisory_message_luhya else 0
        self.message_maasai_char_count = len(self.advisory_message_maasai) if self.advisory_message_maasai else 0
        self.message_somali_char_count = len(self.advisory_message_somali) if self.advisory_message_somali else 0
        
        super().save(*args, **kwargs)
    
    def get_message_by_language(self, language_code='sw'):
        """
        Get advisory message in the specified language.
        Falls back to English if translation not available.
        """
        language_map = {
            'en': self.advisory_message_english,
            'sw': self.advisory_message_kiswahili or self.advisory_message_english,
            'kik': self.advisory_message_kikuyu or self.advisory_message_kiswahili or self.advisory_message_english,
            'kal': self.advisory_message_kalenjin or self.advisory_message_kiswahili or self.advisory_message_english,
            'mer': self.advisory_message_meru or self.advisory_message_kiswahili or self.advisory_message_english,
            'dho': self.advisory_message_dholuo or self.advisory_message_kiswahili or self.advisory_message_english,
            'kam': self.advisory_message_kikamba or self.advisory_message_kiswahili or self.advisory_message_english,
            'luy': self.advisory_message_luhya or self.advisory_message_kiswahili or self.advisory_message_english,
            'maa': self.advisory_message_maasai or self.advisory_message_kiswahili or self.advisory_message_english,
            'som': self.advisory_message_somali or self.advisory_message_kiswahili or self.advisory_message_english,
        }
        return language_map.get(language_code, self.advisory_message_english)
    
    def is_triggered(self, weather_value):
        """
        Check if this rule is triggered by a given weather value.
        """
        if weather_value is None:
            return False
        
        # Check min range (inclusive)
        if self.weather_min_range is not None and weather_value < self.weather_min_range:
            return False
        
        # Check max range (exclusive)
        if self.weather_max_range is not None and weather_value >= self.weather_max_range:
            return False
        
        return True


class AdvisoryMessageTemplate(BaseModel):
    """
    Reusable advisory message templates with placeholders.
    """
    
    TEMPLATE_TYPES = [
        ('WEATHER', 'Weather Advisory'),
        ('PEST', 'Pest Alert'),
        ('DISEASE', 'Disease Alert'),
        ('FERTILIZER', 'Fertilizer Recommendation'),
        ('IRRIGATION', 'Irrigation Advisory'),
        ('HARVEST', 'Harvest Advisory'),
        ('PLANTING', 'Planting Advisory'),
        ('GENERAL', 'General Advisory'),
    ]
    
    name = models.CharField(max_length=100, unique=True)
    template_type = models.CharField(max_length=20, choices=TEMPLATE_TYPES, db_index=True)
    description = models.TextField(blank=True)
    
    # Template content with placeholders like {crop_name}, {weather_value}, etc.
    template_english = models.TextField()
    template_kiswahili = models.TextField(blank=True)
    template_kikuyu = models.TextField(blank=True)
    template_kalenjin = models.TextField(blank=True)
    template_meru = models.TextField(blank=True)
    
    # Variables used in template
    required_variables = models.JSONField(
        default=list,
        help_text="List of required variable names for this template"
    )
    
    is_active = models.BooleanField(default=True, db_index=True)
    
    class Meta:
        ordering = ['template_type', 'name']
        verbose_name = "Advisory Message Template"
        verbose_name_plural = "Advisory Message Templates"
    
    def __str__(self):
        return f"{self.name} ({self.get_template_type_display()})"
    
    def render(self, language='sw', context=None):
        """Render template with context variables."""
        context = context or {}
        
        if language == 'sw':
            template = self.template_kiswahili or self.template_english
        elif language == 'en':
            template = self.template_english
        elif language == 'kik':
            template = self.template_kikuyu or self.template_kiswahili or self.template_english
        elif language == 'kal':
            template = self.template_kalenjin or self.template_kiswahili or self.template_english
        elif language == 'mer':
            template = self.template_meru or self.template_kiswahili or self.template_english
        else:
            template = self.template_english
        
        for key, value in context.items():
            template = template.replace(f"{{{key}}}", str(value))
        
        return template


class GeneratedAdvisory(BaseModel):
    """
    Advisories generated from rules based on current weather conditions.
    """
    
    advisory_rule = models.ForeignKey(
        AdvisoryRule,
        on_delete=models.PROTECT,
        related_name='generated_advisories'
    )
    
    # Context information
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.CASCADE,
        related_name='advisories',
        null=True,
        blank=True
    )
    farm_plot = models.ForeignKey(
        'beneficiaries.FarmPlot',
        on_delete=models.CASCADE,
        related_name='advisories',
        null=True,
        blank=True
    )
    
      
    # Generated messages
    message_delivered = models.TextField(help_text="Message in the language delivered to farmer")
    language_delivered = models.CharField(max_length=10, default='en')
    
    # Delivery status
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('VALIDATED', 'Validated by Scientist'),
        ('APPROVED', 'Approved for Dispatch'),
        ('SENT', 'Sent to Farmer'),
        ('DELIVERED', 'Delivered'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        db_index=True
    )
    
    # Validation
    validated_by = models.ForeignKey(
        'staff.Staff',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='validated_advisories'
    )
    validated_at = models.DateTimeField(null=True, blank=True)
    
    # Delivery tracking
    scheduled_for = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    # Feedback
    farmer_feedback = models.TextField(blank=True)
    was_helpful = models.BooleanField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Generated Advisory"
        verbose_name_plural = "Generated Advisories"
        indexes = [
            models.Index(fields=['farmer', 'status']),
            models.Index(fields=['advisory_rule']),
            models.Index(fields=['status', 'scheduled_for']),
        ]
    
    def __str__(self):
        farmer_name = self.farmer.farmer_name if self.farmer else 'Unknown'
        return f"Advisory for {farmer_name} -  {self.sent_at} - {self.advisory_rule.unique_message_code} - ({self.status})"