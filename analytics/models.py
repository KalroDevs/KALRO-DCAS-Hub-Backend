# apps/analytics/models.py
from django.db import models
from django.db.models import JSONField
from django.contrib.postgres.fields import ArrayField
from core.models import BaseModel


class AdvisoryEffectiveness(BaseModel):
    """Track effectiveness of advisories through various feedback channels."""
    
    advisory = models.ForeignKey(
        'advisories.GeneratedAdvisory',
        on_delete=models.CASCADE,
        related_name='effectiveness_tracking'
    )
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.CASCADE,
        related_name='advisory_feedback'
    )
    
    # Feedback sources
    feedback_source = models.CharField(
        max_length=20,
        choices=[
            ('FIELD_AGENT', 'Field Agent Report'),
            ('FARMER_SELF', 'Farmer Self-Report'),
            ('SMS_RESPONSE', 'SMS Response'),
            ('USSD_FEEDBACK', 'USSD Feedback'),
            ('WHATSAPP', 'WhatsApp Response'),
            ('CALL_CENTRE', 'Call Centre Follow-up'),
        ]
    )
    
    # Was advisory followed?
    advisory_followed = models.BooleanField(null=True, blank=True)
    follow_reason = models.TextField(blank=True)
    
    # Outcome tracking
    predicted_outcome = models.TextField(blank=True)
    actual_outcome = models.TextField(blank=True)
    outcome_match = models.BooleanField(null=True, blank=True)
    
    # Quantitative metrics
    yield_impact_percent = models.FloatField(null=True, blank=True)
    cost_savings_ksh = models.IntegerField(null=True, blank=True)
    time_saved_days = models.IntegerField(null=True, blank=True)
    
    # Ratings
    satisfaction_rating = models.IntegerField(null=True, blank=True, choices=[(1, 'Very Poor'), (2, 'Poor'), (3, 'Average'), (4, 'Good'), (5, 'Excellent')])
    usefulness_rating = models.IntegerField(null=True, blank=True, choices=[(1, 'Not Useful'), (2, 'Slightly Useful'), (3, 'Moderately Useful'), (4, 'Very Useful'), (5, 'Extremely Useful')])
    timeliness_rating = models.IntegerField(null=True, blank=True, choices=[(1, 'Too Late'), (2, 'Late'), (3, 'On Time'), (4, 'Early'), (5, 'Perfect Timing')])
    clarity_rating = models.IntegerField(null=True, blank=True, choices=[(1, 'Very Confusing'), (2, 'Confusing'), (3, 'Understandable'), (4, 'Clear'), (5, 'Very Clear')])
    
    # Comments
    farmer_comments = models.TextField(blank=True)
    suggestions = models.TextField(blank=True)
    
    # Verification
    verified_by_agent = models.ForeignKey('agents.FieldAgent', on_delete=models.PROTECT, null=True, blank=True)
    agent_notes = models.TextField(blank=True)
    
    # Photos
    outcome_photos = JSONField(default=list)
    
    class Meta:
        indexes = [
            models.Index(fields=['advisory', 'feedback_source']),
            models.Index(fields=['farmer', 'created_at']),
            models.Index(fields=['advisory_followed']),
        ]
        unique_together = ['advisory', 'farmer', 'feedback_source']
        verbose_name_plural = "Advisory Effectiveness"
    
    def __str__(self):
        return f"Effectiveness for {self.advisory.id} - {self.farmer.farmer_name}"


class FarmerActivityLog(BaseModel):
    """Comprehensive activity tracking for channel preference learning."""
    
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.CASCADE,
        related_name='activity_logs'
    )
    
    activity_type = models.CharField(
        max_length=30,
        choices=[
            ('ADVISORY_RECEIVED', 'Advisory Received'),
            ('ADVISORY_OPENED', 'Advisory Opened/Read'),
            ('ADVISORY_FOLLOWED', 'Advisory Followed'),
            ('QUESTION_ASKED', 'Question Asked'),
            ('RESPONSE_SENT', 'Response Sent'),
            ('USSD_SESSION', 'USSD Session'),
            ('WHATSAPP_INTERACTION', 'WhatsApp Interaction'),
            ('APP_LOGIN', 'Mobile App Login'),
            ('WEB_LOGIN', 'Web Portal Login'),
            ('CALL_RECEIVED', 'Call Centre Call'),
            ('AGENT_VISIT', 'Field Agent Visit'),
        ]
    )
    
    channel = models.CharField(max_length=20, choices=[
        ('SMS', 'SMS'), ('WHATSAPP', 'WhatsApp'), ('USSD', 'USSD'),
        ('IVR', 'IVR'), ('CALL_CENTRE', 'Call Centre'), ('MOBILE_APP', 'Mobile App'),
        ('WEB_APP', 'Web App'), ('AGENT', 'Field Agent')
    ])
    
    timestamp = models.DateTimeField(db_index=True)
    
    # Activity details
    reference_id = models.UUIDField(null=True, blank=True)
    details = JSONField(default=dict)
    
    # Engagement metrics
    response_time_seconds = models.IntegerField(null=True, blank=True)
    session_duration_seconds = models.IntegerField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'activity_type', 'timestamp']),
            models.Index(fields=['channel', 'timestamp']),
        ]
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.farmer.farmer_name} - {self.activity_type} - {self.timestamp}"


class CropConditionReport(BaseModel):
    """Farmer-reported crop conditions with image analysis."""
    
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.CASCADE,
        related_name='crop_reports'
    )
    farm_plot = models.ForeignKey(
        'beneficiaries.FarmPlot',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    
    report_date = models.DateField(db_index=True)
    
    # Crop status
    crop_stage_observed = models.CharField(max_length=50)
    crop_health = models.CharField(
        max_length=20,
        choices=[('EXCELLENT', 'Excellent'), ('GOOD', 'Good'), ('FAIR', 'Fair'), ('POOR', 'Poor'), ('FAILED', 'Crop Failure')]
    )
    
    # Observations
    pest_observed = models.BooleanField(default=False)
    pest_type = models.CharField(max_length=100, blank=True)
    pest_severity = models.CharField(max_length=20, blank=True)
    
    disease_observed = models.BooleanField(default=False)
    disease_type = models.CharField(max_length=100, blank=True)
    disease_severity = models.CharField(max_length=20, blank=True)
    
    water_stress = models.BooleanField(default=False)
    nutrient_deficiency = models.BooleanField(default=False)
    weed_pressure = models.CharField(max_length=20, blank=True)
    
    # Images
    images = JSONField(default=list)
    image_ai_analysis = JSONField(default=dict)
    
    # Location
    report_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    report_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Follow-up
    requires_follow_up = models.BooleanField(default=False)
    follow_up_completed = models.BooleanField(default=False)
    follow_up_notes = models.TextField(blank=True)
    
    # AI assessment
    ai_diagnosis = JSONField(default=dict)
    ai_recommendations = JSONField(default=list)
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'report_date']),
            models.Index(fields=['crop_health']),
            models.Index(fields=['requires_follow_up', 'follow_up_completed']),
        ]
        ordering = ['-report_date']
    
    def __str__(self):
        return f"Crop Report - {self.farmer.farmer_name} - {self.report_date}"