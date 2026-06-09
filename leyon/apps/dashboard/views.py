"""Leyon Admin Dashboard - all views."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count, Q, Avg
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
from datetime import timedelta, date
from decimal import Decimal

from .decorators import admin_required, super_admin_required, log_activity


@admin_required
def home(request):
    """Dashboard home with KPIs and recent activity."""
    from apps.accounts.models import PlayerProfile, User
    from apps.tournaments.models import Tournament, Registration
    from apps.payments.models import Payment
    from apps.matches.models import Match

    now = timezone.now()
    last_30 = now - timedelta(days=30)
    last_60 = now - timedelta(days=60)

    # KPIs
    total_revenue = Payment.objects.filter(status='success').aggregate(
        s=Sum('amount'))['s'] or Decimal('0')
    revenue_last_30 = Payment.objects.filter(status='success', completed_at__gte=last_30).aggregate(
        s=Sum('amount'))['s'] or Decimal('0')
    revenue_prev_30 = Payment.objects.filter(
        status='success', completed_at__gte=last_60, completed_at__lt=last_30
    ).aggregate(s=Sum('amount'))['s'] or Decimal('0')
    revenue_change = 0
    if revenue_prev_30 > 0:
        revenue_change = float((revenue_last_30 - revenue_prev_30) / revenue_prev_30 * 100)

    total_players = PlayerProfile.objects.count()
    new_players_30 = PlayerProfile.objects.filter(created_at__gte=last_30).count()
    active_tournaments = Tournament.objects.filter(status__in=['upcoming', 'ongoing']).count()
    pending_registrations = Registration.objects.filter(status='pending').count()

    kpis = {
        'revenue': total_revenue,
        'revenue_30': revenue_last_30,
        'revenue_change': round(revenue_change, 1),
        'players': total_players,
        'new_players_30': new_players_30,
        'active_tournaments': active_tournaments,
        'pending_registrations': pending_registrations,
        'live_matches': Match.objects.filter(status='live').count(),
    }

    # Recent data
    recent_registrations = Registration.objects.select_related(
        'player', 'tournament').order_by('-registered_at')[:8]
    recent_payments = Payment.objects.filter(status='success').select_related(
        'player', 'tournament').order_by('-completed_at')[:8]
    upcoming_tournaments = Tournament.objects.filter(
        status='upcoming', is_approved=True).order_by('start_date')[:5]

    return render(request, 'dashboard/home.html', {
        'kpis': kpis,
        'recent_registrations': recent_registrations,
        'recent_payments': recent_payments,
        'upcoming_tournaments': upcoming_tournaments,
    })


# ── Analytics (with JSON endpoints for Chart.js) ──────────────
@admin_required
def analytics(request):
    return render(request, 'dashboard/analytics.html', {})


@admin_required
def analytics_revenue_api(request):
    """JSON for revenue line chart."""
    from apps.payments.models import Payment
    days = int(request.GET.get('days', 30))
    cutoff = timezone.now() - timedelta(days=days)
    payments = Payment.objects.filter(status='success', completed_at__gte=cutoff)

    by_day = {}
    for p in payments:
        d = p.completed_at.date().isoformat()
        by_day[d] = float(by_day.get(d, 0)) + float(p.amount)

    labels = sorted(by_day.keys())
    return JsonResponse({
        'labels': labels,
        'datasets': [{'label': 'Revenue (₹)', 'data': [by_day[l] for l in labels]}],
    })


@admin_required
def analytics_sport_api(request):
    """Sport popularity donut."""
    from apps.tournaments.models import Registration
    from apps.accounts.models import SPORTS_CHOICES
    counts = {}
    for r in Registration.objects.exclude(status='rejected').select_related('tournament'):
        sport = r.tournament.get_sport_display()
        counts[sport] = counts.get(sport, 0) + 1
    return JsonResponse({
        'labels': list(counts.keys()),
        'data': list(counts.values()),
    })


@admin_required
def analytics_player_growth_api(request):
    """Player signups by month."""
    from apps.accounts.models import PlayerProfile
    today = date.today()
    months = []
    for i in range(11, -1, -1):
        m = today.replace(day=1) - timedelta(days=i * 30)
        months.append((m.year, m.month))
    
    data = []
    labels = []
    for year, month in months:
        c = PlayerProfile.objects.filter(
            created_at__year=year, created_at__month=month
        ).count()
        labels.append(date(year, month, 1).strftime('%b %y'))
        data.append(c)
    return JsonResponse({'labels': labels, 'data': data})


@admin_required
def analytics_profit_api(request):
    """Profit/loss per tournament."""
    from apps.tournaments.models import Tournament
    from apps.payments.models import Payment
    from apps.finance.models import TournamentFinance

    tournaments = Tournament.objects.filter(status='completed')[:10]
    labels, revenue, expenses = [], [], []
    for t in tournaments:
        rev = Payment.objects.filter(tournament=t, status='success').aggregate(
            s=Sum('amount'))['s'] or 0
        fin = TournamentFinance.objects.filter(tournament=t).first()
        exp = fin.total_expenses if fin else 0
        labels.append(t.title[:25])
        revenue.append(float(rev))
        expenses.append(float(exp))
    return JsonResponse({
        'labels': labels,
        'revenue': revenue,
        'expenses': expenses,
    })


# ── Tournaments CRUD ──────────────────────────────────────
@admin_required
def tournaments_list(request):
    from apps.tournaments.models import Tournament
    status = request.GET.get('status', '')
    qs = Tournament.objects.all()
    if status:
        qs = qs.filter(status=status)
    if request.GET.get('q'):
        qs = qs.filter(title__icontains=request.GET['q'])
    return render(request, 'dashboard/tournaments/list.html', {
        'tournaments': qs[:100],
        'status_filter': status,
    })


@admin_required
def tournament_detail(request, slug):
    from apps.tournaments.models import Tournament
    t = get_object_or_404(Tournament, slug=slug)
    return render(request, 'dashboard/tournaments/detail.html', {
        'tournament': t,
        'registrations': t.registrations.select_related('player')[:50],
        'matches': t.matches.all()[:50],
    })


@admin_required
def tournament_create(request):
    from apps.tournaments.models import Tournament
    from apps.accounts.models import SPORTS_CHOICES
    if request.method == 'POST':
        try:
            from django.utils.text import slugify
            t = Tournament.objects.create(
                title=request.POST.get('title', ''),
                sport=request.POST.get('sport', 'cricket'),
                category=request.POST.get('category', 'open'),
                level=request.POST.get('level', 'local'),
                format=request.POST.get('format', 'knockout'),
                description=request.POST.get('description', ''),
                rules=request.POST.get('rules', ''),
                venue_name=request.POST.get('venue_name', ''),
                venue_address=request.POST.get('venue_address', ''),
                city=request.POST.get('city', 'Chennai'),
                state=request.POST.get('state', 'Tamil Nadu'),
                start_date=request.POST.get('start_date'),
                end_date=request.POST.get('end_date'),
                registration_start=request.POST.get('registration_start') or timezone.now(),
                registration_end=request.POST.get('registration_end') or timezone.now() + timedelta(days=14),
                max_players=int(request.POST.get('max_players') or 32),
                entry_fee=Decimal(request.POST.get('entry_fee') or '0'),
                prize_pool=Decimal(request.POST.get('prize_pool') or '0'),
                prize_distribution=request.POST.get('prize_distribution', ''),
                organizer=request.user,
                is_approved=request.POST.get('is_approved') == 'on',
                is_featured=request.POST.get('is_featured') == 'on',
            )
            if 'banner' in request.FILES:
                t.banner = request.FILES['banner']
                t.save()
            log_activity(request.user, 'created', f'Tournament: {t.title}', t, request)
            messages.success(request, f'Tournament "{t.title}" created!')
            return redirect('dashboard_tournament_detail', slug=t.slug)
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return render(request, 'dashboard/tournaments/form.html', {
        'sports': SPORTS_CHOICES, 'mode': 'create',
    })


@admin_required
def tournament_edit(request, slug):
    from apps.tournaments.models import Tournament
    from apps.accounts.models import SPORTS_CHOICES
    t = get_object_or_404(Tournament, slug=slug)
    if request.method == 'POST':
        try:
            t.title = request.POST.get('title', t.title)
            t.sport = request.POST.get('sport', t.sport)
            t.category = request.POST.get('category', t.category)
            t.level = request.POST.get('level', t.level)
            t.format = request.POST.get('format', t.format)
            t.description = request.POST.get('description', t.description)
            t.rules = request.POST.get('rules', t.rules)
            t.venue_name = request.POST.get('venue_name', t.venue_name)
            t.venue_address = request.POST.get('venue_address', t.venue_address)
            t.city = request.POST.get('city', t.city)
            t.state = request.POST.get('state', t.state)
            if request.POST.get('start_date'):
                t.start_date = request.POST.get('start_date')
            if request.POST.get('end_date'):
                t.end_date = request.POST.get('end_date')
            t.max_players = int(request.POST.get('max_players') or t.max_players)
            t.entry_fee = Decimal(request.POST.get('entry_fee') or t.entry_fee)
            t.prize_pool = Decimal(request.POST.get('prize_pool') or t.prize_pool)
            t.prize_distribution = request.POST.get('prize_distribution', t.prize_distribution)
            t.status = request.POST.get('status', t.status)
            t.is_approved = request.POST.get('is_approved') == 'on'
            t.is_featured = request.POST.get('is_featured') == 'on'
            if 'banner' in request.FILES:
                t.banner = request.FILES['banner']
            t.save()
            messages.success(request, 'Tournament updated.')
            return redirect('dashboard_tournament_detail', slug=t.slug)
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return render(request, 'dashboard/tournaments/form.html', {
        'tournament': t, 'sports': SPORTS_CHOICES, 'mode': 'edit',
    })


@admin_required
def tournament_delete(request, slug):
    from apps.tournaments.models import Tournament
    t = get_object_or_404(Tournament, slug=slug)
    if request.method == 'POST':
        title = t.title
        t.delete()
        messages.success(request, f'Tournament "{title}" deleted.')
    return redirect('dashboard_tournaments')


@admin_required
def tournament_approve(request, slug):
    from apps.tournaments.models import Tournament
    t = get_object_or_404(Tournament, slug=slug)
    t.is_approved = True
    t.save()
    messages.success(request, 'Tournament approved.')
    return redirect('dashboard_tournament_detail', slug=slug)


# ── Players ────────────────────────────────────────────────
@admin_required
def players_list(request):
    from apps.accounts.models import PlayerProfile
    qs = PlayerProfile.objects.select_related('user')
    if request.GET.get('q'):
        q = request.GET['q']
        qs = qs.filter(Q(full_name__icontains=q) | Q(player_id__icontains=q))
    return render(request, 'dashboard/players/list.html', {'players': qs[:200]})


@admin_required
def player_detail(request, player_id):
    from apps.accounts.models import PlayerProfile
    p = get_object_or_404(PlayerProfile, player_id=player_id)
    return render(request, 'dashboard/players/detail.html', {'player': p})


# ── Payments ───────────────────────────────────────────────
@admin_required
def payments_list(request):
    from apps.payments.models import Payment
    qs = Payment.objects.select_related('player', 'tournament')
    status = request.GET.get('status')
    if status:
        qs = qs.filter(status=status)
    return render(request, 'dashboard/payments/list.html', {'payments': qs[:200]})


@admin_required
def payment_retry_whatsapp(request, txn_id):
    from apps.payments.models import Payment
    from .services import send_post_payment_notifications
    p = get_object_or_404(Payment, transaction_id=txn_id)
    p.whatsapp_sent = False  # Force re-send
    p.save(update_fields=['whatsapp_sent'])
    results = send_post_payment_notifications(p)
    if results['whatsapp']:
        messages.success(request, 'WhatsApp sent successfully.')
    else:
        messages.warning(request, 'WhatsApp not sent (provider may not be configured).')
    return redirect('dashboard_payments')


# ── Registrations ──────────────────────────────────────────
@admin_required
def registrations_list(request):
    from apps.tournaments.models import Registration
    qs = Registration.objects.select_related('player', 'tournament')
    return render(request, 'dashboard/registrations.html', {'registrations': qs[:200]})


@admin_required
def registration_approve(request, reg_id):
    from apps.tournaments.models import Registration
    r = get_object_or_404(Registration, id=reg_id)
    r.status = Registration.STATUS_APPROVED
    r.save()
    messages.success(request, 'Registration approved.')
    return redirect('dashboard_registrations')


@admin_required
def registration_mark_paid(request, reg_id):
    from apps.tournaments.models import Registration
    from apps.payments.models import Payment
    r = get_object_or_404(Registration, id=reg_id)
    r.status = Registration.STATUS_PAID
    r.save()
    # Create payment record if none exists
    if not Payment.objects.filter(registration=r, status='success').exists():
        p = Payment.objects.create(
            player=r.player, tournament=r.tournament, registration=r,
            amount=r.tournament.entry_fee, method='cash',
            status='success', completed_at=timezone.now(),
        )
        # Trigger notifications
        try:
            from .services import send_post_payment_notifications
            send_post_payment_notifications(p)
        except Exception:
            pass
    messages.success(request, 'Registration marked as paid.')
    return redirect('dashboard_registrations')


# ── Live Scores ────────────────────────────────────────────
@admin_required
def live_scores(request):
    from apps.matches.models import Match
    matches = Match.objects.filter(status__in=['scheduled', 'live']).select_related(
        'tournament', 'player1', 'player2'
    )[:50]
    return render(request, 'dashboard/live/list.html', {'matches': matches})


@admin_required
def live_match_input(request, match_id):
    from apps.matches.models import Match, LiveScore
    m = get_object_or_404(Match, id=match_id)
    live, _ = LiveScore.objects.get_or_create(match=m)
    if request.method == 'POST':
        m.score_player1 = request.POST.get('score_player1', '')
        m.score_player2 = request.POST.get('score_player2', '')
        m.status = request.POST.get('status', m.status)
        m.save()
        live.commentary = request.POST.get('commentary', '')
        live.save()
        messages.success(request, 'Score updated. Public view refreshes in 5s.')
        return redirect('dashboard_live_match', match_id=match_id)
    return render(request, 'dashboard/live/input.html', {'match': m, 'live': live})


# ── Hero Media ─────────────────────────────────────────────
@admin_required
def hero_media(request):
    from .models import HeroVideo, HeroSlide
    return render(request, 'dashboard/hero/index.html', {
        'videos': HeroVideo.objects.all(),
        'slides': HeroSlide.objects.all(),
    })


@admin_required
def hero_video_edit(request):
    from .models import HeroVideo
    video, _ = HeroVideo.objects.get_or_create(page='home')
    if request.method == 'POST':
        video.video_url = request.POST.get('video_url', '')
        video.overlay_opacity = Decimal(request.POST.get('overlay_opacity') or '0.55')
        video.is_active = request.POST.get('is_active') == 'on'
        if 'video_file' in request.FILES:
            video.video_file = request.FILES['video_file']
        if 'poster_image' in request.FILES:
            video.poster_image = request.FILES['poster_image']
        video.save()
        messages.success(request, 'Hero video updated.')
        return redirect('dashboard_hero')
    return render(request, 'dashboard/hero/video_form.html', {'video': video})


@admin_required
def hero_slide_add(request):
    from .models import HeroSlide
    if request.method == 'POST':
        slide = HeroSlide.objects.create(
            page=request.POST.get('page', 'tournaments'),
            caption=request.POST.get('caption', ''),
            subcaption=request.POST.get('subcaption', ''),
            link_url=request.POST.get('link_url', ''),
            order=int(request.POST.get('order') or 0),
            is_active=True,
        )
        if 'image' in request.FILES:
            slide.image = request.FILES['image']
            slide.save()
        messages.success(request, 'Slide added.')
        return redirect('dashboard_hero')
    return render(request, 'dashboard/hero/slide_form.html')


@admin_required
def hero_slide_delete(request, slide_id):
    from .models import HeroSlide
    HeroSlide.objects.filter(id=slide_id).delete()
    messages.success(request, 'Slide deleted.')
    return redirect('dashboard_hero')


# ── Settings ───────────────────────────────────────────────
@admin_required
def settings_view(request):
    from apps.content.models import SiteSettings, THEME_PRESETS
    ss = SiteSettings.get()
    if request.method == 'POST':
        ss.active_theme = request.POST.get('active_theme', ss.active_theme)
        ss.site_name = request.POST.get('site_name', ss.site_name)
        ss.tagline = request.POST.get('tagline', ss.tagline)
        ss.contact_email = request.POST.get('contact_email', ss.contact_email)
        ss.contact_phone = request.POST.get('contact_phone', ss.contact_phone)
        ss.whatsapp_number = request.POST.get('whatsapp_number', ss.whatsapp_number)
        ss.hero_eyebrow = request.POST.get('hero_eyebrow', ss.hero_eyebrow)
        ss.hero_title_line1 = request.POST.get('hero_title_line1', ss.hero_title_line1)
        ss.hero_title_line2 = request.POST.get('hero_title_line2', ss.hero_title_line2)
        ss.hero_subtitle = request.POST.get('hero_subtitle', ss.hero_subtitle)
        ss.save()
        messages.success(request, 'Settings saved.')
        return redirect('dashboard_settings')
    return render(request, 'dashboard/settings/index.html', {
        'site': ss, 'themes': THEME_PRESETS,
    })


# ── Integrations ───────────────────────────────────────────
@admin_required
def integrations(request):
    from .models import IntegrationConfig
    configs = {
        'otp': IntegrationConfig.objects.filter(service='otp'),
        'payment': IntegrationConfig.objects.filter(service='payment'),
        'whatsapp': IntegrationConfig.objects.filter(service='whatsapp'),
    }
    return render(request, 'dashboard/settings/integrations.html', {'configs': configs})


@admin_required
def integration_save(request):
    from .models import IntegrationConfig
    if request.method == 'POST':
        service = request.POST.get('service')
        provider = request.POST.get('provider')
        if service and provider:
            cfg, _ = IntegrationConfig.objects.get_or_create(
                service=service, provider=provider)
            cfg.api_key = request.POST.get('api_key', '')
            cfg.api_secret = request.POST.get('api_secret', '')
            cfg.is_active = request.POST.get('is_active') == 'on'
            cfg.is_test_mode = request.POST.get('is_test_mode') == 'on'
            extra = {}
            for k, v in request.POST.items():
                if k.startswith('extra_') and v:
                    extra[k[6:]] = v
            cfg.extra_config = extra
            cfg.save()
            # Deactivate other providers in the same service if this one is active
            if cfg.is_active:
                IntegrationConfig.objects.filter(service=service).exclude(
                    id=cfg.id).update(is_active=False)
            messages.success(request, 'Integration saved.')
    return redirect('dashboard_integrations')


# ── Exports ────────────────────────────────────────────────
@admin_required
def exports_home(request):
    return render(request, 'dashboard/exports/index.html', {})


@admin_required
def export_payments(request, format='csv'):
    from apps.payments.models import Payment
    from .exports.handlers import export_data
    payments = Payment.objects.select_related('player', 'tournament').order_by('-initiated_at')
    rows = [{
        'Transaction ID': p.transaction_id,
        'Player': p.player.full_name if p.player else '',
        'Player ID': p.player.player_id if p.player else '',
        'Tournament': p.tournament.title if p.tournament else '',
        'Amount (INR)': float(p.amount),
        'Method': p.get_method_display(),
        'Status': p.get_status_display(),
        'Date': p.initiated_at.strftime('%Y-%m-%d %H:%M'),
        'WhatsApp Sent': 'Yes' if p.whatsapp_sent else 'No',
    } for p in payments]
    return export_data(rows, 'Leyon_Payments', format)


@admin_required
def export_players(request, format='csv'):
    from apps.accounts.models import PlayerProfile
    from .exports.handlers import export_data
    players = PlayerProfile.objects.select_related('user').order_by('-ranking_points')
    rows = [{
        'Player ID': p.player_id,
        'Name': p.full_name,
        'Email': p.user.email or '',
        'Phone': p.mobile_number,
        'City': p.city,
        'State': p.state,
        'Primary Sport': p.get_primary_sport_display() if p.primary_sport else '',
        'Experience': p.get_experience_level_display(),
        'Matches': p.total_matches,
        'Wins': p.wins,
        'Win %': p.win_percentage,
        'Ranking Points': float(p.ranking_points),
    } for p in players]
    return export_data(rows, 'Leyon_Players', format)


@admin_required
def export_tournaments(request, format='csv'):
    from apps.tournaments.models import Tournament
    from .exports.handlers import export_data
    tournaments = Tournament.objects.all().order_by('-start_date')
    rows = [{
        'Title': t.title,
        'Sport': t.get_sport_display(),
        'Level': t.get_level_display(),
        'Start': t.start_date.strftime('%Y-%m-%d'),
        'End': t.end_date.strftime('%Y-%m-%d'),
        'Venue': t.venue_name,
        'City': t.city,
        'Entry Fee (INR)': float(t.entry_fee),
        'Prize Pool (INR)': float(t.prize_pool),
        'Registered': t.registered_count,
        'Max Players': t.max_players,
        'Status': t.get_status_display(),
    } for t in tournaments]
    return export_data(rows, 'Leyon_Tournaments', format)


@admin_required
def export_registrations(request, format='csv'):
    from apps.tournaments.models import Registration
    from .exports.handlers import export_data
    regs = Registration.objects.select_related('player', 'tournament').order_by('-registered_at')
    rows = [{
        'Reg #': r.registration_number,
        'Player ID': r.player.player_id,
        'Player Name': r.player.full_name,
        'Tournament': r.tournament.title,
        'Sport': r.tournament.get_sport_display(),
        'Status': r.get_status_display(),
        'Registered': r.registered_at.strftime('%Y-%m-%d'),
    } for r in regs]
    return export_data(rows, 'Leyon_Registrations', format)
