"""
Seed the database with realistic Leyon Sports demo data.
"""
from datetime import date, timedelta, datetime
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = 'Seed Leyon Sports with demo tournaments, players, content'

    def handle(self, *args, **options):
        from apps.accounts.models import User, PlayerProfile, OrganizerProfile
        from apps.tournaments.models import Tournament
        from apps.content.models import SiteSettings, Page, FAQ, GalleryItem
        from apps.rankings.models import RankingFormula

        self.stdout.write(self.style.NOTICE('\n🦁 Seeding Leyon Sports Limited...\n'))

        # Site settings (singleton)
        ss = SiteSettings.get()
        ss.site_name = 'Leyon Sports Limited'
        ss.tagline = 'PLAY HARD. WE HANDLE THE REST.'
        ss.active_theme = 'leyon_original'
        ss.contact_email = 'info@leyonsports.in'
        ss.contact_phone = '+91 98765 43210'
        ss.whatsapp_number = '919876543210'
        ss.address = 'Chennai, Tamil Nadu, India'
        ss.save()
        self.stdout.write(self.style.SUCCESS('  ✓ Site settings configured (Leyon Original theme)'))

        # Default ranking formula
        RankingFormula.objects.get_or_create(sport='all')
        self.stdout.write(self.style.SUCCESS('  ✓ Ranking formula initialized'))

        # Superuser
        if not User.objects.filter(email='admin@leyonsports.in').exists():
            User.objects.create_superuser(
                email='admin@leyonsports.in',
                password='Admin@1234',
            )
            self.stdout.write(self.style.SUCCESS('  ✓ Superuser created: admin@leyonsports.in / Admin@1234'))
        else:
            self.stdout.write('  ⊙ Superuser already exists')

        # Sample organizer
        if not User.objects.filter(email='organizer@leyonsports.in').exists():
            org_user = User.objects.create_user(
                email='organizer@leyonsports.in', password='Organizer@1234',
                role=User.ROLE_ORGANIZER,
            )
            OrganizerProfile.objects.create(
                user=org_user, organization_name='Leyon Sports Limited',
                contact_person='Operations Team', email='organizer@leyonsports.in',
                phone='+91 98765 43210', city='Chennai',
                description='Official organizer for Leyon Sports tournaments.',
                is_verified=True,
            )
            self.stdout.write(self.style.SUCCESS('  ✓ Organizer created'))

        # Sample players
        sample_players = [
            ('arjun.kumar@example.com', 'Arjun Kumar', 'male', 24, 'cricket', 'Chennai'),
            ('priya.s@example.com', 'Priya Sundaram', 'female', 22, 'badminton', 'Chennai'),
            ('rahul.dev@example.com', 'Rahul Devarajan', 'male', 28, 'football', 'Coimbatore'),
            ('aisha.k@example.com', 'Aisha Krishnan', 'female', 19, 'tennis', 'Chennai'),
            ('vikram.r@example.com', 'Vikram Raja', 'male', 31, 'chess', 'Madurai'),
            ('sneha.m@example.com', 'Sneha Murthy', 'female', 26, 'volleyball', 'Chennai'),
            ('karthik.p@example.com', 'Karthik Pillai', 'male', 23, 'basketball', 'Chennai'),
            ('divya.n@example.com', 'Divya Nair', 'female', 25, 'table_tennis', 'Coimbatore'),
        ]
        for email, name, gender, age, sport, city in sample_players:
            if not User.objects.filter(email=email).exists():
                u = User.objects.create_user(email=email, password='Player@1234',
                    role=User.ROLE_PLAYER)
                p = PlayerProfile.objects.create(
                    user=u, full_name=name, gender=gender,
                    date_of_birth=date.today() - timedelta(days=age * 365),
                    age=age, city=city, state='Tamil Nadu', primary_sport=sport,
                    sports=[sport], experience_level='advanced',
                    mobile_number='+91 98765 ' + str(10000 + len(name)),
                    bio=f'Passionate {sport} player with {age - 18}+ years of competitive experience.',
                    total_matches=age - 18, wins=int((age - 18) * 0.65),
                    losses=int((age - 18) * 0.35),
                    ranking_points=(age - 18) * 50 + 100,
                )
        self.stdout.write(self.style.SUCCESS(f'  ✓ {len(sample_players)} sample players seeded'))

        # Sample tournaments
        organizer = User.objects.filter(role='organizer').first()
        today = date.today()
        sample_tournaments = [
            ('Cricket Premier League 2025', 'cricket', 'state', 'ongoing',
             today - timedelta(days=5), today + timedelta(days=15),
             today - timedelta(days=30), today - timedelta(days=8),
             32, 1000, 50000, 'Marina Sports Complex',
             'Annual premier cricket league featuring 32 teams competing across multiple match days.',
             '1st Place: ₹25,000\n2nd Place: ₹15,000\n3rd Place: ₹10,000'),

            ('Football Championship Cup', 'football', 'district', 'upcoming',
             today + timedelta(days=10), today + timedelta(days=20),
             today - timedelta(days=10), today + timedelta(days=7),
             16, 500, 30000, 'Nehru Stadium',
             'District-level football championship with 16 competing teams from across Tamil Nadu.',
             'Winners: ₹15,000 | Runners-up: ₹10,000 | Best Player: ₹5,000'),

            ('Badminton Smash Open', 'badminton', 'district', 'upcoming',
             today + timedelta(days=15), today + timedelta(days=18),
             today - timedelta(days=5), today + timedelta(days=12),
             64, 300, 20000, 'Chennai Badminton Academy',
             'Open singles and doubles badminton tournament with multiple categories.',
             '1st: ₹8,000 | 2nd: ₹5,000 | Plate Winner: ₹2,000'),

            ('Basketball League', 'basketball', 'local', 'upcoming',
             today + timedelta(days=30), today + timedelta(days=45),
             today, today + timedelta(days=25),
             20, 400, 25000, 'YMCA Sports Center',
             'Round-robin league format featuring 10 teams over 3 weekends.',
             'Champion: ₹12,000 | Runner-up: ₹8,000'),

            ('Volleyball Masters Cup', 'volleyball', 'state', 'upcoming',
             today + timedelta(days=20), today + timedelta(days=23),
             today - timedelta(days=2), today + timedelta(days=17),
             24, 600, 35000, 'Anna University Grounds',
             'State-level volleyball masters tournament.',
             '1st Place: ₹20,000\n2nd Place: ₹10,000'),

            ('Tennis Championship Series', 'tennis', 'district', 'upcoming',
             today + timedelta(days=25), today + timedelta(days=28),
             today + timedelta(days=2), today + timedelta(days=22),
             32, 800, 40000, 'SDAT Tennis Stadium',
             'Men\'s and Women\'s singles championship tournament.',
             'Singles Champion (M/W): ₹15,000 each'),

            ('Chess Masters Tournament', 'chess', 'state', 'completed',
             today - timedelta(days=20), today - timedelta(days=15),
             today - timedelta(days=45), today - timedelta(days=22),
             64, 200, 15000, 'Tamil Nadu Chess Association',
             'Classical chess tournament with FIDE-rated games.',
             'Champion: ₹7,000 | Top Junior: ₹3,000'),
        ]

        for (title, sport, level, status, start, end, reg_start, reg_end,
             max_p, fee, prize, venue, desc, prize_dist) in sample_tournaments:
            if not Tournament.objects.filter(title=title).exists():
                Tournament.objects.create(
                    title=title, sport=sport, level=level, status=status,
                    start_date=start, end_date=end,
                    registration_start=timezone.make_aware(datetime.combine(reg_start, datetime.min.time())),
                    registration_end=timezone.make_aware(datetime.combine(reg_end, datetime.max.time())),
                    max_players=max_p, entry_fee=fee, prize_pool=prize,
                    venue_name=venue, city='Chennai', state='Tamil Nadu',
                    description=desc, prize_distribution=prize_dist,
                    organizer=organizer, organizer_name='Leyon Sports Limited',
                    organizer_contact='+91 98765 43210',
                    is_approved=True, is_featured=True,
                )
        self.stdout.write(self.style.SUCCESS(f'  ✓ {len(sample_tournaments)} sample tournaments seeded'))

        # Static pages
        page_data = [
            ('about', 'about', 'About Leyon Sports Limited',
             'India\'s premier multi-sport tournament platform',
             '<h2>Our Mission</h2><p>Leyon Sports Limited was founded with one clear mission: '
             'to democratize competitive sports in India. We believe every athlete deserves '
             'a fair platform to compete, transparent rankings, and recognition for their hard work.</p>'
             '<h3>What We Do</h3>'
             '<p>We manage tournaments across 20+ sports, support 15+ cities, and provide a '
             'fully digital experience from registration to ranking. Our tagline says it all: '
             '<strong>PLAY HARD. WE HANDLE THE REST.</strong></p>'
             '<h3>Why Choose Us</h3>'
             '<ul><li>20+ sports covered</li><li>Transparent ranking system</li>'
             '<li>Secure online payments</li><li>Premium tournament organization</li>'
             '<li>Professional venues and referees</li></ul>'),

            ('terms', 'terms', 'Terms & Conditions',
             '',
             '<p>By using Leyon Sports Limited, you agree to these terms.</p>'
             '<h3>1. Account Registration</h3><p>You must provide accurate information.</p>'
             '<h3>2. Tournament Registration</h3><p>Entry fees are non-refundable unless cancelled by organizer.</p>'
             '<h3>3. Player Conduct</h3><p>Players must follow tournament rules and fair-play guidelines.</p>'
             '<h3>4. Liability</h3><p>Players participate at their own risk.</p>'
             '<p style="color:#6B7280;margin-top:24px;">For full terms, contact info@leyonsports.in</p>'),

            ('privacy', 'privacy', 'Privacy Policy', '',
             '<p>Your privacy is important to us at Leyon Sports Limited.</p>'
             '<h3>What We Collect</h3><p>Name, contact info, sports interests, performance data.</p>'
             '<h3>How We Use It</h3><p>For tournament management, rankings, and communication.</p>'
             '<h3>Sharing</h3><p>We never sell your data to third parties.</p>'
             '<h3>Your Rights</h3><p>You can request data export or deletion anytime.</p>'),

            ('refund', 'custom', 'Refund Policy', '',
             '<p>Refund eligibility depends on tournament status:</p>'
             '<ul><li><strong>Cancelled by organizer:</strong> Full refund within 7 days</li>'
             '<li><strong>Cancelled by player (before registration closes):</strong> 80% refund</li>'
             '<li><strong>After registration closes:</strong> No refund</li></ul>'
             '<p>Contact support@leyonsports.in for refund queries.</p>'),

            ('careers', 'custom', 'Careers at Leyon Sports', 'Join our growing team',
             '<p>We\'re building India\'s most exciting sports platform. Join us!</p>'
             '<h3>Open Positions</h3>'
             '<ul><li>Tournament Operations Manager</li><li>Sports Marketing Executive</li>'
             '<li>Mobile App Developer</li><li>Customer Support Specialist</li></ul>'
             '<p>Send your CV to careers@leyonsports.in</p>'),

            ('partner', 'custom', 'Partner With Us', 'Grow with Leyon Sports',
             '<p>Whether you\'re an academy, venue, sponsor, or sports brand — '
             'we\'d love to partner with you.</p>'
             '<h3>Why Partner?</h3>'
             '<ul><li>Access to thousands of registered athletes</li>'
             '<li>Premium tournament branding opportunities</li>'
             '<li>Co-marketing and cross-promotion</li>'
             '<li>Direct integration into our platform</li></ul>'
             '<p>Reach out: partners@leyonsports.in or use our '
             '<a href="/academies/register/">academy registration form</a>.</p>'),

            ('sponsorship', 'custom', 'Sponsorship Opportunities',
             'Get your brand in front of athletes',
             '<p>Sponsor a Leyon Sports tournament and reach thousands of engaged athletes.</p>'
             '<h3>Sponsorship Tiers</h3>'
             '<ul><li><strong>Title Sponsor:</strong> Tournament naming rights + premium branding</li>'
             '<li><strong>Main Sponsor:</strong> Co-branding + extensive visibility</li>'
             '<li><strong>Co-Sponsor:</strong> Logo placement + promotional rights</li>'
             '<li><strong>Supporter:</strong> Acknowledgment on materials</li></ul>'
             '<p>Contact sponsorship@leyonsports.in for the complete deck.</p>'),
        ]

        for slug, ptype, title, subtitle, content in page_data:
            Page.objects.update_or_create(
                slug=slug,
                defaults={
                    'page_type': ptype, 'title': title,
                    'subtitle': subtitle, 'content': content,
                    'is_published': True,
                },
            )
        self.stdout.write(self.style.SUCCESS(f'  ✓ {len(page_data)} pages created'))

        # FAQs
        faqs = [
            ('How do I register?', 'Click "Player Registration" on homepage. Fill the form and submit. '
             'You\'ll receive your Player ID and an email receipt.', 'registration'),
            ('Is registration free?', 'Yes! Creating your player profile is 100% free. '
             'You only pay entry fees for tournaments you join.', 'registration'),
            ('How do I join a tournament?', 'Browse Tournaments, click on one you like, then click '
             '"Register Now". Pay the entry fee securely and you\'re in.', 'tournaments'),
            ('What payment methods are accepted?', 'We accept UPI, debit/credit cards, net banking, '
             'and wallets via Razorpay. All transactions are encrypted.', 'payments'),
            ('How are rankings calculated?', 'Rankings use 8 weighted factors: win %, participation, '
             'matches played, historical performance, recent form, consistency, achievements, and '
             'win ratio. Tournament level (district/state/national) adds multipliers.', 'rankings'),
            ('What is Leyon Clash?', 'Our exclusive 1-on-1 challenge feature. Challenge any player '
             'on the platform. If they accept, we handle venue, referee, and arrangements.', 'clash'),
            ('How much does Leyon Clash cost?', 'Pricing varies by sport and arrangements. '
             'Use the inquiry form on the Clash page for a custom quote.', 'clash'),
            ('Can my academy partner with Leyon?', 'Absolutely! Use our Academy Registration form. '
             'We\'ll review your application within 24-48 hours.', 'academy'),
        ]
        for i, (q, a, cat) in enumerate(faqs):
            FAQ.objects.update_or_create(
                question=q,
                defaults={'answer': a, 'category': cat, 'order': i, 'is_published': True},
            )
        self.stdout.write(self.style.SUCCESS(f'  ✓ {len(faqs)} FAQs created'))

        self.stdout.write(self.style.SUCCESS('\n✅ Seed complete!\n'))
        self.stdout.write('═' * 56)
        self.stdout.write('  Admin URL:    http://localhost:8000/admin/')
        self.stdout.write('  Admin login:  admin@leyonsports.in / Admin@1234')
        self.stdout.write('  Organizer:    organizer@leyonsports.in / Organizer@1234')
        self.stdout.write('  Player:       arjun.kumar@example.com / Player@1234')
        self.stdout.write('═' * 56)
