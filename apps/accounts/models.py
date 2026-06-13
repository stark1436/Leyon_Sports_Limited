"""
Leyon Sports Limited - Accounts Models
User, PlayerProfile, OrganizerProfile, OTP
"""
import secrets
import string
import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


SPORTS_CHOICES = [
    ('cricket', 'Cricket'), ('football', 'Football'), ('badminton', 'Badminton'),
    ('basketball', 'Basketball'), ('volleyball', 'Volleyball'), ('tennis', 'Tennis'),
    ('table_tennis', 'Table Tennis'), ('chess', 'Chess'), ('athletics', 'Athletics'),
    ('swimming', 'Swimming'), ('kabaddi', 'Kabaddi'), ('hockey', 'Hockey'),
    ('pickleball', 'Pickleball'), ('martial_arts', 'Martial Arts'), ('boxing', 'Boxing'),
    ('archery', 'Archery'), ('skating', 'Skating'), ('cycling', 'Cycling'),
    ('running', 'Running'), ('carrom', 'Carrom'),
]

EXPERIENCE_LEVELS = [
    ('beginner', 'Beginner'),
    ('intermediate', 'Intermediate'),
    ('advanced', 'Advanced'),
    ('professional', 'Professional'),
]

GENDER_CHOICES = [
    ('male', 'Male'),
    ('female', 'Female'),
    ('other', 'Other'),
]


# ── User Manager ───────────────────────────────────────────────
class UserManager(BaseUserManager):
    def create_user(self, email=None, phone=None, password=None, **extra):
        if not email and not phone:
            raise ValueError('Email or phone is required')
        if email:
            email = self.normalize_email(email)
        user = self.model(email=email, phone=phone, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        extra.setdefault('role', 'super_admin')
        return self.create_user(email=email, password=password, **extra)


# ── User Model ─────────────────────────────────────────────────
class User(AbstractBaseUser, PermissionsMixin):
    ROLE_PLAYER = 'player'
    ROLE_ORGANIZER = 'organizer'
    ROLE_SUB_ADMIN = 'sub_admin'
    ROLE_SUPER_ADMIN = 'super_admin'

    ROLE_CHOICES = [
        (ROLE_PLAYER, 'Player'),
        (ROLE_ORGANIZER, 'Organizer'),
        (ROLE_SUB_ADMIN, 'Sub Admin'),
        (ROLE_SUPER_ADMIN, 'Super Admin'),
    ]

    email = models.EmailField(unique=True, null=True, blank=True)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_PLAYER)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    is_banned = models.BooleanField(default=False)

    # Admin permissions (for sub-admins)
    can_manage_players = models.BooleanField(default=False)
    can_manage_tournaments = models.BooleanField(default=False)
    can_manage_rankings = models.BooleanField(default=False)
    can_manage_payments = models.BooleanField(default=False)
    can_manage_academies = models.BooleanField(default=False)
    can_manage_content = models.BooleanField(default=False)
    can_view_finance = models.BooleanField(default=False)

    date_joined = models.DateTimeField(default=timezone.now)
    last_login = models.DateTimeField(null=True, blank=True)

    objects = UserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        ordering = ['-date_joined']

    def __str__(self):
        return self.email or self.phone or f'User #{self.pk}'

    @property
    def display_name(self):
        if hasattr(self, 'player_profile') and self.player_profile.full_name:
            return self.player_profile.full_name
        if hasattr(self, 'organizer_profile') and self.organizer_profile.organization_name:
            return self.organizer_profile.organization_name
        return self.email or self.phone or 'User'

    @property
    def is_player(self):
        return self.role == self.ROLE_PLAYER

    @property
    def is_organizer(self):
        return self.role == self.ROLE_ORGANIZER

    @property
    def is_admin(self):
        return self.role in [self.ROLE_SUB_ADMIN, self.ROLE_SUPER_ADMIN]

    @property
    def is_super_admin(self):
        return self.role == self.ROLE_SUPER_ADMIN


