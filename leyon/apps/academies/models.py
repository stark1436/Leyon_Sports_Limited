"""
Leyon Sports Limited - Academy & Venue Models
"""
import secrets, string
from django.db import models
from django.utils.text import slugify


class Academy(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending Review'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    academy_id = models.CharField(max_length=20, unique=True, blank=True)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)

    # Owner
    owner_name = models.CharField(max_length=120)
    owner_phone = models.CharField(max_length=20)
    owner_email = models.EmailField()
    whatsapp_number = models.CharField(max_length=20, blank=True)

    # Location
    address = models.TextField()
    city = models.CharField(max_length=100, default='Chennai')
    state = models.CharField(max_length=100, default='Tamil Nadu')
    pincode = models.CharField(max_length=10, blank=True)
    google_maps_url = models.URLField(blank=True)

    # Facilities
    sports_offered = models.JSONField(default=list, blank=True,
        help_text='List of sport keys')
    facilities = models.TextField(blank=True,
        help_text='List facilities (one per line)')
    capacity = models.PositiveIntegerField(default=0,
        help_text='Maximum participants the venue can host')

    # Pricing (admin-visible only)
    pricing_details = models.TextField(blank=True,
        help_text='Internal pricing notes — not shown publicly')
    public_pricing = models.TextField(blank=True,
        help_text='Public pricing summary (optional)')

    # Media
    logo = models.ImageField(upload_to='academies/logos/', null=True, blank=True)
    banner = models.ImageField(upload_to='academies/banners/', null=True, blank=True)
    documents = models.FileField(upload_to='academies/docs/', null=True, blank=True,
        help_text='Registration documents, certifications')

    # Description
    description = models.TextField(blank=True)
    established_year = models.PositiveIntegerField(null=True, blank=True)
    website = models.URLField(blank=True)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES,
        default=STATUS_PENDING)
    admin_notes = models.TextField(blank=True)
    is_featured = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-is_featured', 'name']
        verbose_name_plural = 'Academies'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.academy_id:
            self.academy_id = self._gen_id()
        if not self.slug:
            self.slug = slugify(self.name)[:200]
        super().save(*args, **kwargs)

    def _gen_id(self):
        prefix = 'LSL-AC-'
        while True:
            suffix = ''.join(secrets.choice(string.digits) for _ in range(5))
            aid = f'{prefix}{suffix}'
            if not Academy.objects.filter(academy_id=aid).exists():
                return aid


class AcademyImage(models.Model):
    """Photos showcasing the academy/venue."""
    academy = models.ForeignKey(Academy, on_delete=models.CASCADE,
        related_name='images')
    image = models.ImageField(upload_to='academies/images/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
