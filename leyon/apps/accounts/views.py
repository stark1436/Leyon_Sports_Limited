"""Accounts views — registration, login, profile, OTP. (Updated with role routing)"""
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone

from .models import User, PlayerProfile, OrganizerProfile, OTP, SPORTS_CHOICES


def _role_redirect(user):
    """Route users post-login based on their role."""
    if user.is_admin or user.is_organizer:
        return redirect('/dashboard/')
    if hasattr(user, 'player_profile'):
        return redirect('player_profile')
    return redirect('/')


def player_register(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        phone = request.POST.get('mobile_number', '').strip()
        password = request.POST.get('password', '')
        confirm = request.POST.get('confirm_password', '')

        if not (email or phone):
            messages.error(request, 'Email or phone is required.')
            return render(request, 'accounts/player_register.html', {'sports': SPORTS_CHOICES, 'data': request.POST})
        if password and password != confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/player_register.html', {'sports': SPORTS_CHOICES, 'data': request.POST})
        if email and User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered. Please log in.')
            return render(request, 'accounts/player_register.html', {'sports': SPORTS_CHOICES, 'data': request.POST})
        if phone and User.objects.filter(phone=phone).exists():
            messages.error(request, 'Phone already registered. Please log in.')
            return render(request, 'accounts/player_register.html', {'sports': SPORTS_CHOICES, 'data': request.POST})

        try:
            user = User.objects.create_user(
                email=email or None, phone=phone or None,
                password=password or User.objects.make_random_password(),
                role=User.ROLE_PLAYER,
            )
            profile = PlayerProfile.objects.create(
                user=user,
                full_name=request.POST.get('full_name', '').strip(),
                date_of_birth=request.POST.get('date_of_birth') or None,
                gender=request.POST.get('gender', ''),
                mobile_number=phone,
                whatsapp_number=request.POST.get('whatsapp_number', phone),
                emergency_contact_name=request.POST.get('emergency_contact_name', ''),
                emergency_contact_phone=request.POST.get('emergency_contact_phone', ''),
                city=request.POST.get('city', 'Chennai'),
                state=request.POST.get('state', 'Tamil Nadu'),
                primary_sport=request.POST.get('primary_sport', ''),
                sports=request.POST.getlist('sports'),
                experience_level=request.POST.get('experience_level', 'beginner'),
                academy_name=request.POST.get('academy_name', ''),
                bio=request.POST.get('bio', ''),
            )
            if 'profile_photo' in request.FILES:
                profile.profile_photo = request.FILES['profile_photo']
                profile.save()

            try:
                from .utils import generate_player_receipt, send_registration_email
                pdf = generate_player_receipt(profile)
                if email:
                    send_registration_email(profile, pdf)
            except Exception:
                pass

            login(request, user)
            messages.success(request, f'Welcome to Leyon Sports, {profile.full_name}! Your Player ID is {profile.player_id}.')
            return redirect('player_profile')
        except Exception as e:
            messages.error(request, f'Registration failed: {e}')

    return render(request, 'accounts/player_register.html', {'sports': SPORTS_CHOICES})


def login_view(request):
    if request.user.is_authenticated:
        return _role_redirect(request.user)

    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip().lower()
        password = request.POST.get('password', '')

        user = None
        if '@' in identifier:
            user = User.objects.filter(email=identifier).first()
        else:
            user = User.objects.filter(phone=identifier).first()

        if user and user.check_password(password):
            if user.is_banned:
                messages.error(request, 'Your account has been suspended. Contact support.')
                return render(request, 'accounts/login.html')
            login(request, user)
            messages.success(request, f'Welcome back, {user.display_name}!')
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return _role_redirect(user)
        messages.error(request, 'Invalid credentials. Please try again.')

    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def player_profile(request):
    """Player profile - redirects admins to dashboard."""
    if request.user.is_admin or request.user.is_organizer:
        return redirect('/dashboard/')
    if not hasattr(request.user, 'player_profile'):
        messages.warning(request, 'No player profile found for this account.')
        return redirect('home')

    profile = request.user.player_profile
    from apps.tournaments.models import Registration
    registrations = Registration.objects.filter(player=profile)[:10]
    return render(request, 'accounts/profile.html', {
        'profile': profile, 'registrations': registrations,
    })


@login_required
def edit_profile(request):
    if not hasattr(request.user, 'player_profile'):
        messages.warning(request, 'Only players can edit player profiles.')
        return redirect('/')
    profile = request.user.player_profile
    if request.method == 'POST':
        profile.full_name = request.POST.get('full_name', profile.full_name)
        profile.bio = request.POST.get('bio', '')
        profile.city = request.POST.get('city', profile.city)
        profile.state = request.POST.get('state', profile.state)
        profile.academy_name = request.POST.get('academy_name', '')
        profile.experience_level = request.POST.get('experience_level', profile.experience_level)
        profile.primary_sport = request.POST.get('primary_sport', profile.primary_sport)
        profile.sports = request.POST.getlist('sports')
        profile.whatsapp_number = request.POST.get('whatsapp_number', profile.whatsapp_number)
        profile.emergency_contact_name = request.POST.get('emergency_contact_name', '')
        profile.emergency_contact_phone = request.POST.get('emergency_contact_phone', '')
        if 'profile_photo' in request.FILES:
            profile.profile_photo = request.FILES['profile_photo']
        profile.save()
        messages.success(request, 'Profile updated!')
        return redirect('player_profile')
    return render(request, 'accounts/edit_profile.html', {'profile': profile, 'sports': SPORTS_CHOICES})


def public_player_profile(request, player_id):
    profile = get_object_or_404(PlayerProfile, player_id=player_id, is_public=True)
    profile.profile_views += 1
    profile.save(update_fields=['profile_views'])
    rankings = profile.sport_rankings.all().order_by('-ranking_points')
    return render(request, 'accounts/public_player.html', {'profile': profile, 'rankings': rankings})


@login_required
def my_tournaments(request):
    if not hasattr(request.user, 'player_profile'):
        return redirect('/dashboard/')
    from apps.tournaments.models import Registration
    regs = Registration.objects.filter(player=request.user.player_profile)
    return render(request, 'accounts/my_tournaments.html', {'registrations': regs})


@login_required
def my_payments(request):
    if not hasattr(request.user, 'player_profile'):
        return redirect('/dashboard/')
    from apps.payments.models import Payment
    payments = Payment.objects.filter(player=request.user.player_profile)
    return render(request, 'accounts/my_payments.html', {'payments': payments})


@login_required
def my_notifications(request):
    from apps.notifications.models import Notification
    notifs = Notification.objects.filter(recipient=request.user)[:50]
    notifs.filter(is_read=False).update(is_read=True, read_at=timezone.now())
    return render(request, 'accounts/my_notifications.html', {'notifications': notifs})
