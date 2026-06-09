"""
Notification services — WhatsApp + Email.
Used after successful payments to notify players.

Architecture:
- Multi-provider support via IntegrationConfig
- Idempotent — won't double-send
- Graceful fallback if provider not configured
- Templates loaded from MessageTemplate model
"""
import re
import logging
from django.utils import timezone
from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def sanitize_phone(phone):
    """Clean phone number for WhatsApp/SMS. Returns digits-only with country code."""
    if not phone:
        return None
    # Strip everything except digits
    digits = re.sub(r'\D', '', str(phone))
    if not digits:
        return None
    # If starts with 0, assume Indian number, replace with 91
    if digits.startswith('0'):
        digits = '91' + digits[1:]
    # If 10 digits, prepend India country code
    elif len(digits) == 10:
        digits = '91' + digits
    # Validate length (10-15 digits with country code)
    if len(digits) < 10 or len(digits) > 15:
        return None
    return digits


def get_message_template(slug, channel='whatsapp'):
    """Load message template from DB, with fallback defaults."""
    from apps.dashboard.models import MessageTemplate
    template = MessageTemplate.objects.filter(slug=slug, channel=channel, is_active=True).first()
    if template:
        return template
    # Return a fake template object with defaults
    return _default_template(slug, channel)


def _default_template(slug, channel):
    """Hardcoded fallback templates."""
    class FakeTemplate:
        def __init__(self, subject, body):
            self.subject = subject
            self.body = body
        def render(self, ctx):
            s, b = self.subject, self.body
            for k, v in ctx.items():
                s = s.replace('{{' + k + '}}', str(v))
                b = b.replace('{{' + k + '}}', str(v))
            return {'subject': s, 'body': b}

    defaults = {
        ('registration_payment_success', 'whatsapp'): (
            '',
            'Hi {{player_name}} 🏆\n\nYour registration for *{{tournament_name}}* is CONFIRMED!\n\n'
            '📅 Date: {{date}}\n📍 Venue: {{venue}}\n🎫 Reg ID: {{registration_id}}\n'
            '💰 Paid: ₹{{amount}}\n🧾 Receipt: {{receipt_url}}\n\n'
            'View details: {{tournament_url}}\nNeed help? Reply to this message.\n\n'
            '— Leyon Sports Limited\nPLAY HARD. WE HANDLE THE REST.'
        ),
        ('registration_payment_success', 'email'): (
            'Registration Confirmed — {{tournament_name}}',
            '<p>Hi {{player_name}},</p>'
            '<p>Your registration for <b>{{tournament_name}}</b> is confirmed!</p>'
            '<ul><li>Date: {{date}}</li><li>Venue: {{venue}}</li>'
            '<li>Reg ID: {{registration_id}}</li><li>Amount Paid: ₹{{amount}}</li></ul>'
            '<p>Your receipt is attached. <a href="{{tournament_url}}">View Tournament</a></p>'
            '<p>— Leyon Sports Limited<br><i>PLAY HARD. WE HANDLE THE REST.</i></p>'
        ),
        ('tournament_announcement', 'whatsapp'): (
            '',
            '🏆 NEW TOURNAMENT ALERT!\n\n*{{tournament_name}}*\n\n'
            '📅 {{date}}\n📍 {{venue}}\n💰 Entry: ₹{{amount}}\n\n'
            'Register now: {{tournament_url}}\n\n— Leyon Sports'
        ),
    }
    s, b = defaults.get((slug, channel), ('', '{{body}}'))
    return FakeTemplate(s, b)


# ── WhatsApp Service ───────────────────────────────────────
class WhatsAppService:
    """Multi-provider WhatsApp sender."""

    @classmethod
    def send_template(cls, phone, template_slug, context):
        """Send WhatsApp template message. Returns True if successful."""
        from apps.dashboard.models import IntegrationConfig

        clean_phone = sanitize_phone(phone)
        if not clean_phone:
            logger.warning(f'Invalid phone number: {phone}')
            return False

        template = get_message_template(template_slug, 'whatsapp')
        rendered = template.render(context)
        message_body = rendered['body']

        config = IntegrationConfig.get_active('whatsapp')
        if not config:
            logger.info(f'No active WhatsApp provider. Would send to {clean_phone}: {message_body[:80]}')
            return False

        try:
            if config.provider == 'meta_wa':
                return cls._send_meta(clean_phone, message_body, config)
            elif config.provider == 'twilio_wa':
                return cls._send_twilio(clean_phone, message_body, config)
            elif config.provider == 'msg91_wa':
                return cls._send_msg91(clean_phone, message_body, config)
            elif config.provider == 'manual':
                # Manual mode: just log the wa.me link for admin
                logger.info(f'Manual WA: https://wa.me/{clean_phone}?text={message_body}')
                return True
        except Exception as e:
            logger.error(f'WhatsApp send error ({config.provider}): {e}')
            return False
        return False

    @staticmethod
    def _send_meta(phone, body, config):
        """Send via Meta WhatsApp Business Cloud API."""
        import requests
        version = config.extra_config.get('api_version', 'v20.0')
        phone_id = config.extra_config.get('phone_number_id', '')
        if not phone_id:
            logger.error('Meta WA: phone_number_id not configured')
            return False
        url = f'https://graph.facebook.com/{version}/{phone_id}/messages'
        headers = {
            'Authorization': f'Bearer {config.api_key}',
            'Content-Type': 'application/json',
        }
        payload = {
            'messaging_product': 'whatsapp',
            'to': phone,
            'type': 'text',
            'text': {'body': body},
        }
        r = requests.post(url, json=payload, headers=headers, timeout=10)
        return r.status_code == 200

    @staticmethod
    def _send_twilio(phone, body, config):
        """Send via Twilio."""
        try:
            from twilio.rest import Client
            client = Client(config.api_key, config.api_secret)
            from_num = config.extra_config.get('from_number', 'whatsapp:+14155238886')
            client.messages.create(body=body, from_=from_num, to=f'whatsapp:+{phone}')
            return True
        except ImportError:
            logger.error('Twilio package not installed. Run: pip install twilio')
            return False

    @staticmethod
    def _send_msg91(phone, body, config):
        """Send via MSG91 WhatsApp."""
        import requests
        url = 'https://api.msg91.com/api/v5/whatsapp/whatsapp-outbound-message/'
        headers = {'authkey': config.api_key, 'Content-Type': 'application/json'}
        payload = {
            'integrated_number': config.extra_config.get('integrated_number', ''),
            'content_type': 'text',
            'payload': {
                'to_and_components': [{'to': [phone]}],
                'messaging_product': 'whatsapp',
                'type': 'text',
                'text': {'body': body},
            }
        }
        r = requests.post(url, json=payload, headers=headers, timeout=10)
        return r.status_code in (200, 202)


