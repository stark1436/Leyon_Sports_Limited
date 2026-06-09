"""
Leyon Sports Limited - Notification Models
"""
from django.db import models
from django.utils import timezone


class Notification(models.Model):
    TYPE_CHOICES = [
        ('tournament_new', 'New Tournament'),
        ('tournament_reminder', 'Tournament Reminder'),
        ('registration_approved', 'Registration Approved'),
        ('registration_rejected', 'Registration Rejected'),
        ('payment_success', 'Payment Success'),
        ('payment_failed', 'Payment Failed'),
        ('match_scheduled', 'Match Scheduled'),
        ('match_result', 'Match Result'),
        ('clash_invitation', 'Clash Invitation'),
        ('clash_accepted', 'Clash Accepted'),
        ('ranking_update', 'Ranking Update'),
        ('announcement', 'Announcement'),
        ('other', 'Other'),
    ]

    recipient = models.ForeignKey('accounts.User', on_delete=models.CASCADE,
        related_name='notifications')
    type = models.CharField(max_length=30, choices=TYPE_CHOICES, default='other')

    title = models.CharField(max_length=200)
    message = models.TextField()
    link_url = models.CharField(max_length=500, blank=True)

    # Delivery channels
    sent_email = models.BooleanField(default=False)
    sent_whatsapp = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)

    related_object_id = models.CharField(max_length=50, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.recipient} - {self.title}'


class Campaign(models.Model):
    """Admin-created bulk notification campaigns."""
    TARGET_CHOICES = [
        ('all_players', 'All Players'),
        ('all_organizers', 'All Organizers'),
        ('by_sport', 'By Sport'),
        ('by_city', 'By City'),
        ('by_state', 'By State'),
        ('all', 'Everyone'),
    ]

    title = models.CharField(max_length=200)
    message = models.TextField()
    target_audience = models.CharField(max_length=30, choices=TARGET_CHOICES, default='all')
    target_filter = models.CharField(max_length=100, blank=True,
        help_text='e.g. sport=cricket or city=Chennai')

    send_email = models.BooleanField(default=True)
    send_whatsapp = models.BooleanField(default=False)
    send_in_app = models.BooleanField(default=True)

    scheduled_at = models.DateTimeField(null=True, blank=True,
        help_text='Leave blank to send immediately')
    sent_at = models.DateTimeField(null=True, blank=True)
    recipients_count = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
