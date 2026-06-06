# apps/jobs/views.py
from rest_framework import generics, permissions, status # pyright: ignore[reportMissingImports]
from rest_framework.response import Response
from rest_framework.views import APIView # type: ignore
from rest_framework.exceptions import ValidationError  # ← Changed this import
from .models import Job
from .serializers import JobSerializer, CreateJobSerializer
from apps.marketplace.models import Category

class CreateJobView(generics.CreateAPIView):
    """
    POST: Create a new job posting
    Customers can post jobs under a specific category
    """
    serializer_class = CreateJobSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        # Ensure user is a customer
        if not self.request.user.is_customer:
            raise ValidationError("Only customers can post jobs")  # ← Changed this line
        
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
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Job.objects.filter(customer=self.request.user)

class AvailableJobsView(generics.ListAPIView):
    """
    GET: Get all open jobs that providers can bid on
    Optional filters: ?category=plumbing&city=Lusaka
    """
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated]
    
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
    """
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'
    
    def get_queryset(self):
        return Job.objects.all()