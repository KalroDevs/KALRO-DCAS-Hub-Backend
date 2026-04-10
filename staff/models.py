# apps/staff/models.py
import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.contrib.postgres.fields import JSONField
from core.models import BaseModel


class ResearchStation(BaseModel):
    """KALRO Research Centers across Kenya."""
    
    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=20, unique=True)
    
    location_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)    
    
    # Contact
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20)
    physical_address = models.TextField(blank=True)
    
    # Specializations
    specializations_primary_crops = models.ManyToManyField(
        'agriculture.CropType',
        related_name='research_stations',
        blank=True
    )
    specializations_primary_livestock = models.ManyToManyField(
        'agriculture.LivestockType',
        related_name='research_stations',
        blank=True
    )
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class Staff(AbstractUser):
    """
    Extended User model for KALRO staff members.
    Used for all staff including scientists, administrators, and validators.
    """
    
    STAFF_ROLES = [        
        ('ADMIN', 'Administrator'),
        ('SCIENTIST', 'Scientist'),
        ('FIELD_OFFICER', 'Field Officer'),
        ('ICT_OFFICER', 'ICT Officer'),
    ]
    
    VALIDATION_LEVELS = [
        (1, 'Junior - Review Only'),
        (2, 'Standard - Normal Approval'),
        (3, 'Senior - Final Approval'),
        (4, 'Director - Override Authority'),
    ]

    DIRECTORATE_CHOICES = [
        ("DG_OFFICE", "Office of the Director General"),
        ("DDG_CROPS", "Deputy Director General – Crops"),
        ("DDG_LIVESTOCK", "Deputy Director General – Livestock"),
        ("CROPS_RESEARCH", "Crops Research Directorate"),
        ("LIVESTOCK_RESEARCH", "Livestock Research Directorate"),
        ("BIOTECH_GERMPLASM", "Biotechnology & Genetic Resources Directorate"),
        ("NATURAL_RESOURCES", "Natural Resources & Environment Directorate"),
        ("FOOD_POSTHARVEST", "Food Science, Nutrition & Postharvest Directorate"),
        ("SOCIOECONOMICS", "Socio-Economics & Policy Directorate"),
        ("CORPORATE_SERVICES", "Corporate Services Directorate"),
        ("FINANCE", "Finance & Accounts Directorate"),
        ("HR_ADMIN", "Human Resources & Administration Directorate"),
        ("PLANNING_M_E", "Planning, Monitoring & Evaluation Directorate"),
        ("ICT_DA", "ICT and Digital Agriculture Directorate"),
        ("SUPPLY_CHAIN", "Supply Chain & Procurement Directorate"),
        ("COMMUNICATION", "Public Communications & Outreach Directorate"),
    ]
    
    # Override ID to use UUID
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Professional information
    staff_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    title = models.CharField(max_length=20, choices=[
        ('Dr.', 'Dr.'),
        ('Prof.', 'Prof.'),
        ('Mr.', 'Mr.'),
        ('Ms.', 'Ms.'),
        ('Mrs.', 'Mrs.'),
    ], default='Ms.', null=True, blank=True)
    
    staff_role = models.CharField(
        max_length=20,
        choices=STAFF_ROLES,
        default='SCIENTIST',
        db_index=True,
        null=True,
        blank=True
    )
    
    specialization_profile = models.TextField(null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    directorate = models.CharField(max_length=100, choices=DIRECTORATE_CHOICES, null=True, blank=True)
    
    research_station = models.ForeignKey(
        ResearchStation,
        on_delete=models.PROTECT,
        related_name='staff_members',
        null=True,
        blank=True
    )
    
    # Areas of expertise
    expertise_crops = models.ManyToManyField(
        'agriculture.CropType',
        related_name='expert_staff',
        blank=True
    )
    expertise_livestock = models.ManyToManyField(
        'agriculture.LivestockType',
        related_name='expert_staff',
        blank=True
    )
    expertise_other = models.CharField(max_length=100, null=True, blank=True)
   
    # Validation authority (for staff/validators)
    validation_level = models.IntegerField(
        choices=VALIDATION_LEVELS,
        default=2
    )
    
    # Special permissions
    can_approve_urgent = models.BooleanField(default=False)
    can_override_validation = models.BooleanField(default=False)
    max_approval_risk_level = models.CharField(
        max_length=10,
        choices=[('LOW', 'Low'), ('MEDIUM', 'Medium'), ('HIGH', 'High'), ('CRITICAL', 'Critical')],
        default='HIGH'
    )
    
    # Workload tracking
    is_on_duty = models.BooleanField(default=True, db_index=True)
    current_workload = models.IntegerField(default=0)
    max_daily_reviews = models.IntegerField(default=50)
    
    # Performance metrics
    total_validations = models.IntegerField(default=0)
    average_validation_time_minutes = models.FloatField(default=0.0)
    approval_rate = models.FloatField(default=0.0)
    
    # Contact
    phone_number = models.CharField(max_length=20, blank=True)
    office_location = models.CharField(max_length=200, blank=True)
    
    # Audit compliance
    last_password_change = models.DateTimeField(default=timezone.now)
    account_locked_until = models.DateTimeField(null=True, blank=True)
    failed_login_attempts = models.IntegerField(default=0)
    
    # Override Django's default relations
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='staff_set',
        blank=True
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='staff_permissions_set',
        blank=True
    )
    
    class Meta:
        verbose_name = 'Staff Member'
        verbose_name_plural = 'Staff Members'
        ordering = ['research_station__name', 'last_name']
    
    def __str__(self):
        if self.title and self.get_full_name():
            return f"{self.title} {self.get_full_name()} ({self.get_staff_role_display()})"
        return self.username
    
    def can_approve_advisory(self, advisory_draft):
        """Check if staff member can approve this advisory."""
        if self.validation_level < 2:
            return False
        
        if advisory_draft.priority >= 4 and not self.can_approve_urgent:
            return False
        
        risk_levels = {'LOW': 1, 'MEDIUM': 2, 'HIGH': 3, 'CRITICAL': 4}
        if risk_levels.get(advisory_draft.risk_level, 0) > risk_levels.get(self.max_approval_risk_level, 0):
            return False
        
        return True
    
    def get_daily_review_count(self):
        """Count reviews performed today."""
        return self.validation_actions.filter(
            created_at__date=timezone.now().date()
        ).count()
    
    def is_at_review_limit(self):
        return self.get_daily_review_count() >= self.max_daily_reviews
    
    def get_pending_reviews(self):
        """Get pending reviews assigned to this staff member."""
        from apps.advisories.models import RawAdvisoryDraft
        return RawAdvisoryDraft.objects.filter(
            assigned_staff=self,
            validation_status__in=['PENDING', 'UNDER_REVIEW']
        )
    
    @property
    def is_scientist(self):
        return self.staff_role == 'SCIENTIST'
    
    @property
    def is_validator(self):
        return self.staff_role in ['SCIENTIST', 'ADMIN']
    
    @property
    def is_admin(self):
        return self.staff_role in ['ADMIN', 'ICT_OFFICER']
    
    @property
    def is_field_officer(self):
        return self.staff_role == 'FIELD_OFFICER'


class StaffSchedule(BaseModel):
    """Staff duty schedule."""
    
    staff_member = models.ForeignKey(
        Staff,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    date = models.DateField(db_index=True)
    
    shift_type = models.CharField(
        max_length=20,
        choices=[
            ('MORNING', 'Morning (6AM-2PM)'),
            ('AFTERNOON', 'Afternoon (2PM-6PM)'),
            ('FULL_DAY', 'Full Day'),
            ('ON_CALL', 'On Call'),
            ('OFF', 'Off Duty'),
        ]
    )
    
    is_primary = models.BooleanField(default=False, help_text="Primary validator for urgent advisories")
    backup_for = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)
    
    notes = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['staff_member', 'date']
        ordering = ['date', 'staff_member__last_name']
        verbose_name = 'Staff Schedule'
        verbose_name_plural = 'Staff Schedules'
    
    def __str__(self):
        return f"{self.staff_member.get_full_name()} - {self.date} ({self.shift_type})"