# ── Player Profile ─────────────────────────────────────────────
class PlayerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='player_profile')
    player_id = models.CharField(max_length=20, unique=True, blank=True)

    # Personal
    full_name = models.CharField(max_length=120)
    profile_photo = models.ImageField(upload_to='players/', null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)

    # Contact
    mobile_number = models.CharField(max_length=20, blank=True)
    whatsapp_number = models.CharField(max_length=20, blank=True)
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)

    # Location
    city = models.CharField(max_length=100, default='Chennai')
    state = models.CharField(max_length=100, default='Tamil Nadu')
    district = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    pincode = models.CharField(max_length=10, blank=True)

    # Sports
    primary_sport = models.CharField(max_length=30, choices=SPORTS_CHOICES, blank=True)
    sports = models.JSONField(default=list, blank=True,
        help_text='List of sport keys the player participates in')
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_LEVELS,
        default='beginner')
    academy_name = models.CharField(max_length=200, blank=True)
    coach_name = models.CharField(max_length=100, blank=True)

    # Bio
    bio = models.TextField(blank=True, max_length=1000)

    # Stats (auto-updated by ranking engine)
    total_matches = models.PositiveIntegerField(default=0)
    wins = models.PositiveIntegerField(default=0)
    losses = models.PositiveIntegerField(default=0)
    tournaments_played = models.PositiveIntegerField(default=0)
    tournaments_won = models.PositiveIntegerField(default=0)
    ranking_points = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    overall_rank = models.PositiveIntegerField(null=True, blank=True)

    # Privacy & QR
    is_public = models.BooleanField(default=True)
    profile_views = models.PositiveIntegerField(default=0)
    qr_code = models.ImageField(upload_to='qr/', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-ranking_points']

    def __str__(self):
        return f'{self.full_name} ({self.player_id})'

    def save(self, *args, **kwargs):
        if not self.player_id:
            self.player_id = self._generate_player_id()
        if self.date_of_birth and not self.age:
            today = timezone.now().date()
            self.age = today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        super().save(*args, **kwargs)
        # Auto-generate QR if missing
        if not self.qr_code:
            self.generate_qr_code()

    def _generate_player_id(self):
        prefix = 'LSL'
        while True:
            suffix = ''.join(secrets.choice(string.digits) for _ in range(6))
            pid = f'{prefix}{suffix}'
            if not PlayerProfile.objects.filter(player_id=pid).exists():
                return pid

    def generate_qr_code(self):
        try:
            url = f'/players/{self.player_id}/'
            img = qrcode.make(url)
            buf = BytesIO()
            img.save(buf, format='PNG')
            self.qr_code.save(f'{self.player_id}.png', ContentFile(buf.getvalue()), save=False)
            super().save(update_fields=['qr_code'])
        except Exception:
            pass  # Silently skip if qrcode lib not installed

    @property
    def win_percentage(self):
        if self.total_matches == 0:
            return 0
        return round((self.wins / self.total_matches) * 100, 1)


# ── Organizer Profile ──────────────────────────────────────────
class OrganizerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='organizer_profile')
    organization_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='organizers/', null=True, blank=True)

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    whatsapp_number = models.CharField(max_length=20, blank=True)

    city = models.CharField(max_length=100, default='Chennai')
    state = models.CharField(max_length=100, default='Tamil Nadu')
    address = models.TextField(blank=True)

    description = models.TextField(blank=True)
    website = models.URLField(blank=True)

    is_verified = models.BooleanField(default=False)
    tournaments_organized = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['organization_name']

    def __str__(self):
        return self.organization_name


# ── OTP ────────────────────────────────────────────────────────
class OTP(models.Model):
    PURPOSE_LOGIN = 'login'
    PURPOSE_VERIFY = 'verify'
    PURPOSE_RESET = 'reset'

    PURPOSE_CHOICES = [
        (PURPOSE_LOGIN, 'Login'),
        (PURPOSE_VERIFY, 'Verification'),
        (PURPOSE_RESET, 'Password Reset'),
    ]

    identifier = models.CharField(max_length=100,
        help_text='Email or phone the OTP was sent to')
    code = models.CharField(max_length=10)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES,
        default=PURPOSE_LOGIN)
    is_used = models.BooleanField(default=False)
    attempts = models.PositiveIntegerField(default=0)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'OTP for {self.identifier}'

    @classmethod
    def generate(cls, identifier, purpose='login', length=6, expiry_minutes=10):
        from datetime import timedelta
        code = ''.join(secrets.choice(string.digits) for _ in range(length))
        return cls.objects.create(
            identifier=identifier,
            code=code,
            purpose=purpose,
            expires_at=timezone.now() + timedelta(minutes=expiry_minutes),
        )

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    @property
    def is_valid(self):
        return not self.is_used and not self.is_expired and self.attempts < 5
