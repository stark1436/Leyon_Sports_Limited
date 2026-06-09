from django.contrib import admin
from django.utils.html import format_html
from .models import Tournament, Registration, Sponsor


class SponsorInline(admin.TabularInline):
    model = Sponsor
    extra = 1


@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ('title', 'banner_thumb', 'sport', 'level', 'status',
                    'start_date', 'registered_count_display', 'entry_fee',
                    'is_featured', 'is_approved')
    list_filter = ('status', 'sport', 'level', 'category', 'is_featured', 'is_approved')
    search_fields = ('title', 'venue_name', 'city', 'description')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('status', 'is_featured', 'is_approved')
    autocomplete_fields = ('organizer',)
    inlines = [SponsorInline]
    list_per_page = 20

    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'slug', 'sport', 'category', 'level', 'format', 'status'),
        }),
        ('Media', {
            'fields': ('banner', 'promo_video_url'),
        }),
        ('Description', {
            'fields': ('description', 'rules', 'rules_pdf'),
        }),
        ('Venue', {
            'fields': ('venue_name', 'venue_address', 'city', 'state', 'google_maps_url'),
        }),
        ('Dates', {
            'fields': ('registration_start', 'registration_end', 'start_date', 'end_date'),
        }),
        ('Participants', {
            'fields': ('max_players', 'min_players', 'min_age', 'max_age', 'gender_restriction'),
        }),
        ('Financial', {
            'fields': ('entry_fee', 'prize_pool', 'prize_distribution', 'sponsors'),
        }),
        ('Organizer', {
            'fields': ('organizer', 'organizer_name', 'organizer_contact'),
        }),
        ('Visibility', {
            'fields': ('is_featured', 'is_approved'),
        }),
    )

    def banner_thumb(self, obj):
        if obj.banner:
            return format_html('<img src="{}" style="width:64px;height:36px;object-fit:cover;border-radius:4px;" />', obj.banner.url)
        return '—'
    banner_thumb.short_description = 'Banner'

    def registered_count_display(self, obj):
        return f'{obj.registered_count}/{obj.max_players}'
    registered_count_display.short_description = 'Players'

    actions = ['mark_approved', 'mark_featured', 'mark_ongoing', 'mark_completed']

    def mark_approved(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, f'{queryset.count()} tournaments approved.')

    def mark_featured(self, request, queryset):
        queryset.update(is_featured=True)

    def mark_ongoing(self, request, queryset):
        queryset.update(status='ongoing')

    def mark_completed(self, request, queryset):
        queryset.update(status='completed')


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('registration_number', 'tournament', 'player', 'status',
                    'bib_number', 'registered_at')
    list_filter = ('status', 'tournament__sport', 'registered_at')
    search_fields = ('registration_number', 'player__full_name',
                     'player__player_id', 'tournament__title')
    autocomplete_fields = ('tournament', 'player')
    list_editable = ('status', 'bib_number')
    readonly_fields = ('registration_number', 'registered_at', 'updated_at')

    actions = ['approve', 'mark_paid', 'reject']

    def approve(self, request, queryset):
        queryset.update(status=Registration.STATUS_APPROVED)
    approve.short_description = 'Approve selected'

    def mark_paid(self, request, queryset):
        queryset.update(status=Registration.STATUS_PAID)
    mark_paid.short_description = 'Mark as paid'

    def reject(self, request, queryset):
        queryset.update(status=Registration.STATUS_REJECTED)


@admin.register(Sponsor)
class SponsorAdmin(admin.ModelAdmin):
    list_display = ('name', 'tournament', 'tier', 'order')
    list_filter = ('tier', 'tournament')
    search_fields = ('name', 'tournament__title')
