from django.contrib import admin
from .models import TournamentFinance


@admin.register(TournamentFinance)
class TournamentFinanceAdmin(admin.ModelAdmin):
    list_display = ('tournament', 'total_revenue_display', 'total_expenses_display',
                    'net_profit_display', 'profit_percentage_display',
                    'owner_amount_display', 'partner_amount_display')
    search_fields = ('tournament__title',)
    autocomplete_fields = ('tournament',)

    fieldsets = (
        ('Tournament', {'fields': ('tournament',)}),
        ('Expenses', {
            'fields': ('investment', 'venue_expense', 'referee_expense',
                       'equipment_expense', 'marketing_expense', 'prize_paid', 'misc_expense'),
        }),
        ('Revenue', {
            'fields': ('sponsorship_income', 'other_income'),
            'description': 'Registration income is auto-calculated from successful payments.',
        }),
        ('Profit Sharing', {
            'fields': ('owner_share_percent', 'partner_share_percent'),
        }),
        ('Notes', {'fields': ('notes',)}),
    )

    def total_revenue_display(self, obj):
        return f'₹{obj.total_revenue:,.0f}'
    total_revenue_display.short_description = 'Revenue'

    def total_expenses_display(self, obj):
        return f'₹{obj.total_expenses:,.0f}'
    total_expenses_display.short_description = 'Expenses'

    def net_profit_display(self, obj):
        return f'₹{obj.net_profit:,.0f}'
    net_profit_display.short_description = 'Profit'

    def profit_percentage_display(self, obj):
        return f'{obj.profit_percentage}%'
    profit_percentage_display.short_description = 'Profit %'

    def owner_amount_display(self, obj):
        return f'₹{obj.owner_amount:,.0f}'
    owner_amount_display.short_description = 'Owner Share'

    def partner_amount_display(self, obj):
        return f'₹{obj.partner_amount:,.0f}'
    partner_amount_display.short_description = 'Partner Share'
