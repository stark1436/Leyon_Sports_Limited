"""
Leyon Sports Limited - Content Models
Theme system, site settings, CMS pages, gallery, FAQ, navigation
"""
from django.db import models
from django.utils.text import slugify


# ── Theme presets defined in code, stored in DB ────────────────────────
THEME_PRESETS = {
    'leyon_original': {
        'name': 'Leyon Original',
        'description': 'Premium Red + Charcoal Black (brand default)',
        'primary': '#E11822',
        'primary_dark': '#A30E16',
        'primary_light': '#F44952',
        'secondary': '#0D0D0D',
        'secondary_dark': '#000000',
        'accent': '#E11822',
        'text_on_primary': '#FFFFFF',
        'text_on_secondary': '#FFFFFF',
        'surface': '#FFFFFF',
        'surface_alt': '#EEEEEE',
        'surface_dark': '#0D0D0D',
        'text': '#0D0D0D',
        'text_muted': '#6B7280',
        'border': '#E5E7EB',
        'navbar_bg': '#0D0D0D',
        'navbar_text': '#FFFFFF',
        'footer_bg': '#0D0D0D',
        'gradient': 'linear-gradient(135deg, #E11822 0%, #0D0D0D 100%)',
    },
    'leyon_light': {
        'name': 'Leyon Light',
        'description': 'Premium Red + Pure White',
        'primary': '#E11822',
        'primary_dark': '#A30E16',
        'primary_light': '#F44952',
        'secondary': '#FFFFFF',
        'secondary_dark': '#EEEEEE',
        'accent': '#E11822',
        'text_on_primary': '#FFFFFF',
        'text_on_secondary': '#0D0D0D',
        'surface': '#FFFFFF',
        'surface_alt': '#F8F9FA',
        'surface_dark': '#1F2937',
        'text': '#0D0D0D',
        'text_muted': '#6B7280',
        'border': '#E5E7EB',
        'navbar_bg': '#FFFFFF',
        'navbar_text': '#0D0D0D',
        'footer_bg': '#0D0D0D',
        'gradient': 'linear-gradient(135deg, #E11822 0%, #FFFFFF 100%)',
    },
    'energy_sports': {
        'name': 'Energy Sports',
        'description': 'Vibrant Orange + Deep Blue',
        'primary': '#FF6B00',
        'primary_dark': '#CC5500',
        'primary_light': '#FF8533',
        'secondary': '#0A3D91',
        'secondary_dark': '#062866',
        'accent': '#FF6B00',
        'text_on_primary': '#FFFFFF',
        'text_on_secondary': '#FFFFFF',
        'surface': '#FFFFFF',
        'surface_alt': '#F1F5F9',
        'surface_dark': '#0A3D91',
        'text': '#0F172A',
        'text_muted': '#64748B',
        'border': '#E2E8F0',
        'navbar_bg': '#0A3D91',
        'navbar_text': '#FFFFFF',
        'footer_bg': '#062866',
        'gradient': 'linear-gradient(135deg, #FF6B00 0%, #0A3D91 100%)',
    },
    'elite_sports': {
        'name': 'Elite Sports',
        'description': 'Emerald Green + Charcoal Black',
        'primary': '#00A651',
        'primary_dark': '#008542',
        'primary_light': '#10B981',
        'secondary': '#0D0D0D',
        'secondary_dark': '#000000',
        'accent': '#00A651',
        'text_on_primary': '#FFFFFF',
        'text_on_secondary': '#FFFFFF',
        'surface': '#FFFFFF',
        'surface_alt': '#F0FDF4',
        'surface_dark': '#0D0D0D',
        'text': '#0D0D0D',
        'text_muted': '#6B7280',
        'border': '#E5E7EB',
        'navbar_bg': '#0D0D0D',
        'navbar_text': '#FFFFFF',
        'footer_bg': '#0D0D0D',
        'gradient': 'linear-gradient(135deg, #00A651 0%, #0D0D0D 100%)',
    },
}


