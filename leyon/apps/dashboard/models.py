"""
Dashboard models — Hero media, message templates, activity logs.
"""
from django.db import models
from django.utils import timezone


# ── Hero Media ─────────────────────────────────────────────
class HeroVideo(models.Model):
    """One video hero per page (currently just homepage)."""
    PAGE_CHOICES = [
        ('home', 'Homepage'),
        ('tournaments', 'Tournaments'),
        ('about', 'About'),
    ]
    page = models.CharField(max_length=30, choices=PAGE_CHOICES, default='home', unique=True)
    video_file = models.FileField(upload_to='hero/videos/', null=True, blank=True,
        help_text='Upload MP4 (recommended max 10MB, 1080p)')
    video_url = models.URLField(blank=True,
        help_text='OR paste YouTube/Vimeo URL (used if no file uploaded)')
    poster_image = models.ImageField(upload_to='hero/posters/', null=True, blank=True,
        help_text='Fallback image shown while video loads / on mobile')
    overlay_opacity = models.DecimalField(max_digits=3, decimal_places=2, default=0.55,
        help_text='Dark overlay opacity (0.0 - 1.0) for text readability')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['page']

    def __str__(self):
        return f'Video Hero - {self.get_page_display()}'


class HeroSlide(models.Model):
    """Slideshow images for any page."""
    PAGE_CHOICES = [
        ('tournaments', 'Tournaments'),
        ('rankings', 'Rankings'),
        ('academies', 'Academies'),
        ('clash', 'Leyon Clash'),
        ('gallery', 'Gallery'),
        ('about', 'About'),
        ('contact', 'Contact'),
        ('faq', 'FAQ'),
    ]
    page = models.CharField(max_length=30, choices=PAGE_CHOICES)
    image = models.ImageField(upload_to='hero/slides/')
    caption = models.CharField(max_length=200, blank=True)
    subcaption = models.CharField(max_length=300, blank=True)
    link_url = models.CharField(max_length=500, blank=True,
        help_text='Optional click-through URL')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['page', 'order']

    def __str__(self):
        return f'{self.get_page_display()} - {self.caption or f"Slide #{self.pk}"}'


# ── Message Templates (Editable WhatsApp/Email/SMS templates) ─────
class MessageTemplate(models.Model):
    CHANNEL_CHOICES = [
        ('whatsapp', 'WhatsApp'),
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('in_app', 'In-App'),
    ]
    EVENT_CHOICES = [
        ('registration_payment_success', 'Payment Success - Registration Confirmation'),
        ('registration_pending_payment', 'Registration - Awaiting Payment'),
        ('match_scheduled', 'Match Scheduled'),
        ('match_reminder_1day', 'Match Reminder (1 Day Before)'),
        ('match_reminder_1hour', 'Match Reminder (1 Hour Before)'),
        ('tournament_announcement', 'New Tournament Announcement'),
        ('tournament_4days', 'Tournament Countdown - 4 Days'),
        ('tournament_3days', 'Tournament Countdown - 3 Days'),
        ('tournament_2days', 'Tournament Countdown - 2 Days'),
        ('tournament_1day', 'Tournament Countdown - 1 Day (Tomorrow)'),
        ('tournament_today', 'Tournament Day'),
        ('clash_received', 'Clash Challenge Received'),
        ('clash_accepted', 'Clash Challenge Accepted'),
        ('clash_scheduled', 'Clash Match Scheduled'),
        ('ranking_update', 'Ranking Position Update'),
        ('welcome', 'Welcome / Onboarding'),
        ('otp', 'OTP Code'),
        ('password_reset', 'Password Reset'),
        ('custom', 'Custom Broadcast'),
    ]

    slug = models.SlugField(max_length=80, unique=True)
    event = models.CharField(max_length=50, choices=EVENT_CHOICES, default='custom')
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES)

    subject = models.CharField(max_length=200, blank=True,
        help_text='Email subject (for email channel only)')
    body = models.TextField(
        help_text='Message body. Use {{placeholder}} for dynamic content. '
                  'Available: {{player_name}}, {{tournament_name}}, {{date}}, '
                  '{{venue}}, {{registration_id}}, {{amount}}, {{tournament_url}}, '
                  '{{receipt_url}}, {{days_to_go}}')

    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['event', 'channel']

    def __str__(self):
        return f'[{self.channel}] {self.get_event_display()}'

    def render(self, context):
        """Replace {{placeholders}} with context values."""
        body = self.body
        subject = self.subject
        for key, val in context.items():
            body = body.replace('{{' + key + '}}', str(val))
            subject = subject.replace('{{' + key + '}}', str(val))
        return {'subject': subject, 'body': body}


# ── Activity Log ──────────────────────────────────────────
class ActivityLog(models.Model):
    """Audit trail of admin actions."""
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=50)
    object_type = models.CharField(max_length=50, blank=True)
    object_id = models.CharField(max_length=50, blank=True)
    description = models.CharField(max_length=300)
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} - {self.action} - {self.created_at}'


# ── Integration Config ──────────────────────────────────────
class IntegrationConfig(models.Model):
    """Stores OTP / Payment / WhatsApp provider configurations."""
    SERVICE_CHOICES = [
        ('otp', 'OTP / SMS'),
        ('payment', 'Payment Gateway'),
        ('whatsapp', 'WhatsApp Messaging'),
        ('email', 'Email (SMTP)'),
    ]
    PROVIDER_CHOICES = [
        # OTP
        ('msg91', 'MSG91 (India)'),
        ('twilio', 'Twilio'),
        ('fast2sms', 'Fast2SMS (India)'),
        ('console', 'Console (Dev)'),
        # Payment
        ('razorpay', 'Razorpay'),
        ('cashfree', 'Cashfree'),
        ('phonepe', 'PhonePe'),
        ('stripe', 'Stripe'),
        ('mock', 'Mock (Dev)'),
        # WhatsApp
        ('meta_wa', 'Meta WhatsApp Business Cloud API'),
        ('twilio_wa', 'Twilio WhatsApp'),
        ('msg91_wa', 'MSG91 WhatsApp'),
        ('manual', 'Manual (wa.me/ links only)'),
    ]
    service = models.CharField(max_length=20, choices=SERVICE_CHOICES)
    provider = models.CharField(max_length=30, choices=PROVIDER_CHOICES)

    api_key = models.CharField(max_length=500, blank=True)
    api_secret = models.CharField(max_length=500, blank=True)
    extra_config = models.JSONField(default=dict, blank=True,
        help_text='Additional config (sender_id, phone_id, template_id, etc.)')

    is_active = models.BooleanField(default=False)
    is_test_mode = models.BooleanField(default=True)
    last_tested_at = models.DateTimeField(null=True, blank=True)
    last_test_status = models.CharField(max_length=30, blank=True)
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['service', 'provider']
        unique_together = ('service', 'provider')

    def __str__(self):
        return f'{self.get_service_display()} - {self.get_provider_display()}'

    @classmethod
    def get_active(cls, service):
        """Get the currently active provider for a service."""
        return cls.objects.filter(service=service, is_active=True).first()
