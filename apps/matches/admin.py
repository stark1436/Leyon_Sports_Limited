from django.contrib import admin
from .models import Match, LiveScore


class LiveScoreInline(admin.StackedInline):
    model = LiveScore
    extra = 0


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('tournament', 'round_name', 'player1', 'player2',
                    'score_player1', 'score_player2', 'winner', 'status', 'scheduled_at')
    list_filter = ('status', 'tournament__sport')
    search_fields = ('tournament__title', 'player1__full_name', 'player2__full_name')
    autocomplete_fields = ('tournament', 'player1', 'player2', 'winner')
    list_editable = ('score_player1', 'score_player2', 'status')
    inlines = [LiveScoreInline]
    date_hierarchy = 'scheduled_at'

    actions = ['mark_live', 'mark_completed']

    def mark_live(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='live', started_at=timezone.now())

    def mark_completed(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='completed', ended_at=timezone.now())


@admin.register(LiveScore)
class LiveScoreAdmin(admin.ModelAdmin):
    list_display = ('match', 'current_set', 'updated_at')
    search_fields = ('match__tournament__title',)
