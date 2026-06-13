"""
Notification Services — Post-payment WhatsApp + Email triggers.
Idempotent (won't send duplicates).
"""
import logging
import re
from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.utils import timezone

logger = logging.getLogger('leyon.notifications')


def sanitize_phone(phone):
    """Strip symbols and ensure country code."""
    if not phone:
        return None
    digits = re.sub(r'\D', '', str(phone))
    if not digits:
        return None
    # Auto-add India country code if 10 digits
    if len(digits) == 10:
        digits = '91' + digits
    if 10 <= len(digits) <= 15:
        return digits
    return None


def build_url(path):
    """Build absolute URL from path."""
    base = getattr(settings, 'SITE_BASE_URL', 'http://localhost:8000')
    return base.rstrip('/') + path


def send_whatsapp_via_provider(phone, message):
    """Send via active WhatsApp provider (configured in admin)."""
    try:
        from apps.dashboard.models import IntegrationConfig
        config = IntegrationConfig.get_active('whatsapp')
        if not config:
            logger.warning('No active WhatsApp provider configured')
            return False, 'no_provider'

        if config.provider == 'meta_wa':
            return _send_via_meta(phone, message, config)
        elif config.provider == 'twilio_wa':
            return _send_via_twilio_wa(phone, message, config)
        elif config.provider == 'msg91_wa':
            return _send_via_msg91_wa(phone, message, config)
        elif config.provider == 'manual':
            logger.info(f'Manual mode — WhatsApp link: https://wa.me/{phone}?text={message[:200]}')
            return True, 'manual_link'
        return False, 'unknown_provider'
    except Exception as e:
        logger.error(f'WhatsApp send error: {e}')
        return False, str(e)


def _send_via_meta(phone, message, config):
    """Meta WhatsApp Business Cloud API."""
    try:
        import requests
        phone_id = config.extra_config.get('phone_number_id', '')
        if not phone_id or not config.api_key:
            return False, 'missing_credentials'
        url = f'https://graph.facebook.com/v20.0/{phone_id}/messages'
        headers = {'Authorization': f'Bearer {config.api_key}', 'Content-Type': 'application/json'}
        payload = {
            'messaging_product': 'whatsapp',
            'to': phone,
            'type': 'text',
            'text': {'body': message},
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=10)
        if resp.status_code == 200:
            return True, 'sent'
        logger.error(f'Meta WA API error {resp.status_code}: {resp.text}')
        return False, f'http_{resp.status_code}'
    except Exception as e:
        return False, str(e)


def _send_via_twilio_wa(phone, message, config):
    try:
        from twilio.rest import Client
        client = Client(config.api_key, config.api_secret)
        from_num = config.extra_config.get('from_number', 'whatsapp:+14155238886')
        msg = client.messages.create(
            from_=from_num,
            to=f'whatsapp:+{phone}',
            body=message,
        )
        return True, msg.sid
    except Exception as e:
        return False, str(e)


def _send_via_msg91_wa(phone, message, config):
    try:
        import requests
        url = 'https://control.msg91.com/api/v5/whatsapp/whatsapp-outbound-message/'
        headers = {'authkey': config.api_key, 'Content-Type': 'application/json'}
        payload = {
            'integrated_number': config.extra_config.get('phone_number_id', ''),
            'content_type': 'text',
            'payload': {
                'to': phone,
                'type': 'text',
                'text': {'body': message},
            },
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=10)
        return resp.status_code == 200, str(resp.status_code)
    except Exception as e:
        return False, str(e)


