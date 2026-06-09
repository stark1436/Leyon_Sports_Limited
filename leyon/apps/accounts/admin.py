"""Accounts admin — full edit access to users, players, organizers, OTPs."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User, PlayerProfile, OrganizerProfile, OTP


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email_or_phone', 'role', 'is_verified', 'is_banned',
                    'is_staff', 'date_joined')
    list_filter = ('role', 'is_active', 'is_verified', 'is_banned', 'is_staff')
    search_fields = ('email', 'phone')
    ordering = ('-date_joined',)

    fieldsets = (
        (None, {'fields': ('email', 'phone', 'password')}),
        ('Role & Status', {
            'fields': ('role', 'is_active', 'is_verified', 'is_banned'),
        }),
        ('Admin Permissions (Sub-admins)', {
            'classes': ('collapse',),
            'fields': ('can_manage_players', 'can_manage_tournaments', 'can_manage_rankings',
                       'can_manage_payments', 'can_manage_academies', 'can_manage_content',
                       'can_view_finance'),
        }),
        ('Permissions', {
            'classes': ('collapse',),
            'fields': ('is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'phone', 'password1', 'password2', 'role'),
        }),
    )
    readonly_fields = ('last_login', 'date_joined')

    def email_or_phone(self, obj):
        return obj.email or obj.phone
    email_or_phone.short_description = 'Identifier'


@admin.register(PlayerProfile)
class PlayerProfileAdmin(admin.ModelAdmin):
    list_display = ('player_id', 'full_name', 'photo_thumb', 'primary_sport',
                    'city', 'total_matches', 'wins', 'ranking_points', 'overall_rank')
    list_filter = ('primary_sport', 'experience_level', 'gender', 'city', 'state', 'is_public')
    search_fields = ('player_id', 'full_name', 'user__email', 'user__phone',
                     'mobile_number', 'academy_name')
    readonly_fields = ('player_id', 'created_at', 'updated_at', 'qr_code_preview',
                       'profile_views', 'win_percentage_display')
    autocomplete_fields = ('user',)
    list_per_page = 25

    fieldsets = (
        ('Identification', {
            'fields': ('user', 'player_id', 'qr_code', 'qr_code_preview'),
        }),
        ('Personal Information', {
            'fields': ('full_name', 'profile_photo', 'date_of_birth', 'age',
                       'gender', 'bio'),
        }),
        ('Contact', {
            'fields': ('mobile_number', 'whatsapp_number',
                       'emergency_contact_name', 'emergency_contact_phone'),
        }),
        ('Location', {
            'fields': ('city', 'state', 'district', 'address', 'pincode'),
        }),
        ('Sports', {
            'fields': ('primary_sport', 'sports', 'experience_level',
                       'academy_name', 'coach_name'),
        }),
        ('Stats (auto-updated)', {
            'fields': ('total_matches', 'wins', 'losses', 'tournaments_played',
                       'tournaments_won', 'ranking_points', 'overall_rank',
                       'win_percentage_display'),
        }),
        ('Privacy', {
            'fields': ('is_public', 'profile_views'),
        }),
        ('Timestamps', {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at'),
        }),
    )

    def photo_thumb(self, obj):
        if obj.profile_photo:
            return format_html(
                '<img src="{}" style="width:32px;height:32px;border-radius:50%;object-fit:cover;" />',
                obj.profile_photo.url)
        return '—'
    photo_thumb.short_description = 'Photo'

    def qr_code_preview(self, obj):
        if obj.qr_code:
            return format_html('<img src="{}" style="width:120px;height:120px;" />', obj.qr_code.url)
        return 'QR will be auto-generated on save.'
    qr_code_preview.short_description = 'QR Preview'

    def win_percentage_display(self, obj):
        return f'{obj.win_percentage}%'
    win_percentage_display.short_description = 'Win %'

    actions = ['recalculate_stats', 'mark_public', 'mark_private']

    def recalculate_stats(self, request, queryset):
        for p in queryset:
            p.save()
        self.message_user(request, f'{queryset.count()} player stats recalculated.')
    recalculate_stats.short_description = 'Recalculate stats'

    def mark_public(self, request, queryset):
        queryset.update(is_public=True)

    def mark_private(self, request, queryset):
        queryset.update(is_public=False)


@admin.register(OrganizerProfile)
class OrganizerProfileAdmin(admin.ModelAdmin):
    list_display = ('organization_name', 'contact_person', 'city',
                    'tournaments_organized', 'is_verified', 'created_at')
    list_filter = ('is_verified', 'city', 'state')
    search_fields = ('organization_name', 'contact_person', 'user__email')
    list_editable = ('is_verified',)


@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    list_display = ('identifier', 'code_masked', 'purpose', 'is_used',
                    'attempts', 'expires_at', 'created_at')
    list_filter = ('purpose', 'is_used')
    search_fields = ('identifier',)
    readonly_fields = ('code', 'identifier', 'purpose', 'expires_at', 'created_at')

    def code_masked(self, obj):
        return obj.code if obj.is_used else '****'
