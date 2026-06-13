"""
Leyon Sports Limited - Content Admin
Theme switcher + all CMS controls
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import SiteSettings, Page, FAQ, GalleryItem, ContactMessage, NewsletterSubscriber, THEME_PRESETS


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """Singleton site settings + theme switcher with live preview."""

    fieldsets = (
        ('🎨 Theme & Branding', {
            'fields': ('active_theme', 'custom_primary', 'custom_secondary',
                       'site_name', 'tagline', 'logo', 'logo_dark', 'favicon'),
            'description': format_html(
                '<div style="background:#fef3c7;border-left:4px solid #f59e0b;padding:14px 16px;border-radius:8px;margin-bottom:16px;">'
                '<strong style="color:#92400e;">🎨 Theme System:</strong> '
                '<span style="color:#78350f;">Changing the theme updates the ENTIRE website instantly for ALL users. '
                'Custom colors override the theme defaults if set.</span></div>'
            ),
        }),
        ('Hero Section (Homepage)', {
            'fields': ('hero_eyebrow', 'hero_title_line1', 'hero_title_line2', 'hero_subtitle'),
        }),
        ('Contact Information', {
            'fields': ('contact_email', 'support_email', 'contact_phone',
                       'whatsapp_number', 'address', 'google_maps_url'),
        }),
        ('Social Media', {
            'classes': ('collapse',),
            'fields': ('facebook_url', 'instagram_url', 'twitter_url',
                       'youtube_url', 'linkedin_url'),
        }),
        ('SEO', {
            'classes': ('collapse',),
            'fields': ('meta_description', 'meta_keywords', 'google_analytics_id'),
        }),
        ('Footer', {
            'classes': ('collapse',),
            'fields': ('footer_about', 'footer_copyright'),
        }),
        ('Stats Labels', {
            'classes': ('collapse',),
            'fields': ('stat_players_label', 'stat_tournaments_label',
                       'stat_sports_label', 'stat_cities_label'),
        }),
        ('Maintenance', {
            'classes': ('collapse',),
            'fields': ('maintenance_mode', 'maintenance_message'),
        }),
    )

    def has_add_permission(self, request):
        # Singleton — only allow one instance
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        # Always redirect to the singleton edit page
        obj, _ = SiteSettings.objects.get_or_create(pk=1)
        from django.shortcuts import redirect
        return redirect(reverse('admin:content_sitesettings_change', args=[obj.pk]))


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'page_type', 'is_published', 'order', 'updated_at')
    list_filter = ('page_type', 'is_published')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('is_published', 'order')


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'category', 'order', 'is_published', 'view_count')
    list_filter = ('category', 'is_published')
    search_fields = ('question', 'answer')
    list_editable = ('order', 'is_published')


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ('title_or_caption', 'media_type', 'category', 'tournament',
                    'is_featured', 'preview', 'uploaded_at')
    list_filter = ('media_type', 'category', 'is_featured', 'uploaded_at')
    search_fields = ('title', 'caption')
    list_editable = ('is_featured',)
    autocomplete_fields = ('tournament',)
    list_per_page = 30

    def title_or_caption(self, obj):
        return obj.title or obj.caption[:50] or f'#{obj.pk}'

    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width:60px;max-height:40px;border-radius:4px;" />',
                obj.image.url)
        return '—'


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('name', 'email', 'phone', 'subject', 'message', 'created_at')
    list_editable = ('status',)
    actions = ['mark_replied', 'mark_resolved', 'mark_spam']

    def mark_replied(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='replied', replied_at=timezone.now())
    mark_replied.short_description = 'Mark as replied'

    def mark_resolved(self, request, queryset):
        queryset.update(status='resolved')
    mark_resolved.short_description = 'Mark as resolved'

    def mark_spam(self, request, queryset):
        queryset.update(status='spam')
    mark_spam.short_description = 'Mark as spam'


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'is_active', 'subscribed_at')
    list_filter = ('is_active', 'subscribed_at')
    search_fields = ('email',)
