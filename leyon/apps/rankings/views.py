from django.shortcuts import render
from apps.accounts.models import PlayerProfile, SPORTS_CHOICES
from .models import SportRanking


def rankings_overall(request):
    sport_filter = request.GET.get('sport', '')
    city_filter = request.GET.get('city', '')
    gender_filter = request.GET.get('gender', '')
    age_cat = request.GET.get('age', '')

    qs = PlayerProfile.objects.filter(is_public=True, total_matches__gte=1)
    if city_filter:
        qs = qs.filter(city__iexact=city_filter)
    if gender_filter:
        qs = qs.filter(gender=gender_filter)
    if age_cat == 'youth':
        qs = qs.filter(age__lt=18)
    elif age_cat == 'senior':
        qs = qs.filter(age__gte=18, age__lt=35)
    elif age_cat == 'veteran':
        qs = qs.filter(age__gte=35)

    players = qs.order_by('-ranking_points')[:100]

    if sport_filter:
        # Use sport-specific rankings
        sport_rankings = SportRanking.objects.filter(
            sport=sport_filter, matches__gte=1
        ).select_related('player').order_by('-ranking_points')[:100]
        return render(request, 'rankings/sport.html', {
            'sport_rankings': sport_rankings,
            'sport': sport_filter,
            'sports': SPORTS_CHOICES,
            'filters': {'sport': sport_filter, 'city': city_filter, 'gender': gender_filter, 'age': age_cat},
        })

    return render(request, 'rankings/overall.html', {
        'players': players,
        'sports': SPORTS_CHOICES,
        'filters': {'sport': sport_filter, 'city': city_filter, 'gender': gender_filter, 'age': age_cat},
    })
