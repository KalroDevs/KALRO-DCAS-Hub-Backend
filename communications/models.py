# apps/communications/models.py
from django.db import models
from django.utils import timezone
from django.db.models import JSONField
from core.models import BaseModel


class MessageDelivery(BaseModel):
    """Track message delivery across all channels."""
    
    DELIVERY_CHANNELS = [
        ('SMS', 'SMS Text'),
        ('WHATSAPP', 'WhatsApp'),
        ('USSD', 'USSD Session'),
        ('IVR', 'Voice Call'),
        ('CALL_CENTRE', 'Call Centre'),
        ('MOBILE_APP', 'Mobile App Push'),
        ('WEB_APP', 'Web Notification'),
        ('EMAIL', 'Email'),
    ]
    
    DELIVERY_STATUS = [
        ('QUEUED', 'Queued for Delivery'),
        ('SENT', 'Sent to Gateway'),
        ('DELIVERED', 'Delivered to Device'),
        ('READ', 'Read/Opened'),
        ('FAILED', 'Delivery Failed'),
        ('BOUNCED', 'Bounced/Invalid'),
    ]
    
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.CASCADE,
        related_name='messages'
    )
    advisory = models.ForeignKey(
        'advisories.GeneratedAdvisory',
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )
    
    channel = models.CharField(max_length=20, choices=DELIVERY_CHANNELS, db_index=True)
    status = models.CharField(max_length=15, choices=DELIVERY_STATUS, default='QUEUED', db_index=True)
    
    # Message content
    message_content = models.TextField()
    translated_content = JSONField(default=dict)
    
    # Visual assets
    image_urls = JSONField(default=list)
    infographic_sent = models.BooleanField(default=False)
    
    # Delivery tracking
    scheduled_for = models.DateTimeField(default=timezone.now, db_index=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Channel-specific metadata
    sms_message_id = models.CharField(max_length=100, blank=True)
    whatsapp_message_id = models.CharField(max_length=100, blank=True)
    ussd_session_id = models.CharField(max_length=100, blank=True)
    call_sid = models.CharField(max_length=100, blank=True)
    
    # Cost tracking
    delivery_cost = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    
    # Response tracking
    requires_response = models.BooleanField(default=False)
    response_received = models.BooleanField(default=False)
    response_content = models.TextField(blank=True)
    response_received_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'channel', 'status']),
            models.Index(fields=['scheduled_for', 'status']),
            models.Index(fields=['advisory', 'status']),
        ]
        ordering = ['-scheduled_for']
        verbose_name_plural = "Message Deliveries"
    
    def __str__(self):
        return f"{self.channel} to {self.farmer.farmer_name} ({self.status})"


