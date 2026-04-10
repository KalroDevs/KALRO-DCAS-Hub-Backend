# apps/agents/models.py
import uuid
from django.db import models
from django.utils import timezone
from django.db.models import JSONField
from core.models import BaseModel


class FieldAgent(BaseModel):
    """Extension officers and agri-preneurs."""
    
    AGENT_TYPES = [
        ('EXTENSION', 'KALRO Extension Officer'),
        ('COUNTY', 'County Agricultural Officer'),
        ('AGRI_PRENEUR', 'Agri-Preneur / Agro-Dealer'),
        ('COOP_AGENT', 'Cooperative Field Agent'),
        ('NGO', 'NGO Field Officer'),
        ('LEAD_FARMER', 'Lead Farmer / Champion'),
        ('YOUTH_AGENT', 'Youth Agri-Preneur'),
    ]
    
    agent_uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    full_name = models.CharField(max_length=200)
    agent_type = models.CharField(max_length=20, choices=AGENT_TYPES, db_index=True)
    
    # Contact
    phone_number_encrypted = models.BinaryField()
    phone_hash = models.CharField(max_length=64, db_index=True)
    email = models.EmailField(blank=True)
    
    # Coverage area
    assigned_wards = models.ManyToManyField('locations.Ward', related_name='field_agents')
    assigned_counties = models.ManyToManyField('locations.County', related_name='field_agents')
    
    # Specializations
    expertise_crops = models.ManyToManyField('agriculture.CropType', related_name='expert_agents', blank=True)
    expertise_livestock = models.ManyToManyField('agriculture.LivestockType', related_name='expert_agents', blank=True)
    
    # Organization
    organization = models.CharField(max_length=200, blank=True)
    supervisor = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Performance metrics
    farmers_registered = models.IntegerField(default=0)
    advisories_delivered = models.IntegerField(default=0)
    feedback_collected = models.IntegerField(default=0)
    average_rating = models.FloatField(default=0.0)
    
    # App access
    mobile_app_user = models.BooleanField(default=False)
    device_id = models.CharField(max_length=100, blank=True)
    last_app_login = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True, db_index=True)
    verification_status = models.CharField(
        max_length=20,
        choices=[('PENDING', 'Pending'), ('VERIFIED', 'Verified'), ('REJECTED', 'Rejected')],
        default='PENDING'
    )
    verified_by = models.ForeignKey('staff.Staff', on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['agent_type', 'is_active']),
            models.Index(fields=['phone_hash']),
            models.Index(fields=['verification_status']),
        ]
        ordering = ['full_name']
    
    def __str__(self):
        return f"{self.full_name} ({self.get_agent_type_display()})"


class FarmerInteraction(BaseModel):
    """Track all farmer-agent interactions."""
    
    INTERACTION_TYPES = [
        ('REGISTRATION', 'Farmer Registration'),
        ('PLOT_VISIT', 'Farm Plot Visit'),
        ('TRAINING', 'Training Session'),
        ('ADVISORY_FOLLOWUP', 'Advisory Follow-up'),
        ('ISSUE_REPORT', 'Issue Reported'),
        ('FEEDBACK', 'Feedback Collection'),
        ('DEMO', 'Demonstration'),
        ('INPUT_DISTRIBUTION', 'Input Distribution'),
    ]
    
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.CASCADE,
        related_name='agent_interactions'
    )
    agent = models.ForeignKey(
        FieldAgent,
        on_delete=models.PROTECT,
        related_name='interactions'
    )
    
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES, db_index=True)
    interaction_date = models.DateTimeField(default=timezone.now)
    
    # Location
    location_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Details
    notes = models.TextField(blank=True)
    photos = JSONField(default=list)
    
    # Advisory effectiveness
    related_advisory = models.ForeignKey(
        'advisories.GeneratedAdvisory',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    advisory_followed = models.BooleanField(null=True, blank=True)
    outcome_notes = models.TextField(blank=True)
    
    # Farmer satisfaction
    satisfaction_rating = models.IntegerField(
        null=True, blank=True,
        choices=[(1, 'Very Dissatisfied'), (2, 'Dissatisfied'), 
                 (3, 'Neutral'), (4, 'Satisfied'), (5, 'Very Satisfied')]
    )
    
    # Duration
    duration_minutes = models.IntegerField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'interaction_type', 'interaction_date']),
            models.Index(fields=['agent', 'interaction_date']),
        ]
        ordering = ['-interaction_date']
    
    def __str__(self):
        return f"{self.agent.full_name} - {self.farmer.farmer_name} ({self.interaction_type})"


class AgentActivityLog(BaseModel):
    """Track agent app usage and activities."""
    
    agent = models.ForeignKey(FieldAgent, on_delete=models.CASCADE, related_name='activities')
    
    activity_type = models.CharField(
        max_length=30,
        choices=[
            ('LOGIN', 'App Login'),
            ('LOGOUT', 'App Logout'),
            ('REGISTRATION', 'Farmer Registered'),
            ('SYNC', 'Data Synced'),
            ('REPORT', 'Report Submitted'),
            ('PHOTO_UPLOAD', 'Photo Uploaded'),
            ('LOCATION_UPDATE', 'Location Updated'),
        ]
    )
    
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    
    # Activity details
    details = JSONField(default=dict)
    
    # Device info
    device_info = JSONField(default=dict)
    app_version = models.CharField(max_length=20, blank=True)
    
    # Location
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['agent', 'activity_type', 'timestamp']),
        ]
        ordering = ['-timestamp']