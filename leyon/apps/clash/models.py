"""
Leyon Sports Limited - Leyon Clash Models
Player-vs-Player challenge system
"""
from django.db import models
from django.utils import timezone
from apps.accounts.models import SPORTS_CHOICES


class ClashChallenge(models.Model):
    STATUS_PENDING = 'pending'         # Awaiting opponent acceptance
    STATUS_ACCEPTED = 'accepted'       # Opponent accepted, awaiting admin
    STATUS_DECLINED = 'declined'       # Opponent declined
    STATUS_ADMIN_REVIEW = 'admin_review'  # Admin reviewing logistics
    STATUS_SCHEDULED = 'scheduled'     # Venue/referee/date set
    STATUS_COMPLETED = 'completed'     # Match played
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending Opponent Response'),
        (STATUS_ACCEPTED, 'Accepted - Pending Admin Review'),
        (STATUS_DECLINED, 'Declined by Opponent'),
        (STATUS_ADMIN_REVIEW, 'Admin Reviewing'),
        (STATUS_SCHEDULED, 'Scheduled'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    challenge_id = models.CharField(max_length=20, unique=True, blank=True)

    challenger = models.ForeignKey('accounts.PlayerProfile',
        on_delete=models.CASCADE, related_name='challenges_sent')
    opponent = models.ForeignKey('accounts.PlayerProfile',
        on_delete=models.CASCADE, related_name='challenges_received')

    sport = models.CharField(max_length=30, choices=SPORTS_CHOICES)
    message = models.TextField(blank=True,
        help_text='Optional message from challenger')

    preferred_date = models.DateField(null=True, blank=True)
    preferred_venue = models.CharField(max_length=200, blank=True)

    status = models.CharField(max_length=30, choices=STATUS_CHOICES,
        default=STATUS_PENDING)

    # Admin allocation (after both players agree)
    allocated_venue = models.CharField(max_length=200, blank=True)
    allocated_court = models.CharField(max_length=50, blank=True)
    allocated_referee = models.CharField(max_length=100, blank=True)
    scheduled_at = models.DateTimeField(null=True, blank=True)
    admin_notes = models.TextField(blank=True)

    # Result
    winner = models.ForeignKey('accounts.PlayerProfile',
        on_delete=models.SET_NULL, null=True, blank=True, related_name='clashes_won')
    score = models.CharField(max_length=100, blank=True)
    match_summary = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.challenger.full_name} vs {self.opponent.full_name}'

    def save(self, *args, **kwargs):
        if not self.challenge_id:
            import secrets, string
            self.challenge_id = 'CLASH-' + ''.join(
                secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
        super().save(*args, **kwargs)


class ClashInquiry(models.Model):
    """Public inquiry for Clash pricing — pricing never shown publicly."""
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    whatsapp = models.CharField(max_length=20, blank=True)
    sport_interest = models.CharField(max_length=30, choices=SPORTS_CHOICES, blank=True)
    message = models.TextField()

    challenge = models.ForeignKey(ClashChallenge,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name='inquiries')

    is_responded = models.BooleanField(default=False)
    response_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Clash Inquiries'

    def __str__(self):
        return f'{self.name} - {self.sport_interest}'