# ═══════════════════════════════════════════════════════════════
#   POST-PAYMENT NOTIFICATIONS (Main entry point)
# ═══════════════════════════════════════════════════════════════
def send_post_payment_notifications(payment):
    """Send WhatsApp + Email after verified payment success. Idempotent."""
    from .models import Notification

    if payment.status != 'success':
        logger.warning(f'Payment {payment.transaction_id} not success, skipping notifications')
        return

    reg = payment.registration
    if not reg:
        logger.warning(f'Payment {payment.transaction_id} has no registration')
        return

    player = payment.player
    tournament = payment.tournament

    # Build context for templates
    context = {
        'player_name': player.full_name.split()[0] if player.full_name else 'Player',
        'player_full_name': player.full_name,
        'tournament_name': tournament.title if tournament else '',
        'date': tournament.start_date.strftime('%A, %d %b %Y') if tournament else '',
        'time': tournament.start_date.strftime('%I:%M %p') if tournament else '',
        'venue': tournament.venue_name or tournament.city if tournament else '',
        'registration_id': reg.registration_number,
        'amount': f'{payment.amount:,.0f}',
        'receipt_url': build_url(f'/payments/receipt/{payment.transaction_id}/'),
        'tournament_url': build_url(f'/tournaments/{tournament.slug}/') if tournament else '',
    }

    # ── 1. WhatsApp (idempotent) ──────────────────────
    if not payment.whatsapp_sent:
        phone = sanitize_phone(player.whatsapp_number or player.mobile_number)
        if phone:
            message = _render_whatsapp_template('registration_payment_success', context)
            success, info = send_whatsapp_via_provider(phone, message)
            if success:
                payment.whatsapp_sent = True
                payment.whatsapp_sent_at = timezone.now()
                payment.save(update_fields=['whatsapp_sent', 'whatsapp_sent_at'])
                logger.info(f'WhatsApp sent to {phone} for payment {payment.transaction_id}')
            else:
                logger.warning(f'WhatsApp failed for payment {payment.transaction_id}: {info}')

    # ── 2. Email (idempotent) ─────────────────────────
    if not payment.email_sent and player.user.email:
        try:
            subject = f'Payment Confirmed: {tournament.title}'
            html = render_to_string('emails/payment_success.html', {
                'context': context, 'payment': payment, 'player': player,
                'tournament': tournament, 'registration': reg,
            })
            msg = EmailMessage(
                subject=subject, body=html,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[player.user.email],
            )
            msg.content_subtype = 'html'
            msg.send(fail_silently=True)
            payment.email_sent = True
            payment.email_sent_at = timezone.now()
            payment.save(update_fields=['email_sent', 'email_sent_at'])
            logger.info(f'Email sent for payment {payment.transaction_id}')
        except Exception as e:
            logger.error(f'Email send failed: {e}')

    # ── 3. In-app notification ────────────────────────
    Notification.objects.create(
        recipient=player.user,
        type='payment_success',
        title=f'Payment Confirmed: {tournament.title if tournament else ""}',
        message=f'Your registration is confirmed. Reg ID: {reg.registration_number}. '
                f'Receipt available in My Payments.',
        link_url=f'/payments/receipt/{payment.transaction_id}/',
        sent_email=payment.email_sent,
        sent_whatsapp=payment.whatsapp_sent,
    )


def _render_whatsapp_template(slug, context):
    """Get template from DB and render with context."""
    try:
        from apps.dashboard.models import MessageTemplate
        tmpl = MessageTemplate.objects.filter(
            slug=slug, channel='whatsapp', is_active=True
        ).first()
        if tmpl:
            return tmpl.render(context)['body']
    except Exception:
        pass
    # Fallback default
    return (
        f"Hi {context.get('player_name', '')} 🏆\n\n"
        f"Your registration for *{context.get('tournament_name', '')}* is CONFIRMED!\n\n"
        f"📅 Date: {context.get('date', '')}\n"
        f"📍 Venue: {context.get('venue', '')}\n"
        f"🎫 Reg ID: {context.get('registration_id', '')}\n"
        f"💰 Paid: ₹{context.get('amount', '')}\n\n"
        f"View: {context.get('tournament_url', '')}\n\n"
        f"— Leyon Sports Limited\nPLAY HARD. WE HANDLE THE REST."
    )


# ═══════════════════════════════════════════════════════════════
#   TOURNAMENT COUNTDOWN NOTIFICATIONS
# ═══════════════════════════════════════════════════════════════
def send_tournament_countdown_notifications():
    """Called by scheduled task — sends day-by-day reminders."""
    from apps.tournaments.models import Tournament, Registration
    from .models import Notification

    today = timezone.now().date()
    upcoming = Tournament.objects.filter(
        is_approved=True, status='upcoming',
        start_date__gte=today, start_date__lte=today + timezone.timedelta(days=7)
    )

    for t in upcoming:
        days_to_go = (t.start_date - today).days
        if days_to_go < 0 or days_to_go > 7:
            continue

        # Get registered players + interested players (same sport, same city)
        from apps.accounts.models import PlayerProfile
        registered_player_ids = list(Registration.objects.filter(
            tournament=t, status__in=['paid', 'approved']).values_list('player_id', flat=True))

        target_players = PlayerProfile.objects.filter(
            id__in=registered_player_ids
        )

        # Build message based on countdown
        if days_to_go == 0:
            title = f'🏆 TOURNAMENT TODAY: {t.title}'
            message = f'Tournament starts today at {t.venue_name or t.city}. Best of luck!'
        elif days_to_go == 1:
            title = f'⚡ TOMORROW: {t.title}'
            message = f'{t.title} is tomorrow at {t.venue_name or t.city}. Get ready!'
        else:
            title = f'📅 {days_to_go} DAYS TO GO: {t.title}'
            message = f'Only {days_to_go} days until {t.title}. {t.venue_name or t.city}, {t.start_date.strftime("%d %b")}.'

        for player in target_players:
            # Skip if already notified today
            already = Notification.objects.filter(
                recipient=player.user,
                type='tournament_reminder',
                related_object_id=str(t.id),
                created_at__date=today,
            ).exists()
            if already:
                continue
            Notification.objects.create(
                recipient=player.user,
                type='tournament_reminder',
                title=title,
                message=message,
                link_url=f'/tournaments/{t.slug}/',
                related_object_id=str(t.id),
            )
