"""
Leyon Sports Limited - Match Models
Live scores, fixtures, results
"""
from django.db import models
from django.utils import timezone


class Match(models.Model):
    STATUS_SCHEDULED = 'scheduled'
    STATUS_LIVE = 'live'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_SCHEDULED, 'Scheduled'),
        (STATUS_LIVE, 'Live'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    tournament = models.ForeignKey('tournaments.Tournament',
        on_delete=models.CASCADE, related_name='matches')

    round_number = models.PositiveIntegerField(default=1)
    round_name = models.CharField(max_length=50, blank=True,
        help_text='e.g. Quarterfinal, Semifinal, Final')
    match_number = models.PositiveIntegerField(default=1)

    player1 = models.ForeignKey('accounts.PlayerProfile',
        on_delete=models.SET_NULL, null=True, blank=True, related_name='matches_as_p1')
    player2 = models.ForeignKey('accounts.PlayerProfile',
        on_delete=models.SET_NULL, null=True, blank=True, related_name='matches_as_p2')

    score_player1 = models.CharField(max_length=50, blank=True,
        help_text='e.g. 21-15-21')
    score_player2 = models.CharField(max_length=50, blank=True)

    winner = models.ForeignKey('accounts.PlayerProfile',
        on_delete=models.SET_NULL, null=True, blank=True, related_name='matches_won')

    scheduled_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    venue = models.CharField(max_length=200, blank=True)
    court = models.CharField(max_length=50, blank=True)
    referee = models.CharField(max_length=100, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES,
        default=STATUS_SCHEDULED)

    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['tournament', 'round_number', 'match_number']

    def __str__(self):
        p1 = self.player1.full_name if self.player1 else 'TBD'
        p2 = self.player2.full_name if self.player2 else 'TBD'
        return f'{p1} vs {p2} ({self.tournament.title})'


class LiveScore(models.Model):
    """Real-time score tracking for live matches."""
    match = models.OneToOneField(Match, on_delete=models.CASCADE,
        related_name='live_score')
    current_set = models.PositiveIntegerField(default=1)
    score_data = models.JSONField(default=dict, blank=True,
        help_text='Flexible score storage per sport')
    commentary = models.TextField(blank=True)
    events = models.JSONField(default=list, blank=True,
        help_text='Score events timeline')
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL,
        null=True, blank=True)

    def __str__(self):
        return f'Live: {self.match}'
