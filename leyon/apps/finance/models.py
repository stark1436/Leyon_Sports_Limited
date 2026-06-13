"""
Leyon Sports Limited - Finance Models (Admin-only)
"""
from django.db import models
from django.utils import timezone


class TournamentFinance(models.Model):
    """Per-tournament finance breakdown."""
    tournament = models.OneToOneField('tournaments.Tournament',
        on_delete=models.CASCADE, related_name='finance')

    # Expenses
    investment = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    venue_expense = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    referee_expense = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    equipment_expense = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    marketing_expense = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    prize_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    misc_expense = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Revenue
    sponsorship_income = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    other_income = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    # registration_income is auto-calculated from payments

    # Profit sharing (configurable per tournament)
    owner_share_percent = models.DecimalField(max_digits=5, decimal_places=2, default=40,
        help_text='Owner percentage of net profit')
    partner_share_percent = models.DecimalField(max_digits=5, decimal_places=2, default=60,
        help_text='Partner percentage of net profit')

    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Tournament Finance'
        verbose_name_plural = 'Tournament Finances'

    def __str__(self):
        return f'Finance: {self.tournament.title}'

    @property
    def registration_income(self):
        from apps.payments.models import Payment
        total = Payment.objects.filter(
            tournament=self.tournament,
            status=Payment.STATUS_SUCCESS
        ).aggregate(total=models.Sum('amount'))['total'] or 0
        return total

    @property
    def total_revenue(self):
        return float(self.registration_income) + float(self.sponsorship_income) + float(self.other_income)

    @property
    def total_expenses(self):
        return sum([
            float(self.investment), float(self.venue_expense),
            float(self.referee_expense), float(self.equipment_expense),
            float(self.marketing_expense), float(self.prize_paid),
            float(self.misc_expense),
        ])

    @property
    def net_profit(self):
        return self.total_revenue - self.total_expenses

    @property
    def profit_percentage(self):
        if self.total_revenue == 0:
            return 0
        return round((self.net_profit / self.total_revenue) * 100, 2)

    @property
    def owner_amount(self):
        if self.net_profit <= 0:
            return 0
        return round(self.net_profit * float(self.owner_share_percent) / 100, 2)

    @property
    def partner_amount(self):
        if self.net_profit <= 0:
            return 0
        return round(self.net_profit * float(self.partner_share_percent) / 100, 2)
