from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import Payment
from apps.tournaments.models import Registration


@login_required
def payment_initiate(request, registration_id):
    reg = get_object_or_404(Registration, id=registration_id, player=request.user.player_profile)
    if reg.status == Registration.STATUS_PAID:
        messages.info(request, 'Already paid.')
        return redirect('tournament_detail', slug=reg.tournament.slug)
    payment, _ = Payment.objects.get_or_create(
        player=reg.player, registration=reg, tournament=reg.tournament,
        status=Payment.STATUS_PENDING,
        defaults={'amount': reg.tournament.entry_fee, 'method': 'razorpay'},
    )
    return render(request, 'payments/initiate.html', {'payment': payment, 'tournament': reg.tournament})


@login_required
def payment_mock_confirm(request, txn_id):
    """Mock payment success for development."""
    payment = get_object_or_404(Payment, transaction_id=txn_id, player=request.user.player_profile)
    payment.mark_success('mock_' + txn_id[:8])
    
    # Trigger post-payment notifications (WhatsApp + Email + PDF receipt)
    try:
        from apps.dashboard.services import send_post_payment_notifications
        send_post_payment_notifications(payment)
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f'Notification trigger error: {e}')
    
    messages.success(request, f'Payment confirmed! Reference: {txn_id}')
    return redirect('payment_receipt', txn_id=txn_id)


@login_required
def payment_receipt(request, txn_id):
    payment = get_object_or_404(Payment, transaction_id=txn_id, player=request.user.player_profile)
    return render(request, 'payments/receipt.html', {'payment': payment})
