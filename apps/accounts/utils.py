"""Accounts utilities — PDF generation, email sending."""
from io import BytesIO
from django.core.files.base import ContentFile
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.conf import settings


def generate_player_receipt(profile):
    """Generate PDF registration receipt using ReportLab."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.colors import HexColor, white, black
        from reportlab.lib.units import mm
        from reportlab.pdfgen import canvas

        buf = BytesIO()
        c = canvas.Canvas(buf, pagesize=A4)
        w, h = A4

        # Header band — black with red accent
        c.setFillColor(HexColor('#0D0D0D'))
        c.rect(0, h - 80*mm, w, 80*mm, fill=1, stroke=0)
        c.setFillColor(HexColor('#E11822'))
        c.rect(0, h - 80*mm, w, 4*mm, fill=1, stroke=0)

        # Brand
        c.setFillColor(white)
        c.setFont('Helvetica-Bold', 24)
        c.drawString(20*mm, h - 30*mm, 'LEYON SPORTS LIMITED')
        c.setFillColor(HexColor('#E11822'))
        c.setFont('Helvetica-Bold', 12)
        c.drawString(20*mm, h - 38*mm, 'PLAY HARD. WE HANDLE THE REST.')
        c.setFillColor(white)
        c.setFont('Helvetica', 10)
        c.drawString(20*mm, h - 48*mm, 'Player Registration Receipt')
        c.setFont('Helvetica', 9)
        c.drawString(20*mm, h - 56*mm, 'info@leyonsports.in  |  Chennai, Tamil Nadu')

        # Body
        c.setFillColor(black)
        y = h - 100*mm

        # Player ID box
        c.setFillColor(HexColor('#E11822'))
        c.rect(20*mm, y - 16*mm, w - 40*mm, 16*mm, fill=1, stroke=0)
        c.setFillColor(white)
        c.setFont('Helvetica-Bold', 11)
        c.drawString(25*mm, y - 8*mm, 'PLAYER ID')
        c.setFont('Helvetica-Bold', 18)
        c.drawString(25*mm, y - 14*mm, profile.player_id)

        y -= 28*mm

        # Details table
        c.setFillColor(black)
        c.setFont('Helvetica-Bold', 11)
        c.drawString(20*mm, y, 'Registration Details')
        y -= 6*mm
        c.setStrokeColor(HexColor('#E5E7EB'))
        c.line(20*mm, y, w - 20*mm, y)
        y -= 6*mm

        rows = [
            ('Full Name', profile.full_name),
            ('Date of Birth', str(profile.date_of_birth) if profile.date_of_birth else '—'),
            ('Gender', profile.get_gender_display() if profile.gender else '—'),
            ('Mobile', profile.mobile_number or '—'),
            ('Email', profile.user.email or '—'),
            ('City', f'{profile.city}, {profile.state}'),
            ('Primary Sport', profile.get_primary_sport_display() if profile.primary_sport else '—'),
            ('Experience', profile.get_experience_level_display()),
            ('Academy', profile.academy_name or '—'),
        ]
        c.setFont('Helvetica', 10)
        for label, value in rows:
            c.setFillColor(HexColor('#6B7280'))
            c.drawString(20*mm, y, label + ':')
            c.setFillColor(black)
            c.drawString(70*mm, y, str(value)[:60])
            y -= 6*mm

        # Footer band
        c.setFillColor(HexColor('#0D0D0D'))
        c.rect(0, 0, w, 25*mm, fill=1, stroke=0)
        c.setFillColor(white)
        c.setFont('Helvetica', 9)
        c.drawString(20*mm, 15*mm, f'Issued: {profile.created_at.strftime("%d %b %Y, %I:%M %p")}')
        c.drawString(20*mm, 9*mm, 'This is a computer-generated receipt.')
        c.setFillColor(HexColor('#E11822'))
        c.setFont('Helvetica-Bold', 9)
        c.drawRightString(w - 20*mm, 12*mm, '© Leyon Sports Limited')

        c.showPage()
        c.save()

        buf.seek(0)
        return buf.getvalue()
    except ImportError:
        # ReportLab not installed; return None gracefully
        return None
    except Exception:
        return None


def send_registration_email(profile, pdf_bytes=None):
    """Send welcome email with PDF receipt attached."""
    if not profile.user.email:
        return False
    try:
        subject = f'Welcome to Leyon Sports — Player ID {profile.player_id}'
        html = render_to_string('emails/player_welcome.html', {'profile': profile})
        msg = EmailMessage(
            subject=subject,
            body=html,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[profile.user.email],
        )
        msg.content_subtype = 'html'
        if pdf_bytes:
            msg.attach(f'LeyonSports_{profile.player_id}_Receipt.pdf',
                       pdf_bytes, 'application/pdf')
        msg.send(fail_silently=True)
        return True
    except Exception:
        return False
