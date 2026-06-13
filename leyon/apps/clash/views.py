from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import ClashChallenge, ClashInquiry
from apps.accounts.models import PlayerProfile, SPORTS_CHOICES


def clash_home(request):
    """Public Leyon Clash landing — pricing NEVER shown publicly."""
    return render(request, 'clash/home.html', {'sports': SPORTS_CHOICES})


@login_required
def clash_challenge(request, player_id):
    """Send a clash challenge to another player."""
    opponent = get_object_or_404(PlayerProfile, player_id=player_id)
    if opponent.user == request.user:
        messages.error(request, 'You cannot challenge yourself!')
        return redirect('public_player_profile', player_id=player_id)
    if not hasattr(request.user, 'player_profile'):
        messages.error(request, 'Only registered players can send challenges.')
        return redirect('public_player_profile', player_id=player_id)
    challenger = request.user.player_profile

    if request.method == 'POST':
        challenge = ClashChallenge.objects.create(
            challenger=challenger,
            opponent=opponent,
            sport=request.POST.get('sport', ''),
            message=request.POST.get('message', ''),
            preferred_date=request.POST.get('preferred_date') or None,
            preferred_venue=request.POST.get('preferred_venue', ''),
        )
        messages.success(request, f'Challenge sent to {opponent.full_name}! '
            f'Reference: {challenge.challenge_id}')
        return redirect('public_player_profile', player_id=player_id)

    return render(request, 'clash/challenge.html', {
        'opponent': opponent, 'challenger': challenger, 'sports': SPORTS_CHOICES,
    })


def clash_inquiry(request):
    if request.method == 'POST':
        ClashInquiry.objects.create(
            name=request.POST.get('name', ''),
            email=request.POST.get('email', ''),
            phone=request.POST.get('phone', ''),
            whatsapp=request.POST.get('whatsapp', ''),
            sport_interest=request.POST.get('sport_interest', ''),
            message=request.POST.get('message', ''),
        )
        messages.success(request, 'Your inquiry has been sent! Our team will contact you within 24 hours.')
        return redirect('clash_home')
    return redirect('clash_home')


@login_required
def my_clashes(request):
    profile = request.user.player_profile
    sent = ClashChallenge.objects.filter(challenger=profile)
    received = ClashChallenge.objects.filter(opponent=profile)
    return render(request, 'clash/my_clashes.html', {'sent': sent, 'received': received})


@login_required
def clash_respond(request, challenge_id):
    challenge = get_object_or_404(ClashChallenge, challenge_id=challenge_id,
        opponent=request.user.player_profile, status='pending')
    action = request.POST.get('action')
    if action == 'accept':
        challenge.status = 'accepted'
        challenge.responded_at = timezone.now()
        challenge.save()
        messages.success(request, 'Challenge accepted! Leyon team will contact both players for arrangements.')
    elif action == 'decline':
        challenge.status = 'declined'
        challenge.responded_at = timezone.now()
        challenge.save()
        messages.info(request, 'Challenge declined.')
    return redirect('my_clashes')
