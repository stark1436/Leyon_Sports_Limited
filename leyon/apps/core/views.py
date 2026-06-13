"""Core views — homepage, errors."""
from django.shortcuts import render
from django.db.models import Count, Sum
from django.utils import timezone


def home(request):
    """Homepage with hero, CTAs, featured tournaments, top rankings."""
    from apps.tournaments.models import Tournament
    from apps.accounts.models import PlayerProfile, SPORTS_CHOICES
    from apps.content.models import GalleryItem, SiteSettings

    now = timezone.now()
    featured_tournaments = Tournament.objects.filter(
        is_approved=True, status__in=['upcoming', 'ongoing']
    ).order_by('-is_featured', 'start_date')[:6]

    top_players = PlayerProfile.objects.filter(
        is_public=True, total_matches__gte=1
    ).order_by('-ranking_points')[:8]

    featured_gallery = GalleryItem.objects.filter(is_featured=True)[:8]

    # Platform stats
    stats = {
        'players': PlayerProfile.objects.count(),
        'tournaments': Tournament.objects.filter(is_approved=True).count(),
        'live_matches': Tournament.objects.filter(status='ongoing').count(),
        'sports': len(SPORTS_CHOICES),
    }

    # Hero video (from dashboard)
    try:
        from apps.dashboard.models import HeroVideo
        hero_video = HeroVideo.objects.filter(page='home', is_active=True).first()
    except Exception:
        hero_video = None

    return render(request, 'public/home.html', {
        'hero_video': hero_video,
        'featured_tournaments': featured_tournaments,
        'top_players': top_players,
        'featured_gallery': featured_gallery,
        'stats': stats,
        'sports': SPORTS_CHOICES[:20],
    })


def page_view(request, slug):
    """Generic CMS page view."""
    from apps.content.models import Page
    from django.shortcuts import get_object_or_404
    page = get_object_or_404(Page, slug=slug, is_published=True)
    return render(request, 'public/page.html', {'page': page})


def about(request):
    return page_view(request, 'about')

def contact(request):
    from apps.content.models import Page, ContactMessage
    page = Page.objects.filter(slug='contact', is_published=True).first()
    if request.method == 'POST':
        ContactMessage.objects.create(
            name=request.POST.get('name', ''),
            email=request.POST.get('email', ''),
            phone=request.POST.get('phone', ''),
            subject=request.POST.get('subject', 'Contact'),
            message=request.POST.get('message', ''),
        )
        from django.contrib import messages
        messages.success(request, 'Thank you! We\'ll get back to you within 24 hours.')
        from django.shortcuts import redirect
        return redirect('contact')
    return render(request, 'public/contact.html', {'page': page})

def faq(request):
    from apps.content.models import FAQ
    faqs_by_cat = {}
    for faq in FAQ.objects.filter(is_published=True).order_by('category', 'order'):
        faqs_by_cat.setdefault(faq.get_category_display(), []).append(faq)
    return render(request, 'public/faq.html', {'faqs_by_cat': faqs_by_cat})

def static_page(request, slug):
    """View for terms, privacy, refund, careers, partner, sponsorship."""
    from apps.content.models import Page
    from django.shortcuts import get_object_or_404
    page = Page.objects.filter(slug=slug, is_published=True).first()
    if not page:
        # Render with default content
        defaults = {
            'terms': ('Terms & Conditions', 'Please contact us for current Terms & Conditions.'),
            'privacy': ('Privacy Policy', 'Your privacy is important to us.'),
            'refund': ('Refund Policy', 'Refund policies for tournament registrations.'),
            'careers': ('Careers', 'Join the Leyon Sports team — we\'re always looking for sports enthusiasts.'),
            'partner': ('Partner With Us', 'Partner with Leyon Sports Limited to grow your sports business.'),
            'sponsorship': ('Sponsorship Opportunities', 'Sponsor our tournaments and reach thousands of athletes.'),
        }
        title, body = defaults.get(slug, (slug.title(), 'Content coming soon.'))
        from django.utils.safestring import mark_safe
        page = type('FakePage', (), {
            'title': title, 'subtitle': '', 'content': mark_safe(f'<p>{body}</p>'),
            'hero_image': None, 'meta_description': body[:200],
        })()
    return render(request, 'public/page.html', {'page': page})


# ── Error handlers ─────────────────────────────────────────────
def error_404(request, exception=None):
    return render(request, 'errors/404.html', status=404)

def error_500(request):
    return render(request, 'errors/500.html', status=500)
