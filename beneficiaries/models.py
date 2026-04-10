# apps/farmers/models.py
import uuid
from django.db import models
from django.utils import timezone
from django.db.models import JSONField
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import BaseModel, PIIMixin
from core.encryption import PhoneNumberEncryption
from core.validators import validate_year_of_birth


class Cooperative(BaseModel):
    """Cooperative societies for bulk farmer onboarding."""
    
    name = models.CharField(max_length=200, unique=True)
    registration_number = models.CharField(max_length=50, unique=True)
    ward = models.ForeignKey('locations.Ward', on_delete=models.PROTECT, related_name='cooperatives')
    
    contact_person = models.CharField(max_length=200)
    contact_phone = models.CharField(max_length=20)
    contact_email = models.EmailField()
    
    total_members = models.IntegerField(default=0)
    primary_value_chains = ArrayField(models.CharField(max_length=50), default=list)
    
    # Bulk upload tracking
    last_bulk_upload = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.registration_number})"


class FarmerGroup(BaseModel):
    """Smaller farmer groups for targeted advisories."""
    
    name = models.CharField(max_length=200)
    ward = models.ForeignKey('locations.Ward', on_delete=models.PROTECT, related_name='farmer_groups')
    cooperative = models.ForeignKey(
        Cooperative,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='groups'
    )
    
    group_leader = models.ForeignKey(
        'Farmer',
        on_delete=models.SET_NULL,
        null=True,
        related_name='led_groups'
    )
    
    member_count = models.IntegerField(default=0)
    formation_date = models.DateField(null=True, blank=True)
    meeting_frequency = models.CharField(
        max_length=20,
        choices=[('WEEKLY', 'Weekly'), ('BIWEEKLY', 'Bi-weekly'), 
                 ('MONTHLY', 'Monthly'), ('QUARTERLY', 'Quarterly')],
        blank=True
    )
    
    primary_activities = ArrayField(models.CharField(max_length=50), default=list)
    
    class Meta:
        unique_together = ['name', 'ward']
        ordering = ['ward__name', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.ward.name}"


