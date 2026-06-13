"""
Leyon Sports Limited - Tournament Models
"""
from django.db import models
from django.utils.text import slugify
from django.utils import timezone
from apps.accounts.models import SPORTS_CHOICES, User, PlayerProfile


TOURNAMENT_STATUS = [
    ('upcoming', 'Upcoming'),
    ('ongoing', 'Ongoing'),
    ('completed', 'Completed'),
    ('cancelled', 'Cancelled'),
]

TOURNAMENT_FORMAT = [
    ('knockout', 'Knockout'),
    ('league', 'League / Round Robin'),
    ('group_knockout', 'Group + Knockout'),
    ('swiss', 'Swiss System'),
]

TOURNAMENT_LEVEL = [
    ('local', 'Local'),
    ('district', 'District'),
    ('state', 'State'),
    ('national', 'National'),
    ('international', 'International'),
]

TOURNAMENT_CATEGORY = [
    ('open', 'Open'),
    ('men', 'Men'),
    ('women', 'Women'),
    ('boys', 'Boys'),
    ('girls', 'Girls'),
    ('mixed', 'Mixed Doubles'),
    ('youth', 'Youth (U-18)'),
    ('senior', 'Senior'),
    ('veteran', 'Veteran (35+)'),
]


class Tournament(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    sport = models.CharField(max_length=30, choices=SPORTS_CHOICES)
    category = models.CharField(max_length=20, choices=TOURNAMENT_CATEGORY, default='open')

    # Media
    banner = models.ImageField(upload_to='tournaments/banners/', null=True, blank=True)
    promo_video_url = models.URLField(blank=True)

    # Description
    description = models.TextField(blank=True)
    rules = models.TextField(blank=True, help_text='Tournament rules & regulations')
    rules_pdf = models.FileField(upload_to='tournaments/rules/', null=True, blank=True)

    # Venue
    venue_name = models.CharField(max_length=200, blank=True)
    venue_address = models.TextField(blank=True)
    city = models.CharField(max_length=100, default='Chennai')
    state = models.CharField(max_length=100, default='Tamil Nadu')
    google_maps_url = models.URLField(blank=True)

    # Format & Level
    format = models.CharField(max_length=20, choices=TOURNAMENT_FORMAT, default='knockout')
    level = models.CharField(max_length=20, choices=TOURNAMENT_LEVEL, default='local')

    # Dates
    registration_start = models.DateTimeField(default=timezone.now)
    registration_end = models.DateTimeField()
    start_date = models.DateField()
    end_date = models.DateField()

    # Participants
    max_players = models.PositiveIntegerField(default=32)
    min_players = models.PositiveIntegerField(default=4)
    min_age = models.PositiveIntegerField(null=True, blank=True)
    max_age = models.PositiveIntegerField(null=True, blank=True)
    gender_restriction = models.CharField(max_length=20, blank=True,
        choices=[('', 'No restriction'), ('male', 'Male only'), ('female', 'Female only')])

    # Financial
    entry_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    prize_pool = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    prize_distribution = models.TextField(blank=True,
        help_text='e.g. 1st: ₹50,000 | 2nd: ₹25,000 | 3rd: ₹10,000')

    # Sponsors (free text, can be enhanced later)
    sponsors = models.TextField(blank=True,
        help_text='Sponsor names/details (one per line)')
    sponsor_logos = models.JSONField(default=list, blank=True)

    # Organizer
    organizer = models.ForeignKey(User, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='organized_tournaments')
    organizer_name = models.CharField(max_length=200, default='Leyon Sports Limited')
    organizer_contact = models.CharField(max_length=100, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=TOURNAMENT_STATUS, default='upcoming')
    is_featured = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', '-start_date']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200]
            slug = base
            n = 1
            while Tournament.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                n += 1
                slug = f'{base}-{n}'
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def registered_count(self):
        return self.registrations.exclude(status='rejected').count()

    @property
    def is_registration_open(self):
        now = timezone.now()
        return (self.is_approved
                and self.status == 'upcoming'
                and self.registration_start <= now <= self.registration_end
                and self.registered_count < self.max_players)

    @property
    def spots_remaining(self):
        return max(0, self.max_players - self.registered_count)


class Registration(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_PAID = 'paid'
    STATUS_REJECTED = 'rejected'
    STATUS_WITHDRAWN = 'withdrawn'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_PAID, 'Confirmed (Paid)'),
        (STATUS_REJECTED, 'Rejected'),
        (STATUS_WITHDRAWN, 'Withdrawn'),
    ]

    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE,
        related_name='registrations')
    player = models.ForeignKey(PlayerProfile, on_delete=models.CASCADE,
        related_name='registrations')

    registration_number = models.CharField(max_length=30, unique=True, blank=True)
    bib_number = models.CharField(max_length=10, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES,
        default=STATUS_PENDING)

    # Form details
    emergency_contact = models.CharField(max_length=200, blank=True)
    remarks = models.TextField(blank=True)
    admin_notes = models.TextField(blank=True)

    # Receipt
    receipt_pdf = models.FileField(upload_to='receipts/', null=True, blank=True)

    registered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-registered_at']
        unique_together = ('tournament', 'player')

    def __str__(self):
        return f'{self.player.full_name} - {self.tournament.title}'

    def save(self, *args, **kwargs):
        if not self.registration_number:
            self.registration_number = self._generate_reg_number()
        super().save(*args, **kwargs)

    def _generate_reg_number(self):
        import secrets
        import string
        prefix = 'LSL-REG-'
        while True:
            suffix = ''.join(secrets.choice(string.digits) for _ in range(8))
            num = f'{prefix}{suffix}'
            if not Registration.objects.filter(registration_number=num).exists():
                return num


class Sponsor(models.Model):
    """Tournament sponsors."""
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE,
        related_name='sponsor_entries')
    name = models.CharField(max_length=200)
    logo = models.ImageField(upload_to='sponsors/', null=True, blank=True)
    website = models.URLField(blank=True)
    tier = models.CharField(max_length=20, default='supporter',
        choices=[('title', 'Title Sponsor'), ('main', 'Main Sponsor'),
                 ('co', 'Co-Sponsor'), ('supporter', 'Supporter')])
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'tier']

    def __str__(self):
        return f'{self.name} ({self.tournament.title})'
