from django.contrib import admin
from .models import ClashChallenge, ClashInquiry


@admin.register(ClashChallenge)
class ClashChallengeAdmin(admin.ModelAdmin):
    list_display = ('challenge_id', 'challenger', 'opponent', 'sport',
                    'status', 'scheduled_at', 'winner', 'created_at')
    list_filter = ('status', 'sport')
    search_fields = ('challenge_id', 'challenger__full_name', 'opponent__full_name')
    autocomplete_fields = ('challenger', 'opponent', 'winner')
    readonly_fields = ('challenge_id', 'created_at', 'responded_at', 'completed_at')

    fieldsets = (
        ('Challenge', {'fields': ('challenge_id', 'challenger', 'opponent', 'sport', 'message')}),
        ('Player Preferences', {'fields': ('preferred_date', 'preferred_venue')}),
        ('Status', {'fields': ('status', 'created_at', 'responded_at')}),
        ('Admin Allocation', {
            'fields': ('allocated_venue', 'allocated_court', 'allocated_referee',
                       'scheduled_at', 'admin_notes'),
        }),
        ('Result', {'fields': ('winner', 'score', 'match_summary', 'completed_at')}),
    )


@admin.register(ClashInquiry)
class ClashInquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'sport_interest', 'is_responded', 'created_at')
    list_filter = ('is_responded', 'sport_interest')
    search_fields = ('name', 'email', 'phone')
    list_editable = ('is_responded',)