class Farmer(BaseModel, PIIMixin):
    """
    Enhanced farmer registry with omni-channel onboarding support.
    """
    
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    LITERACY_LEVELS = [
        ('LOW', 'Low Literacy - Visual/Icon Preferred'),
        ('MEDIUM', 'Medium Literacy - Simple Text'),
        ('HIGH', 'High Literacy - Technical Content'),
    ]
    
    # Core identifiers
    farmer_uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        db_index=True,
        help_text="Public-facing farmer identifier"
    )
    farmer_name = models.CharField(max_length=200, db_index=True)
    national_id = models.CharField(
        max_length=64,
        unique=True,
        db_index=True, blank=True
    )
    farmer_mobile_number = models.CharField(max_length=64, db_index=True)

    national_id_hash = models.CharField(
        max_length=64,
        unique=True,
        blank=True,
        db_index=True,
        help_text="SHA-256 hash of National ID Number"
    )    
    # Contact methods
    farmer_mobile_number_hash = models.CharField(max_length=64, blank=True, db_index=True)
    farmer_mobile_number_encrypted = models.BinaryField(blank=True)
    alternative_contact = models.CharField(max_length=20, blank=True)
    
    # Omni-channel preferences
    preferred_channels = models.CharField(
        max_length=20,
        choices=[
            ('SMS', 'SMS Text'),
            ('WHATSAPP', 'WhatsApp'),
            ('USSD', 'USSD Quick Codes'),
            ('IVR', 'Interactive Voice Response (IVR)'),
            ('CALL_CENTRE', 'Call Centre Agent'),
            ('MOBILE_APP', 'Mobile Application'),
            ('WEB_APP', 'Web Portal'),
            ('CALL_CENTRE', 'Call Centre'),
        ],
        default='SMS', blank=True
    )
    
    
    # Farmer profile
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, db_index=True)
    year_of_birth = models.IntegerField(null=True, blank=True, validators=[validate_year_of_birth])
    literacy_level = models.CharField(
        max_length=10,
        choices=LITERACY_LEVELS,
        default='MEDIUM'
    )
    
    # Device detection
    device_type = models.CharField(
        max_length=20,
        choices=[
            ('FEATURE_PHONE', 'Feature Phone'),
            ('SMARTPHONE', 'Smartphone'),
            ('NO_PHONE', 'No Phone - Agent Only'),
            ('UNKNOWN', 'Unknown'),
        ],
        default='UNKNOWN'
    )
    whatsapp_registered = models.BooleanField(default=False)
    whatsapp_number = models.CharField(max_length=20, blank=True)
    
    # Location
    ward = models.ForeignKey('locations.Ward', on_delete=models.PROTECT, related_name='farmers')
    
    # Onboarding metadata
    onboarding_channel = models.CharField(
        max_length=20,
        choices=[
            ('USSD', 'USSD Self-Registration'),
            ('SMS', 'SMS Opt-in'),
            ('FIELD_AGENT', 'Field Agent App'),
            ('CALL_CENTRE', 'Call Centre Agent'),
            ('MOBILE_APP', 'Mobile App'),
            ('WEB_APP', 'Web Portal'),
            ('COOPERATIVE', 'Cooperative Bulk Upload'),
            ('KIAMIS', 'KIAMIS Integration'),
        ]
    )
    onboarding_agent_id = models.UUIDField(null=True, blank=True)
    onboarding_timestamp = models.DateTimeField(default=timezone.now)
    
    # Cooperatives and groups
    cooperative = models.ForeignKey(
        Cooperative,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members'
    )
    farmer_group = models.ForeignKey(
        FarmerGroup,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members'
    )
    
    # Language preferences
    preferred_language = models.CharField(
        max_length=10,
        choices=[
            ('en', 'English'),
            ('sw', 'Kiswahili'),
            ('dho', 'Dholuo'),
            ('kam', 'Kikamba'),
            ('mer', 'Kimeru'),
            ('kik', 'Kikuyu'),
            ('luy', 'Luhya'),
            ('kal', 'Kalenjin'),
            ('maa', 'Maasai'),
            ('som', 'Somali'),
        ],
        default='sw'
    )
    secondary_language = models.CharField(max_length=10, blank=True)
    
    # DPI Integration
    kiamis_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    registration_source = models.CharField(max_length=50, default='FIELD_AGENT')
    
    # System preferences
    opted_out = models.BooleanField(default=False)
    opt_out_reason = models.TextField(blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer_mobile_number_hash']),
            models.Index(fields=['ward', 'is_active']),
            models.Index(fields=['preferred_channels', 'is_active']),
            models.Index(fields=['literacy_level']),
            models.Index(fields=['cooperative']),
            models.Index(fields=['farmer_group']),
        ]
        ordering = ['farmer_name']
    
    def __str__(self):
        return f"{self.farmer_name} ({self.farmer_uuid})"
    
    def get_mobile_number(self):
        """Retrieve decrypted mobile number."""
        encryptor = PhoneNumberEncryption()
        return encryptor.decrypt(self.farmer_mobile_number_encrypted)
    
    def get_masked_mobile(self):
        """Return masked mobile for display."""
        mobile = self.get_mobile_number()
        return self.mask_phone_number(mobile) if mobile else None
    
    def has_active_consent(self):
        """Check if farmer has valid consent for advisory services."""
        return self.consent_records.filter(
            is_active=True,
            consent_expiry__gt=timezone.now(),
            consent_status='ACTIVE'
        ).exists()
    
    def determine_best_channel(self, message_type='ADVISORY', urgency='NORMAL'):
        """AI-driven channel selection."""
        recent_activity = self.activity_logs.filter(
            created_at__gte=timezone.now() - timezone.timedelta(days=30)
        ).values('channel').annotate(count=models.Count('id')).order_by('-count')
        
        if recent_activity:
            most_active = recent_activity[0]['channel']
            if most_active in self.preferred_channels:
                return most_active
        
        for channel in self.preferred_channels:
            if channel == 'WHATSAPP' and not self.whatsapp_registered:
                continue
            if channel == 'IVR' and urgency == 'URGENT':
                return 'SMS'
            return channel
        
        return self.preferred_channels
    
    @property
    def county(self):
        return self.ward.sub_county.county if self.ward else None
    
    @property
    def subcounty(self):
        return self.ward.sub_county if self.ward else None


