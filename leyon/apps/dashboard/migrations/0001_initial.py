from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name='HeroVideo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('page', models.CharField(choices=[('home', 'Homepage'), ('tournaments', 'Tournaments'), ('about', 'About')], default='home', max_length=30, unique=True)),
                ('video_file', models.FileField(blank=True, null=True, upload_to='hero/videos/', help_text='Upload MP4 (recommended max 10MB, 1080p)')),
                ('video_url', models.URLField(blank=True, help_text='OR paste YouTube/Vimeo URL (used if no file uploaded)')),
                ('poster_image', models.ImageField(blank=True, null=True, upload_to='hero/posters/', help_text='Fallback image shown while video loads / on mobile')),
                ('overlay_opacity', models.DecimalField(decimal_places=2, default=0.55, max_digits=3, help_text='Dark overlay opacity (0.0 - 1.0) for text readability')),
                ('is_active', models.BooleanField(default=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'ordering': ['page']},
        ),
        migrations.CreateModel(
            name='HeroSlide',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('page', models.CharField(choices=[('tournaments', 'Tournaments'), ('rankings', 'Rankings'), ('academies', 'Academies'), ('clash', 'Leyon Clash'), ('gallery', 'Gallery'), ('about', 'About'), ('contact', 'Contact'), ('faq', 'FAQ')], max_length=30)),
                ('image', models.ImageField(upload_to='hero/slides/')),
                ('caption', models.CharField(blank=True, max_length=200)),
                ('subcaption', models.CharField(blank=True, max_length=300)),
                ('link_url', models.CharField(blank=True, max_length=500, help_text='Optional click-through URL')),
                ('order', models.PositiveIntegerField(default=0)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'ordering': ['page', 'order']},
        ),
        migrations.CreateModel(
            name='MessageTemplate',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('slug', models.SlugField(max_length=80, unique=True)),
                ('event', models.CharField(choices=[('registration_payment_success', 'Payment Success - Registration Confirmation'), ('registration_pending_payment', 'Registration - Awaiting Payment'), ('match_scheduled', 'Match Scheduled'), ('match_reminder_1day', 'Match Reminder (1 Day Before)'), ('match_reminder_1hour', 'Match Reminder (1 Hour Before)'), ('tournament_announcement', 'New Tournament Announcement'), ('tournament_4days', 'Tournament Countdown - 4 Days'), ('tournament_3days', 'Tournament Countdown - 3 Days'), ('tournament_2days', 'Tournament Countdown - 2 Days'), ('tournament_1day', 'Tournament Countdown - 1 Day (Tomorrow)'), ('tournament_today', 'Tournament Day'), ('clash_received', 'Clash Challenge Received'), ('clash_accepted', 'Clash Challenge Accepted'), ('clash_scheduled', 'Clash Match Scheduled'), ('ranking_update', 'Ranking Position Update'), ('welcome', 'Welcome / Onboarding'), ('otp', 'OTP Code'), ('password_reset', 'Password Reset'), ('custom', 'Custom Broadcast')], default='custom', max_length=50)),
                ('channel', models.CharField(choices=[('whatsapp', 'WhatsApp'), ('email', 'Email'), ('sms', 'SMS'), ('in_app', 'In-App')], max_length=20)),
                ('subject', models.CharField(blank=True, max_length=200, help_text='Email subject (for email channel only)')),
                ('body', models.TextField(help_text='Message body. Use {{placeholder}} for dynamic content.')),
                ('is_active', models.BooleanField(default=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'ordering': ['event', 'channel']},
        ),
        migrations.CreateModel(
            name='ActivityLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('action', models.CharField(max_length=50)),
                ('object_type', models.CharField(blank=True, max_length=50)),
                ('object_id', models.CharField(blank=True, max_length=50)),
                ('description', models.CharField(max_length=300)),
                ('metadata', models.JSONField(blank=True, default=dict)),
                ('ip_address', models.GenericIPAddressField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='IntegrationConfig',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('service', models.CharField(choices=[('otp', 'OTP / SMS'), ('payment', 'Payment Gateway'), ('whatsapp', 'WhatsApp Messaging'), ('email', 'Email (SMTP)')], max_length=20)),
                ('provider', models.CharField(choices=[('msg91', 'MSG91 (India)'), ('twilio', 'Twilio'), ('fast2sms', 'Fast2SMS (India)'), ('console', 'Console (Dev)'), ('razorpay', 'Razorpay'), ('cashfree', 'Cashfree'), ('phonepe', 'PhonePe'), ('stripe', 'Stripe'), ('mock', 'Mock (Dev)'), ('meta_wa', 'Meta WhatsApp Business Cloud API'), ('twilio_wa', 'Twilio WhatsApp'), ('msg91_wa', 'MSG91 WhatsApp'), ('manual', 'Manual (wa.me/ links only)')], max_length=30)),
                ('api_key', models.CharField(blank=True, max_length=500)),
                ('api_secret', models.CharField(blank=True, max_length=500)),
                ('extra_config', models.JSONField(blank=True, default=dict)),
                ('is_active', models.BooleanField(default=False)),
                ('is_test_mode', models.BooleanField(default=True)),
                ('last_tested_at', models.DateTimeField(blank=True, null=True)),
                ('last_test_status', models.CharField(blank=True, max_length=30)),
                ('notes', models.TextField(blank=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'ordering': ['service', 'provider'], 'unique_together': {('service', 'provider')}},
        ),
    ]
