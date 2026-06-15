# apps/bidding/models.py
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

class Bid(models.Model):
    """
    A bid placed by a provider on a customer's job
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending - Waiting for customer response'),
        ('accepted', 'Accepted - Provider hired for the job'),
        ('rejected', 'Rejected - Customer declined this bid'),
        ('withdrawn', 'Withdrawn - Provider cancelled their bid'),
        ('expired', 'Expired - Job was closed or taken'),
    ]
    
    # Core relationships
    job = models.ForeignKey(
        'jobs.Job',
        on_delete=models.CASCADE,
        related_name='bids',
        help_text="The job being bid on"
    )
    
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bids_made',
        limit_choices_to={'is_provider': True},
        help_text="Provider placing the bid"
    )
    
    # Bid details
    amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text="Proposed price for the job"
    )
    
    delivery_time_days = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(90)],
        help_text="Estimated completion time in days"
    )
    
    proposal = models.TextField(
        help_text="Detailed proposal explaining how you'll complete the job"
    )
    
    # Optional: Additional files
    attachment = models.FileField(
        upload_to='bids/attachments/',
        null=True,
        blank=True,
        help_text="Optional: Portfolio, quote, or relevant document"
    )
    
    # Status tracking
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # Provider promises/guarantees
    includes_materials = models.BooleanField(
        default=False,
        help_text="Does this price include materials?"
    )
    
    includes_travel = models.BooleanField(
        default=False,
        help_text="Does this price include travel costs?"
    )
    
    warranty_months = models.PositiveIntegerField(
        default=0,
        help_text="Warranty period in months (0 = no warranty)"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # When provider responded to this bid (for negotiation)
    responded_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['amount', 'created_at']  # Show lowest bids first
        unique_together = ['job', 'provider']  # One bid per job per provider
        verbose_name = 'Bid'
        verbose_name_plural = 'Bids'
        indexes = [
            models.Index(fields=['job', 'status']),
            models.Index(fields=['provider', 'status']),
            models.Index(fields=['amount']),
        ]
    
    def __str__(self):
        return f"Bid by {self.provider.email} on {self.job.title} - ${self.amount}"
    
    def save(self, *args, **kwargs):
        # Auto-update responded_at when status changes from pending
        if self.pk:
            old = Bid.objects.get(pk=self.pk)
            if old.status == 'pending' and self.status != 'pending':
                self.responded_at = timezone.now()
        super().save(*args, **kwargs)
    
    @property
    def can_be_accepted(self):
        """Check if this bid can be accepted by customer"""
        return (self.status == 'pending' and 
                self.job.status == 'open' and
                not self.job.hired_provider)
    
    @property
    def can_be_withdrawn(self):
        """Check if provider can withdraw this bid"""
        return self.status == 'pending'
    
    @property
    def total_cost(self):
        """Calculate total cost including extras"""
        total = self.amount
        # Future: add tax, fees, etc.
        return total


class BidNegotiation(models.Model):
    """
    Track negotiations between customer and provider on a bid
    (For when they counter-offer)
    """
    
    bid = models.ForeignKey(
        Bid,
        on_delete=models.CASCADE,
        related_name='negotiations'
    )
    
    # Who made this message
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bid_messages'
    )
    
    message = models.TextField()
    proposed_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="New proposed amount (if changing price)"
    )
    
    proposed_delivery_days = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="New proposed delivery time"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['created_at']
        verbose_name = 'Bid Negotiation'
        verbose_name_plural = 'Bid Negotiations'
    
    def __str__(self):
        return f"Negotiation on {self.bid} by {self.sender.email}"