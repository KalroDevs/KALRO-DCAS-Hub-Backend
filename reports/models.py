# apps/reports/models.py
from django.db import models
from django.db.models import JSONField
from django.contrib.postgres.fields import ArrayField
from core.models import BaseModel


class AdvisoryReport(BaseModel):
    """Aggregated reporting data for dashboards."""
    
    REPORT_PERIODS = [
        ('DAILY', 'Daily Report'),
        ('WEEKLY', 'Weekly Report'),
        ('MONTHLY', 'Monthly Report'),
        ('QUARTERLY', 'Quarterly Report'),
        ('ANNUAL', 'Annual Report'),
    ]
    
    report_date = models.DateField(db_index=True)
    report_period = models.CharField(max_length=10, choices=REPORT_PERIODS, db_index=True)
    
    # Geographic scope
    county = models.ForeignKey('locations.County', on_delete=models.PROTECT, null=True, blank=True)
    sub_county = models.ForeignKey('locations.SubCounty', on_delete=models.PROTECT, null=True, blank=True)
    ward = models.ForeignKey('locations.Ward', on_delete=models.PROTECT, null=True, blank=True)
    
    # Advisory metrics
    total_advisories_sent = models.IntegerField(default=0)
    advisories_by_type = JSONField(default=dict)
    advisories_by_risk_level = JSONField(default=dict)
    
    # Delivery metrics
    total_farmers_reached = models.IntegerField(default=0)
    unique_farmers_reached = models.IntegerField(default=0)
    deliveries_by_channel = JSONField(default=dict)
    delivery_success_rate = models.FloatField(default=0.0)
    
    # Value chain coverage
    crops_covered = JSONField(default=list)
    varieties_covered = JSONField(default=list)
    livestock_covered = JSONField(default=list)
    
    # Demographic breakdown
    gender_breakdown = JSONField(default=dict)
    language_breakdown = JSONField(default=dict)
    literacy_level_breakdown = JSONField(default=dict)
    age_group_breakdown = JSONField(default=dict)
    
    # Effectiveness metrics
    average_satisfaction_rating = models.FloatField(default=0.0)
    average_usefulness_rating = models.FloatField(default=0.0)
    advisory_follow_rate = models.FloatField(default=0.0)
    
    # Feedback metrics
    total_feedback_received = models.IntegerField(default=0)
    positive_feedback_count = models.IntegerField(default=0)
    negative_feedback_count = models.IntegerField(default=0)
    
    # Response metrics
    questions_received = models.IntegerField(default=0)
    questions_answered = models.IntegerField(default=0)
    average_response_time_minutes = models.FloatField(default=0.0)
    
    # Cost metrics
    total_delivery_cost_ksh = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    cost_per_farmer_ksh = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    
    # Raw data
    raw_metrics = JSONField(default=dict)
    
    class Meta:
        indexes = [
            models.Index(fields=['report_date', 'report_period']),
            models.Index(fields=['county', 'report_date']),
        ]
        unique_together = ['report_date', 'report_period', 'county', 'sub_county', 'ward']
    
    def __str__(self):
        scope = self.county.name if self.county else 'National'
        return f"{self.get_report_period_display()} - {scope} - {self.report_date}"


class StaffProductivityReport(BaseModel):
    """Track staff validation performance."""
    
    report_date = models.DateField(db_index=True)
    report_period = models.CharField(max_length=10, choices=AdvisoryReport.REPORT_PERIODS)
    staff = models.ForeignKey('staff.Staff', on_delete=models.CASCADE)
    
    # Validation metrics
    advisories_reviewed = models.IntegerField(default=0)
    advisories_approved = models.IntegerField(default=0)
    advisories_rejected = models.IntegerField(default=0)
    advisories_edited = models.IntegerField(default=0)
    
    # Time metrics
    average_review_time_minutes = models.FloatField(default=0.0)
    fastest_review_minutes = models.IntegerField(null=True, blank=True)
    slowest_review_minutes = models.IntegerField(null=True, blank=True)
    total_review_time_minutes = models.IntegerField(default=0)
    
    # Urgent handling
    urgent_advisories_handled = models.IntegerField(default=0)
    average_urgent_response_minutes = models.FloatField(default=0.0)
    
    # Peer review
    peer_reviews_completed = models.IntegerField(default=0)
    peer_reviews_received = models.IntegerField(default=0)
    
    # Effectiveness
    advisories_with_positive_feedback = models.IntegerField(default=0)
    average_advisory_effectiveness = models.FloatField(default=0.0)
    
    # Workload
    average_daily_workload = models.FloatField(default=0.0)
    peak_workload = models.IntegerField(default=0)
    
    class Meta:
        indexes = [
            models.Index(fields=['staff', 'report_date']),
            models.Index(fields=['report_date', 'report_period']),
        ]
        unique_together = ['report_date', 'report_period', 'staff']
    
    def __str__(self):
        return f"{self.staff.get_full_name()} - {self.report_date}"


