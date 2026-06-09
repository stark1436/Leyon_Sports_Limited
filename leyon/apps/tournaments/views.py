"""Tournament views."""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Tournament, Registration
from apps.accounts.models import SPORTS_CHOICES


def tournament_list(request):
    status_filter = request.GET.get('status', 'all')
    sport_filter = request.GET.get('sport', '')
    search = request.GET.get('q', '')

    qs = Tournament.objects.filter(is_approved=True)
    if status_filter == 'ongoing':
        qs = qs.filter(status='ongoing')
    elif status_filter == 'upcoming':
        qs = qs.filter(status='upcoming')
    elif status_filter == 'completed':
        qs = qs.filter(status='completed')
    if sport_filter:
        qs = qs.filter(sport=sport_filter)
    if search:
        qs = qs.filter(title__icontains=search)

    counts = {
        'all': Tournament.objects.filter(is_approved=True).count(),
        'ongoing': Tournament.objects.filter(is_approved=True, status='ongoing').count(),
        'upcoming': Tournament.objects.filter(is_approved=True, status='upcoming').count(),
        'completed': Tournament.objects.filter(is_approved=True, status='completed').count(),
    }

    return render(request, 'tournaments/list.html', {
        'tournaments': qs,
        'sports': SPORTS_CHOICES,
        'status_filter': status_filter,
        'sport_filter': sport_filter,
        'search': search,
        'counts': counts,
    })


def tournament_detail(request, slug):
    t = get_object_or_404(Tournament, slug=slug, is_approved=True)
    registrations = t.registrations.filter(
        status__in=['approved', 'paid']
    ).select_related('player')[:50]
    matches = t.matches.all().order_by('round_number', 'match_number')
    sponsors = t.sponsor_entries.all()
    is_registered = False
    if request.user.is_authenticated and hasattr(request.user, 'player_profile'):
        is_registered = Registration.objects.filter(
            tournament=t, player=request.user.player_profile
        ).exists()
    return render(request, 'tournaments/detail.html', {
        'tournament': t,
        'registrations': registrations,
        'matches': matches,
        'sponsors': sponsors,
        'is_registered': is_registered,
    })


@login_required
def tournament_register(request, slug):
    t = get_object_or_404(Tournament, slug=slug, is_approved=True)
    if not hasattr(request.user, 'player_profile'):
        messages.error(request, 'Only players can register for tournaments.')
        return redirect('tournament_detail', slug=slug)
    profile = request.user.player_profile

    if not t.is_registration_open:
        messages.error(request, 'Registration is closed for this tournament.')
        return redirect('tournament_detail', slug=slug)

    existing = Registration.objects.filter(tournament=t, player=profile).first()
    if existing:
        messages.info(request, 'You\'re already registered for this tournament.')
        return redirect('tournament_detail', slug=slug)

    # Eligibility checks
    if t.min_age and profile.age and profile.age < t.min_age:
        messages.error(request, f'Minimum age for this tournament is {t.min_age}.')
        return redirect('tournament_detail', slug=slug)
    if t.max_age and profile.age and profile.age > t.max_age:
        messages.error(request, f'Maximum age for this tournament is {t.max_age}.')
        return redirect('tournament_detail', slug=slug)

    if request.method == 'POST':
        reg = Registration.objects.create(
            tournament=t, player=profile,
            emergency_contact=request.POST.get('emergency_contact', profile.emergency_contact_phone),
            remarks=request.POST.get('remarks', ''),
            status=Registration.STATUS_PENDING if t.entry_fee > 0 else Registration.STATUS_PAID,
        )
        if t.entry_fee == 0:
            messages.success(request, f'Registered for {t.title}! Confirmation: {reg.registration_number}')
            return redirect('tournament_detail', slug=slug)
        else:
            messages.success(request, f'Registration submitted! Proceed to payment.')
            return redirect('payment_initiate', registration_id=reg.id)

    return render(request, 'tournaments/register.html', {
        'tournament': t, 'profile': profile,
    })
