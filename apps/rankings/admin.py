from django.contrib import admin
from .models import SportRanking, RankingFormula


@admin.register(SportRanking)
class SportRankingAdmin(admin.ModelAdmin):
    list_display = ('player', 'sport', 'sport_rank', 'district_rank',
                    'matches', 'wins', 'win_percentage', 'ranking_points')
    list_filter = ('sport',)
    search_fields = ('player__full_name', 'player__player_id')
    readonly_fields = ('last_updated',)


@admin.register(RankingFormula)
class RankingFormulaAdmin(admin.ModelAdmin):
    list_display = ('sport', 'min_matches_required', 'updated_at')
    fieldsets = (
        ('Sport', {'fields': ('sport', 'min_matches_required')}),
        ('Weights (must sum to ~1.0)', {
            'fields': ('win_percentage_weight', 'participation_weight',
                       'matches_played_weight', 'historical_weight',
                       'recent_form_weight', 'consistency_weight',
                       'achievement_weight', 'win_ratio_weight'),
        }),
        ('Tournament Level Multipliers', {
            'fields': ('local_multiplier', 'district_multiplier',
                       'state_multiplier', 'national_multiplier',
                       'international_multiplier'),
        }),
    )
