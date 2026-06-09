from django.contrib import admin
from .models import Notification, Campaign


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'type', 'title', 'is_read',
                    'sent_email', 'sent_whatsapp', 'created_at')
    list_filter = ('type', 'is_read', 'sent_email', 'sent_whatsapp')
    search_fields = ('recipient__email', 'title', 'message')
    autocomplete_fields = ('recipient',)
    date_hierarchy = 'created_at'


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('title', 'target_audience', 'send_email', 'send_whatsapp',
                    'send_in_app', 'scheduled_at', 'sent_at', 'recipients_count')
    list_filter = ('target_audience', 'send_email')
    search_fields = ('title', 'message')
