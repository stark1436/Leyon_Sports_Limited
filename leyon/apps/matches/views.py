"""Public match / live score views."""
from django.shortcuts import render, get_object_or_404
from .models import Match


def live_all(request):
    """Public live scoreboard - all ongoing matches."""
    matches = Match.objects.filter(status='live').select_related(
        'tournament', 'player1', 'player2', 'live_score'
    )[:50]
    return render(request, 'public/live_all.html', {'matches': matches})


def live_detail(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    return render(request, 'public/live_match.html', {'match': match})
