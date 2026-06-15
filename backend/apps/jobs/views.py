# apps/jobs/views.py
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from .models import Job
from .serializers import JobSerializer, CreateJobSerializer
from apps.users.permissions import (
    IsCustomer, IsProvider, IsJobOwner, 
    CanBidOnJob, HasCompleteProviderProfile
)

class CreateJobView(generics.CreateAPIView):
    """
    POST: Create a new job posting
    Only customers can create jobs
    """
    serializer_class = CreateJobSerializer
    permission_classes = [permissions.IsAuthenticated, IsCustomer]  # ← Added permission
    
    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)
        
        # Update customer profile stats
        if hasattr(self.request.user, 'customer_profile'):
            profile = self.request.user.customer_profile
            profile.total_jobs_posted += 1
            profile.save()


class MyJobsView(generics.ListAPIView):
    """
    GET: Get all jobs posted by the current customer
    """
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated, IsCustomer]  # ← Added permission
    
    def get_queryset(self):
        return Job.objects.filter(customer=self.request.user)


class AvailableJobsView(generics.ListAPIView):
    """
    GET: Get all open jobs that providers can bid on
    Only providers can view available jobs
    """
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated, IsProvider]  # ← Added permission
    
    def get_queryset(self):
        queryset = Job.objects.filter(status='open')
        
        # Filter by category slug
        category_slug = self.request.query_params.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Filter by city
        city = self.request.query_params.get('city')
        if city:
            queryset = queryset.filter(city__iexact=city)
        
        return queryset.select_related('category', 'customer')


class JobDetailView(generics.RetrieveAPIView):
    """
    GET: Get details of a specific job
    Permissions vary based on job status and user role
    """
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated]  # Base permission
    lookup_field = 'id'
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_staff:
            # Staff can see all jobs
            return Job.objects.all()
        elif user.is_customer:
            # Customers see their own jobs
            return Job.objects.filter(customer=user)
        elif user.is_provider:
            # Providers see open jobs + jobs they won
            return Job.objects.filter(
                models.Q(status='open') | 
                models.Q(hired_provider=user)
            )
        else:
            return Job.objects.none()


class UpdateJobView(generics.UpdateAPIView):
    """
    PUT/PATCH: Update a job
    Only the job owner can update
    """
    serializer_class = CreateJobSerializer
    permission_classes = [permissions.IsAuthenticated, IsJobOwner]  # ← Added permission
    lookup_field = 'id'
    
    def get_queryset(self):
        return Job.objects.filter(customer=self.request.user)


class DeleteJobView(generics.DestroyAPIView):
    """
    DELETE: Delete a job
    Only the job owner can delete
    """
    permission_classes = [permissions.IsAuthenticated, IsJobOwner]  # ← Added permission
    lookup_field = 'id'
    
    def get_queryset(self):
        return Job.objects.filter(customer=self.request.user)


class BidOnJobView(generics.GenericAPIView):
    """
    POST: Place a bid on a job (placeholder for now)
    Only approved providers with complete profiles can bid
    """
    permission_classes = [
        permissions.IsAuthenticated, 
        IsProvider, 
        HasCompleteProviderProfile,
        CanBidOnJob
    ]
    
    def post(self, request, id):
        job = get_object_or_404(Job, id=id, status='open')
        
        # Placeholder for bidding logic (will implement later)
        return Response({
            'message': 'Bidding will be implemented in the next phase',
            'job_id': job.id,
            'job_title': job.title
        })