class ChannelPerformanceReport(BaseModel):
    """Track effectiveness of different delivery channels."""
    
    report_date = models.DateField(db_index=True)
    report_period = models.CharField(max_length=10, choices=AdvisoryReport.REPORT_PERIODS)
    channel = models.CharField(max_length=20, choices=[
        ('SMS', 'SMS'), ('WHATSAPP', 'WhatsApp'), ('USSD', 'USSD'),
        ('IVR', 'IVR'), ('CALL_CENTRE', 'Call Centre'), ('MOBILE_APP', 'Mobile App')
    ], db_index=True)
    
    # Delivery metrics
    messages_sent = models.IntegerField(default=0)
    messages_delivered = models.IntegerField(default=0)
    messages_read = models.IntegerField(default=0)
    delivery_rate = models.FloatField(default=0.0)
    read_rate = models.FloatField(default=0.0)
    
    # Engagement metrics
    responses_received = models.IntegerField(default=0)
    response_rate = models.FloatField(default=0.0)
    average_response_time_minutes = models.FloatField(default=0.0)
    
    # Effectiveness
    follow_rate = models.FloatField(default=0.0)
    satisfaction_rating = models.FloatField(default=0.0)
    
    # Cost metrics
    total_cost_ksh = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    cost_per_message_ksh = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    cost_per_engaged_farmer_ksh = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    
    # Demographics
    farmer_demographics = JSONField(default=dict)
    unique_farmers = models.IntegerField(default=0)
    
    class Meta:
        indexes = [
            models.Index(fields=['report_date', 'channel']),
            models.Index(fields=['report_period', 'channel']),
        ]
        unique_together = ['report_date', 'report_period', 'channel']
    
    def __str__(self):
        return f"{self.channel} - {self.report_date}"


class FarmerEngagementReport(BaseModel):
    """Track farmer engagement and retention."""
    
    report_date = models.DateField(db_index=True)
    report_period = models.CharField(max_length=10, choices=AdvisoryReport.REPORT_PERIODS)
    
    # Geographic scope
    county = models.ForeignKey('locations.County', on_delete=models.PROTECT, null=True, blank=True)
    
    # Active farmers
    total_registered_farmers = models.IntegerField(default=0)
    active_farmers = models.IntegerField(default=0)
    new_farmers = models.IntegerField(default=0)
    churned_farmers = models.IntegerField(default=0)
    
    # Engagement levels
    high_engagement_count = models.IntegerField(default=0)
    medium_engagement_count = models.IntegerField(default=0)
    low_engagement_count = models.IntegerField(default=0)
    inactive_count = models.IntegerField(default=0)
    
    # Activity metrics
    average_sessions_per_farmer = models.FloatField(default=0.0)
    average_advisories_per_farmer = models.FloatField(default=0.0)
    average_responses_per_farmer = models.FloatField(default=0.0)
    
    # Channel preferences
    channel_preferences = JSONField(default=dict)
    channel_switches = models.IntegerField(default=0)
    
    # Retention
    retention_rate_30d = models.FloatField(default=0.0)
    retention_rate_90d = models.FloatField(default=0.0)
    
    # Demographics of active farmers
    active_demographics = JSONField(default=dict)
    
    class Meta:
        indexes = [
            models.Index(fields=['report_date', 'report_period']),
            models.Index(fields=['county', 'report_date']),
        ]
        unique_together = ['report_date', 'report_period', 'county']
    
    def __str__(self):
        scope = self.county.name if self.county else 'National'
        return f"Engagement Report - {scope} - {self.report_date}"