class SiteSettings(models.Model):
    """Singleton site config — only one row exists, edited by admin."""

    THEME_CHOICES = [(k, v['name']) for k, v in THEME_PRESETS.items()]

    # ── Branding ────────────────────────────────────────
    site_name = models.CharField(max_length=100, default='Leyon Sports Limited')
    tagline = models.CharField(max_length=200, default='PLAY HARD. WE HANDLE THE REST.')
    logo = models.ImageField(upload_to='site/', null=True, blank=True,
        help_text='Primary logo (white/silver on dark)')
    logo_dark = models.ImageField(upload_to='site/', null=True, blank=True,
        help_text='Dark version logo (for light backgrounds)')
    favicon = models.ImageField(upload_to='site/', null=True, blank=True)

    # ── Theme ────────────────────────────────────────────
    active_theme = models.CharField(max_length=30, choices=THEME_CHOICES,
        default='leyon_original',
        help_text='Theme applies to entire website instantly')

    # Optional override colors (only used if set; otherwise theme defaults apply)
    custom_primary = models.CharField(max_length=7, blank=True,
        help_text='Optional: override primary color (e.g. #E11822)')
    custom_secondary = models.CharField(max_length=7, blank=True,
        help_text='Optional: override secondary color')

    # ── Hero ────────────────────────────────────────────
    hero_eyebrow = models.CharField(max_length=200,
        default='ONE SPIRIT • ONE GAME • ONE PASSION')
    hero_title_line1 = models.CharField(max_length=100, default='PLAY HARD.')
    hero_title_line2 = models.CharField(max_length=100, default='WE HANDLE THE REST.')
    hero_subtitle = models.TextField(
        default='India\'s premier multi-sport tournament management platform. '
                'Register, compete, and rise through transparent rankings.')

    # ── Contact ─────────────────────────────────────────
    contact_email = models.EmailField(default='info@leyonsports.in')
    support_email = models.EmailField(default='support@leyonsports.in')
    contact_phone = models.CharField(max_length=20, default='+91 98765 43210')
    whatsapp_number = models.CharField(max_length=20, default='+919876543210',
        help_text='Used for WhatsApp click-to-chat (with country code, no spaces)')
    address = models.TextField(default='Chennai, Tamil Nadu, India')
    google_maps_url = models.URLField(blank=True)

    # ── Social ──────────────────────────────────────────
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)

    # ── SEO ─────────────────────────────────────────────
    meta_description = models.TextField(
        default='Leyon Sports Limited - Multi-sport tournament management '
                'platform. Register for tournaments, track rankings, compete '
                'across 20+ sports.')
    meta_keywords = models.CharField(max_length=500,
        default='sports tournaments, leyon sports, chennai sports, player rankings')

    # ── Stats (editable hero stats) ─────────────────────
    stat_players_label = models.CharField(max_length=50, default='Active Players')
    stat_tournaments_label = models.CharField(max_length=50, default='Tournaments')
    stat_sports_label = models.CharField(max_length=50, default='Sports Categories')
    stat_cities_label = models.CharField(max_length=50, default='Cities')

    # ── Footer ──────────────────────────────────────────
    footer_about = models.TextField(
        default='Leyon Sports Limited is India\'s premier multi-sport '
                'tournament management platform. PLAY HARD. WE HANDLE THE REST.')
    footer_copyright = models.CharField(max_length=200,
        default='© 2025 Leyon Sports Limited. All rights reserved.')

    # ── Maintenance ─────────────────────────────────────
    maintenance_mode = models.BooleanField(default=False)
    maintenance_message = models.TextField(blank=True,
        default='We\'re upgrading the platform. Back online shortly.')

    # ── Analytics ───────────────────────────────────────
    google_analytics_id = models.CharField(max_length=50, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'

    def __str__(self):
        return f'{self.site_name} ({self.get_active_theme_display()})'

    def save(self, *args, **kwargs):
        self.pk = 1  # Singleton
        super().save(*args, **kwargs)

    @classmethod
    def get(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def get_theme(self):
        """Return resolved theme dict with custom overrides applied."""
        theme = THEME_PRESETS.get(self.active_theme, THEME_PRESETS['leyon_original']).copy()
        if self.custom_primary:
            theme['primary'] = self.custom_primary
        if self.custom_secondary:
            theme['secondary'] = self.custom_secondary
        return theme


class Page(models.Model):
    """CMS-editable static pages."""
    PAGE_TYPES = [
        ('about', 'About Us'),
        ('contact', 'Contact'),
        ('faq', 'FAQ'),
        ('privacy', 'Privacy Policy'),
        ('terms', 'Terms & Conditions'),
        ('refund', 'Refund Policy'),
        ('careers', 'Careers'),
        ('partner', 'Partner With Us'),
        ('sponsorship', 'Sponsorship'),
        ('custom', 'Custom Page'),
    ]
    slug = models.SlugField(unique=True)
    page_type = models.CharField(max_length=30, choices=PAGE_TYPES, default='custom')
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    content = models.TextField(blank=True, help_text='HTML content allowed')
    hero_image = models.ImageField(upload_to='pages/', null=True, blank=True)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    meta_description = models.CharField(max_length=300, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'title']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class FAQ(models.Model):
    CATEGORIES = [
        ('general', 'General'),
        ('registration', 'Registration'),
        ('tournaments', 'Tournaments'),
        ('payments', 'Payments'),
        ('rankings', 'Rankings'),
        ('clash', 'Leyon Clash'),
        ('academy', 'Academy & Venues'),
        ('technical', 'Technical'),
    ]
    question = models.CharField(max_length=300)
    answer = models.TextField()
    category = models.CharField(max_length=30, choices=CATEGORIES, default='general')
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    view_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['category', 'order']

    def __str__(self):
        return self.question[:80]


class GalleryItem(models.Model):
    """Photo/video gallery items."""
    MEDIA_TYPES = [('image', 'Image'), ('video', 'Video')]
    CATEGORIES = [
        ('tournaments', 'Tournament Action'),
        ('matches', 'Match Highlights'),
        ('events', 'Events & Ceremonies'),
        ('players', 'Player Portraits'),
        ('venues', 'Venues'),
        ('behind_scenes', 'Behind the Scenes'),
    ]
    title = models.CharField(max_length=200, blank=True)
    caption = models.TextField(blank=True)
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES, default='image')
    image = models.ImageField(upload_to='gallery/', null=True, blank=True)
    video_url = models.URLField(blank=True, help_text='YouTube/Vimeo URL for videos')
    thumbnail = models.ImageField(upload_to='gallery/thumbs/', null=True, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORIES, default='tournaments')
    tournament = models.ForeignKey(
        'tournaments.Tournament', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='gallery_items')
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-uploaded_at']

    def __str__(self):
        return self.title or f'Gallery #{self.pk}'


class ContactMessage(models.Model):
    """Contact form submissions."""
    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('replied', 'Replied'),
        ('resolved', 'Resolved'),
        ('spam', 'Spam'),
    ]
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    replied_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.subject}'


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-subscribed_at']

    def __str__(self):
        return self.email