class ConsentRecord(BaseModel):
    """
    Immutable consent ledger required by Kenya Data Protection Act.
    """
    
    CONSENT_PURPOSES = [
        ('WEATHER_ADVISORY', 'Weather-Based Agricultural Advisories'),
        ('PEST_ALERT', 'Pest and Disease Alerts'),
        ('MARKET_PRICE', 'Market Price Information'),
        ('RESEARCH', 'Agricultural Research Participation'),
        ('SMS', 'SMS Communications'),
        ('WHATSAPP', 'WhatsApp Communications'),
        ('DATA_SHARING', 'Data Sharing with Partners'),
    ]
    
    CONSENT_STATUS = [
        ('ACTIVE', 'Active'),
        ('REVOKED', 'Revoked by Farmer'),
        ('EXPIRED', 'Naturally Expired'),
    ]
    
    LEGAL_BASIS_CHOICES = [
        ('CONSENT_DPA_2019', 'Consent under Data Protection Act 2019'),
        ('LEGITIMATE_INTEREST', 'Legitimate Interest (Research)'),
    ]
    
    farmer = models.ForeignKey(
        Farmer,
        on_delete=models.PROTECT,
        related_name='consent_records'
    )
    consent_purpose = models.CharField(max_length=20, choices=CONSENT_PURPOSES, db_index=True)
    legal_basis = models.CharField(max_length=30, choices=LEGAL_BASIS_CHOICES, default='CONSENT_DPA_2019')
    consent_status = models.CharField(max_length=10, choices=CONSENT_STATUS, default='ACTIVE', db_index=True)
    
    consent_given_at = models.DateTimeField(default=timezone.now)
    consent_expiry = models.DateTimeField()
    
    # Audit trail
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    consent_method = models.CharField(
        max_length=20,
        choices=[
            ('SMS', 'SMS Opt-in'),
            ('USSD', 'USSD Session'),
            ('KIAMIS', 'KIAMIS Portal'),
            ('PAPER', 'Paper Form'),
            ('AGENT_APP', 'Agent App'),
        ]
    )
    
    revocation_reason = models.TextField(blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'consent_purpose', 'consent_status']),
            models.Index(fields=['consent_expiry']),
        ]
        ordering = ['-consent_given_at']
    
    def __str__(self):
        return f"{self.farmer.farmer_name} - {self.consent_purpose} ({self.consent_status})"
    
    def is_valid(self):
        return (
            self.consent_status == 'ACTIVE' and
            self.is_active and
            self.consent_expiry > timezone.now()
        )
    
    def revoke_consent(self, reason=''):
        self.consent_status = 'REVOKED'
        self.revocation_reason = reason
        self.revoked_at = timezone.now()
        self.save()


class FarmPlot(BaseModel, PIIMixin):
    """Enhanced farm plot with growth tracking."""
    
    farmer = models.ForeignKey(
        Farmer,
        on_delete=models.CASCADE,
        related_name='farm_plots'
    )
    plot_name = models.CharField(max_length=100, blank=True)
    size_hectares = models.FloatField(validators=[MinValueValidator(0.01)])
    
    # Location
    FinalLatitude = models.DecimalField(max_digits=9, decimal_places=6, db_index=True)
    Finallongitude = models.DecimalField(max_digits=9, decimal_places=6, db_index=True)
    grid_id = models.CharField(max_length=50, db_index=True, blank=True)
    
    # Value chain
    value_chain_name = models.CharField(max_length=100, db_index=True)
    value_chain_category = models.CharField(max_length=50, db_index=True)
    value_chain_variety = models.CharField(max_length=100, blank=True)
    
    # Crop association
    crop_type = models.ForeignKey(
        'agriculture.CropType',
        on_delete=models.PROTECT,
        related_name='plots',
        null=True,
        blank=True
    )
    crop_variety = models.ForeignKey(
        'agriculture.CropVariety',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    # Livestock association
    livestock_type = models.ForeignKey(
        'agriculture.LivestockType',
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )
    livestock_count = models.IntegerField(null=True, blank=True)
    
    # Planting and growth
    plantingDate = models.DateField(db_index=True)
    expected_harvest_date = models.DateField(null=True, blank=True)
    growth_stage_date = models.DateField(null=True, blank=True)
    
    # Weather tracking
    cumulative_gdd = models.FloatField(default=0.0)
    last_gdd_update = models.DateField(null=True, blank=True)
    
    # Soil
    soil_type = models.ForeignKey(
        'locations.SoilType',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    # Management
    irrigation_available = models.BooleanField(default=False)
    is_organic = models.BooleanField(default=False)
    previous_crop = models.CharField(max_length=100, blank=True)
    
    # Status
    is_active_plot = models.BooleanField(default=True, db_index=True)
    harvest_completed = models.BooleanField(default=False)
    actual_harvest_date = models.DateField(null=True, blank=True)
    yield_kg_per_ha = models.FloatField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'value_chain_name']),
            models.Index(fields=['plantingDate']),
            models.Index(fields=['FinalLatitude', 'Finallongitude']),
            models.Index(fields=['grid_id']),
            models.Index(fields=['is_active_plot']),
        ]
        ordering = ['-plantingDate']
    
    def __str__(self):
        return f"{self.farmer.farmer_name}'s {self.value_chain_name} plot"
    
    @property
    def days_since_planting(self):
        if self.plantingDate:
            return (timezone.now().date() - self.plantingDate).days
        return 0
    
    @property
    def growthStage(self):
        if self.crop_type and self.plantingDate:
            stage_info = self.crop_type.get_stage_for_day(self.days_since_planting)
            return stage_info['stage']
        return 'Unknown'
    
    def get_truncated_coordinates(self):
        """Return coordinates truncated to 3 decimals for privacy."""
        return {
            'latitude': round(float(self.FinalLatitude), 3),
            'longitude': round(float(self.Finallongitude), 3)
        }