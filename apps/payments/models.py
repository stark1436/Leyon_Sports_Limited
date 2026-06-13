"""
Leyon Sports Limited - Payment Models
"""
import secrets, string
from django.db import models
from django.utils import timezone


class Payment(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_SUCCESS = 'success'
    STATUS_FAILED = 'failed'
    STATUS_REFUNDED = 'refunded'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_SUCCESS, 'Success'),
        (STATUS_FAILED, 'Failed'),
        (STATUS_REFUNDED, 'Refunded'),
    ]

    METHOD_CHOICES = [
        ('razorpay', 'Razorpay'),
        ('upi', 'UPI'),
        ('card', 'Card'),
        ('netbanking', 'Net Banking'),
        ('wallet', 'Wallet'),
        ('cash', 'Cash'),
        ('mock', 'Mock (Dev)'),
    ]

    transaction_id = models.CharField(max_length=50, unique=True, blank=True)

    player = models.ForeignKey('accounts.PlayerProfile',
        on_delete=models.CASCADE, related_name='payments')
    tournament = models.ForeignKey('tournaments.Tournament',
        on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    registration = models.ForeignKey('tournaments.Registration',
        on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')

    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='razorpay')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)

    # Gateway data
    gateway_order_id = models.CharField(max_length=100, blank=True)
    gateway_payment_id = models.CharField(max_length=100, blank=True)
    gateway_signature = models.CharField(max_length=255, blank=True)

    # Receipt
    receipt_pdf = models.FileField(upload_to='receipts/', null=True, blank=True)

    initiated_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    notes = models.TextField(blank=True)

    # Post-payment notification tracking (idempotency)
    whatsapp_sent = models.BooleanField(default=False)
    whatsapp_sent_at = models.DateTimeField(null=True, blank=True)
    email_sent = models.BooleanField(default=False)
    email_sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-initiated_at']

    def __str__(self):
        return f'{self.transaction_id} - ₹{self.amount}'

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = self._gen_txn_id()
        super().save(*args, **kwargs)

    def _gen_txn_id(self):
        prefix = 'LSL-TXN-'
        while True:
            suffix = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(10))
            txn = f'{prefix}{suffix}'
            if not Payment.objects.filter(transaction_id=txn).exists():
                return txn

    def mark_success(self, gateway_payment_id='', signature=''):
        self.status = self.STATUS_SUCCESS
        self.gateway_payment_id = gateway_payment_id
        self.gateway_signature = signature
        self.completed_at = timezone.now()
        self.save()
        if self.registration:
            from apps.tournaments.models import Registration
            self.registration.status = Registration.STATUS_PAID
            self.registration.save()
