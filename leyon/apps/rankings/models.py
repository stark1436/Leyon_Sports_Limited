"""
Leyon Sports Limited - Ranking Models
"""
from django.db import models
from apps.accounts.models import SPORTS_CHOICES, PlayerProfile


class SportRanking(models.Model):
    """Per-sport ranking for each player."""
    player = models.ForeignKey(PlayerProfile, on_delete=models.CASCADE,
        related_name='sport_rankings')
    sport = models.CharField(max_length=30, choices=SPORTS_CHOICES)

    matches = models.PositiveIntegerField(default=0)
    wins = models.PositiveIntegerField(default=0)
    losses = models.PositiveIntegerField(default=0)
    tournaments_played = models.PositiveIntegerField(default=0)
    tournaments_won = models.PositiveIntegerField(default=0)

    # Computed scores
    win_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    consistency_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    recent_form_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    achievement_score = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    ranking_points = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    sport_rank = models.PositiveIntegerField(null=True, blank=True)
    district_rank = models.PositiveIntegerField(null=True, blank=True)

    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-ranking_points']
        unique_together = ('player', 'sport')

    def __str__(self):
        return f'{self.player.full_name} - {self.get_sport_display()}'


class RankingFormula(models.Model):
    """Admin-configurable weights for ranking calculation."""
    sport = models.CharField(max_length=30, choices=SPORTS_CHOICES + [('all', 'All Sports')],
        default='all', unique=True)

    win_percentage_weight = models.DecimalField(max_digits=4, decimal_places=2, default=0.30,
        help_text='Weight for win percentage (0-1)')
    participation_weight = models.DecimalField(max_digits=4, decimal_places=2, default=0.10)
    matches_played_weight = models.DecimalField(max_digits=4, decimal_places=2, default=0.05)
    historical_weight = models.DecimalField(max_digits=4, decimal_places=2, default=0.15)
    recent_form_weight = models.DecimalField(max_digits=4, decimal_places=2, default=0.15)
    consistency_weight = models.DecimalField(max_digits=4, decimal_places=2, default=0.10)
    achievement_weight = models.DecimalField(max_digits=4, decimal_places=2, default=0.10)
    win_ratio_weight = models.DecimalField(max_digits=4, decimal_places=2, default=0.05)

    # Level multipliers
    local_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.0)
    district_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.5)
    state_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=2.0)
    national_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=3.0)
    international_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=4.0)

    min_matches_required = models.PositiveIntegerField(default=3)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Ranking Formula'
        verbose_name_plural = 'Ranking Formulas'

    def __str__(self):
        return f'Formula: {self.get_sport_display()}'