class FarmerResponse(BaseModel):
    """Handle farmer responses and follow-up questions."""
    
    RESPONSE_TYPES = [
        ('QUESTION', 'Follow-up Question'),
        ('FEEDBACK', 'Feedback on Advisory'),
        ('REPORT', 'Crop Condition Report'),
        ('IMAGE', 'Image Upload'),
        ('OPT_OUT', 'Opt-out Request'),
        ('HELP', 'Help Request'),
        ('COMPLAINT', 'Complaint'),
        ('COMPLIMENT', 'Compliment'),
    ]
    
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.CASCADE,
        related_name='responses'
    )
    original_message = models.ForeignKey(
        MessageDelivery,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    response_type = models.CharField(max_length=15, choices=RESPONSE_TYPES, db_index=True)
    response_channel = models.CharField(max_length=20, choices=MessageDelivery.DELIVERY_CHANNELS)
    
    # Content
    question_text = models.TextField(blank=True)
    report_details = JSONField(default=dict)
    
    # Image uploads
    image_urls = JSONField(default=list)
    image_analysis = JSONField(default=dict)
    
    # Location
    response_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    response_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Processing
    is_processed = models.BooleanField(default=False, db_index=True)
    assigned_to_agent = models.ForeignKey(
        'agents.FieldAgent',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    assigned_to_staff = models.ForeignKey(
        'staff.Staff',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    # AI response
    auto_response = models.TextField(blank=True)
    auto_response_sent = models.BooleanField(default=False)
    auto_response_confidence = models.FloatField(null=True, blank=True)
    
    # Human response
    human_response = models.TextField(blank=True)
    responded_by_agent = models.ForeignKey(
        'agents.FieldAgent',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='handled_responses'
    )
    responded_by_staff = models.ForeignKey(
        'staff.Staff',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='handled_responses'
    )
    responded_at = models.DateTimeField(null=True, blank=True)
    
    # Satisfaction
    resolution_satisfactory = models.BooleanField(null=True, blank=True)
    resolution_rating = models.IntegerField(null=True, blank=True, choices=[(1, 'Poor'), (2, 'Fair'), (3, 'Good'), (4, 'Excellent')])
    
    # Priority
    priority = models.IntegerField(default=2, choices=[(1, 'Low'), (2, 'Medium'), (3, 'High'), (4, 'Urgent')])
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'response_type', 'is_processed']),
            models.Index(fields=['priority', 'is_processed']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-priority', '-created_at']
    
    def __str__(self):
        return f"{self.farmer.farmer_name} - {self.response_type}"


class USSDInteraction(BaseModel):
    """Track USSD sessions."""
    
    session_id = models.CharField(max_length=100, unique=True, db_index=True)
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    phone_number_hash = models.CharField(max_length=64, db_index=True)
    phone_number_encrypted = models.BinaryField()
    
    # Session flow
    current_menu = models.CharField(max_length=50)
    menu_history = JSONField(default=list)
    user_inputs = JSONField(default=list)
    
    # Content accessed
    advisory_viewed = models.ForeignKey(
        'advisories.GeneratedAdvisory',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    weather_checked = models.BooleanField(default=False)
    market_prices_viewed = JSONField(default=list)
    
    # Session metadata
    session_start = models.DateTimeField(default=timezone.now)
    session_end = models.DateTimeField(null=True, blank=True)
    session_duration_seconds = models.IntegerField(null=True, blank=True)
    
    # Network info
    network_code = models.CharField(max_length=10, blank=True)
    service_code = models.CharField(max_length=20, blank=True)
    
    # Outcome
    action_taken = models.CharField(max_length=50, blank=True)
    session_completed = models.BooleanField(default=False)
    
    class Meta:
        indexes = [
            models.Index(fields=['session_id']),
            models.Index(fields=['phone_number_hash', 'session_start']),
            models.Index(fields=['farmer', 'session_start']),
        ]
        ordering = ['-session_start']
    
    def __str__(self):
        return f"USSD Session {self.session_id}"


class CallCentreLog(BaseModel):
    """Track call centre interactions."""
    
    CALL_TYPES = [
        ('INBOUND', 'Inbound Call'),
        ('OUTBOUND', 'Outbound Call'),
        ('MISSED', 'Missed Call'),
        ('VOICEMAIL', 'Voicemail'),
    ]
    
    CALL_OUTCOMES = [
        ('ANSWERED', 'Answered'),
        ('NO_ANSWER', 'No Answer'),
        ('BUSY', 'Busy'),
        ('FAILED', 'Failed'),
        ('COMPLETED', 'Completed'),
        ('CALLBACK', 'Callback Scheduled'),
    ]
    
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.CASCADE,
        related_name='calls'
    )
    agent = models.ForeignKey(
        'agents.FieldAgent',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='calls'
    )
    
    call_type = models.CharField(max_length=10, choices=CALL_TYPES, default='INBOUND')
    outcome = models.CharField(max_length=15, choices=CALL_OUTCOMES, default='ANSWERED')
    
    # Call details
    call_sid = models.CharField(max_length=100, blank=True)
    phone_number_encrypted = models.BinaryField()
    
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.IntegerField(null=True, blank=True)
    
    # Content
    call_reason = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    recording_url = models.URLField(blank=True)
    transcription = models.TextField(blank=True)
    
    # Follow-up
    requires_callback = models.BooleanField(default=False)
    callback_scheduled = models.DateTimeField(null=True, blank=True)
    callback_completed = models.BooleanField(default=False)
    
    # Satisfaction
    satisfaction_rating = models.IntegerField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'started_at']),
            models.Index(fields=['call_type', 'outcome']),
            models.Index(fields=['requires_callback', 'callback_scheduled']),
        ]
        ordering = ['-started_at']
    
    def __str__(self):
        return f"Call with {self.farmer.farmer_name} - {self.started_at}"


class WhatsAppInteraction(BaseModel):
    """Track WhatsApp conversations."""
    
    farmer = models.ForeignKey(
        'beneficiaries.Farmer',
        on_delete=models.CASCADE,
        related_name='whatsapp_interactions'
    )
    
    # WhatsApp identifiers
    wa_id = models.CharField(max_length=50, db_index=True)
    message_id = models.CharField(max_length=100, unique=True)
    
    # Message details
    message_type = models.CharField(
        max_length=20,
        choices=[('TEXT', 'Text'), ('IMAGE', 'Image'), ('VIDEO', 'Video'), 
                 ('AUDIO', 'Audio'), ('DOCUMENT', 'Document'), ('LOCATION', 'Location')]
    )
    
    direction = models.CharField(max_length=10, choices=[('IN', 'Incoming'), ('OUT', 'Outgoing')])
    
    # Content
    text_content = models.TextField(blank=True)
    media_url = models.URLField(blank=True)
    media_type = models.CharField(max_length=50, blank=True)
    
    # Context
    timestamp = models.DateTimeField(db_index=True)
    delivered = models.BooleanField(default=False)
    read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Business logic
    is_automated_response = models.BooleanField(default=False)
    intent_detected = models.CharField(max_length=50, blank=True)
    sentiment = models.CharField(
        max_length=10,
        choices=[('POSITIVE', 'Positive'), ('NEUTRAL', 'Neutral'), ('NEGATIVE', 'Negative')],
        blank=True
    )
    
    # Related objects
    related_advisory = models.ForeignKey(
        'advisories.GeneratedAdvisory',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'timestamp']),
            models.Index(fields=['wa_id', 'timestamp']),
            models.Index(fields=['direction', 'timestamp']),
        ]
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"WhatsApp {self.direction} - {self.farmer.farmer_name} - {self.timestamp}"