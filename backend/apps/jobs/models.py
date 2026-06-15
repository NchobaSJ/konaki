from django.db import models

# Create your models here.
# apps/jobs/models.py
from django.db import models
from django.conf import settings
from django.utils.text import slugify

class Job(models.Model):
    """
    Job posted by a customer
    Each job belongs to ONE category from the marketplace
    """
    
    STATUS_CHOICES = [
        ('open', 'Open - Accepting Bids'),
        ('in_progress', 'In Progress - Provider Hired'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    # Customer who posted the job
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='jobs_posted',
        limit_choices_to={'is_customer': True}  # Only customers can post jobs
    )
    
    # Category from marketplace (ONE category per job)
    category = models.ForeignKey(
        'marketplace.Category',  # Reference to marketplace app
        on_delete=models.SET_NULL,  # If category deleted, keep job but set null
        null=True,
        related_name='jobs'
    )
    
    # Job details
    title = models.CharField(max_length=200)
    description = models.TextField(help_text="Detailed description of the job")
    
    # Budget/pricing
    starting_budget = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Starting price for providers to bid on"
    )
    
    # Location
    location = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    
    # Timeline
    deadline = models.DateTimeField(null=True, blank=True)
    preferred_start_date = models.DateTimeField(null=True, blank=True)
    
    # Status tracking
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='open'
    )
    
    # Who was hired (provider)
    hired_provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='jobs_won',
        limit_choices_to={'is_provider': True}
    )
    

    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Job'
        verbose_name_plural = 'Jobs'
        permissions = [
            ("can_approve_job", "Can approve job postings"),
            ("can_reject_job", "Can reject job postings"),
            ("can_feature_job", "Can feature jobs on homepage"),
            ("can_view_all_jobs", "Can view all jobs regardless of status"),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.customer.email}"
    
    @property
    def is_open(self):
        """Check if job is still accepting bids"""
        return self.status == 'open'
    
    @property
    def total_bids_received(self):
        """Count of bids on this job (will implement when bidding app is ready)"""
        # Placeholder for when bidding app exists
        return 0