# ── Email Service ──────────────────────────────────────────
def send_payment_email(payment):
    """Send email with PDF receipt attached after successful payment."""
    if payment.email_sent:
        return False
    reg = payment.registration
    if not reg or not reg.player or not reg.player.user.email:
        return False

    template = get_message_template('registration_payment_success', 'email')
    context = _build_payment_context(payment)
    rendered = template.render(context)

    try:
        msg = EmailMessage(
            subject=rendered['subject'],
            body=rendered['body'],
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[reg.player.user.email],
        )
        msg.content_subtype = 'html'

        # Attach receipt PDF if exists
        if payment.receipt_pdf:
            try:
                msg.attach_file(payment.receipt_pdf.path)
            except Exception:
                pass
        else:
            # Generate one on-the-fly
            try:
                from apps.accounts.utils import generate_player_receipt
                pdf_bytes = generate_player_receipt(reg.player)
                if pdf_bytes:
                    msg.attach(f'Leyon_Receipt_{payment.transaction_id}.pdf',
                               pdf_bytes, 'application/pdf')
            except Exception:
                pass

        msg.send(fail_silently=True)
        payment.email_sent = True
        payment.email_sent_at = timezone.now()
        payment.save(update_fields=['email_sent', 'email_sent_at'])
        return True
    except Exception as e:
        logger.error(f'Email send error: {e}')
        return False


# ── Combined post-payment trigger ─────────────────────────
def send_post_payment_notifications(payment):
    """
    Master function — called after a payment is verified successful.
    Idempotent: safe to call multiple times.
    Sends both WhatsApp and Email.
    """
    if not payment or payment.status != 'success':
        return {'whatsapp': False, 'email': False}

    reg = payment.registration
    if not reg:
        return {'whatsapp': False, 'email': False}

    results = {'whatsapp': False, 'email': False}

    # ── WhatsApp ─────────────────────────────────────────
    if not payment.whatsapp_sent:
        phone = reg.player.whatsapp_number or reg.player.mobile_number
        if phone:
            context = _build_payment_context(payment)
            sent = WhatsAppService.send_template(
                phone, 'registration_payment_success', context)
            if sent:
                payment.whatsapp_sent = True
                payment.whatsapp_sent_at = timezone.now()
                payment.save(update_fields=['whatsapp_sent', 'whatsapp_sent_at'])
                results['whatsapp'] = True

    # ── Email ────────────────────────────────────────────
    if not payment.email_sent:
        results['email'] = send_payment_email(payment)

    # ── In-app notification ──────────────────────────────
    try:
        from apps.notifications.models import Notification
        Notification.objects.create(
            recipient=reg.player.user,
            type='payment_success',
            title=f'Payment confirmed for {reg.tournament.title}',
            message=f'Your registration is confirmed. Receipt: {payment.transaction_id}',
            link_url=f'/payments/receipt/{payment.transaction_id}/',
        )
    except Exception:
        pass

    return results


def _build_payment_context(payment):
    """Build template context dict from a Payment object."""
    reg = payment.registration
    tournament = reg.tournament if reg else payment.tournament
    player = reg.player if reg else payment.player
    from django.contrib.sites.shortcuts import get_current_site

    return {
        'player_name': player.full_name.split()[0] if player.full_name else 'Athlete',
        'full_name': player.full_name,
        'player_id': player.player_id,
        'tournament_name': tournament.title if tournament else '—',
        'date': tournament.start_date.strftime('%A, %d %b %Y') if tournament else '',
        'time': tournament.start_date.strftime('%I:%M %p') if tournament else '',
        'venue': (tournament.venue_name or tournament.city) if tournament else '',
        'registration_id': reg.registration_number if reg else '—',
        'amount': f'{payment.amount:,.0f}',
        'transaction_id': payment.transaction_id,
        'tournament_url': f'/tournaments/{tournament.slug}/' if tournament else '/',
        'receipt_url': f'/payments/receipt/{payment.transaction_id}/',
    }
