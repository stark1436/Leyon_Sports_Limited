from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'player', 'tournament', 'amount',
                    'method', 'status', 'initiated_at')
    list_filter = ('status', 'method', 'initiated_at')
    search_fields = ('transaction_id', 'player__full_name', 'tournament__title')
    readonly_fields = ('transaction_id', 'initiated_at', 'completed_at')
    autocomplete_fields = ('player', 'tournament', 'registration')
    list_editable = ('status',)
    date_hierarchy = 'initiated_at'

    actions = ['mark_success', 'mark_refunded']

    def mark_success(self, request, queryset):
        for p in queryset.filter(status=Payment.STATUS_PENDING):
            p.mark_success('manual_' + p.transaction_id[:8])

    def mark_refunded(self, request, queryset):
        queryset.update(status=Payment.STATUS_REFUNDED)
