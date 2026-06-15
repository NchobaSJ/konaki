# apps/bidding/views.py
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from .models import Bid, BidNegotiation
from .serializers import (
    BidSerializer, CreateBidSerializer, UpdateBidSerializer,
    AcceptBidSerializer, BidNegotiationSerializer, CreateNegotiationSerializer
)
from .permissions import (
    CanPlaceBid, IsBidOwner, IsJobOwnerForBid, 
    CanAcceptBid, CanWithdrawBid
)
from apps.jobs.models import Job


class PlaceBidView(generics.CreateAPIView):
    """
    POST: Place a bid on a job
    Only providers can bid, and cannot bid on their own jobs
    """
    serializer_class = CreateBidSerializer
    permission_classes = [permissions.IsAuthenticated, CanPlaceBid]
    
    def perform_create(self, serializer):
        bid = serializer.save()
        
        # Optional: Send notification to customer (will implement later)
        # notify_customer_new_bid(bid.job.customer, bid)
        
        return bid


class JobBidsView(generics.ListAPIView):
    """
    GET: Get all bids for a specific job
    - Job owner sees all bids
    - Providers see only their own bid on this job
    """
    serializer_class = BidSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        job_id = self.kwargs.get('job_id')
        job = get_object_or_404(Job, id=job_id)
        user = self.request.user
        
        # Job owner sees all bids
        if job.customer == user:
            return Bid.objects.filter(job=job)
        
        # Provider sees only their bid
        if user.is_provider:
            return Bid.objects.filter(job=job, provider=user)
        
        return Bid.objects.none()


class MyBidsView(generics.ListAPIView):
    """
    GET: Get all bids made by the current provider
    """
    serializer_class = BidSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if not self.request.user.is_provider:
            return Bid.objects.none()
        return Bid.objects.filter(provider=self.request.user)


class BidsReceivedView(generics.ListAPIView):
    """
    GET: Get all bids received on jobs posted by current customer
    """
    serializer_class = BidSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if not self.request.user.is_customer:
            return Bid.objects.none()
        return Bid.objects.filter(job__customer=self.request.user)


class BidDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET: Get bid details
    PUT/PATCH: Update bid (only if still pending)
    DELETE: Withdraw bid (only if still pending)
    """
    serializer_class = BidSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'
    
    def get_queryset(self):
        user = self.request.user
        if user.is_customer:
            # Customers see bids on their jobs
            return Bid.objects.filter(job__customer=user)
        elif user.is_provider:
            # Providers see their own bids
            return Bid.objects.filter(provider=user)
        return Bid.objects.none()
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return UpdateBidSerializer
        return BidSerializer
    
    def perform_update(self, serializer):
        # Ensure user is the bid owner
        bid = self.get_object()
        if bid.provider != self.request.user:
            raise ValidationError("You can only update your own bids.")
        serializer.save()
    
    def perform_destroy(self, request):
        # Withdraw bid (soft delete by changing status)
        bid = self.get_object()
        if bid.provider != request.user:
            raise ValidationError("You can only withdraw your own bids.")
        
        if bid.status != 'pending':
            raise ValidationError("Cannot withdraw a bid that has been responded to.")
        
        bid.status = 'withdrawn'
        bid.save()
        return Response({"message": "Bid withdrawn successfully"})


class AcceptBidView(generics.GenericAPIView):
    """
    POST: Accept a bid and hire the provider
    Only the job owner can accept a bid
    """
    permission_classes = [permissions.IsAuthenticated, IsJobOwnerForBid, CanAcceptBid]
    serializer_class = AcceptBidSerializer
    
    def post(self, request, id):
        bid = get_object_or_404(Bid, id=id)
        
        # Check if bid can be accepted
        if not bid.can_be_accepted:
            return Response(
                {"error": "This bid cannot be accepted."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Accept this bid
        bid.status = 'accepted'
        bid.save()
        
        # Update job status and hired provider
        job = bid.job
        job.status = 'in_progress'
        job.hired_provider = bid.provider
        job.save()
        
        # Reject all other pending bids on this job
        Bid.objects.filter(job=job, status='pending').exclude(id=bid.id).update(
            status='rejected'
        )
        
        # Optional: Send notification to provider (will implement later)
        # notify_provider_bid_accepted(bid.provider, job)
        
        return Response({
            "message": f"Bid accepted! {bid.provider.get_full_name()} has been hired.",
            "bid_id": bid.id,
            "job_id": job.id,
            "hired_provider": bid.provider.email
        })


class RejectBidView(generics.GenericAPIView):
    """
    POST: Reject a bid
    Only the job owner can reject a bid
    """
    permission_classes = [permissions.IsAuthenticated, IsJobOwnerForBid]
    
    def post(self, request, id):
        bid = get_object_or_404(Bid, id=id)
        
        if bid.status != 'pending':
            return Response(
                {"error": "This bid cannot be rejected."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        bid.status = 'rejected'
        bid.save()
        
        return Response({"message": "Bid rejected successfully"})


class BidNegotiationView(generics.ListCreateAPIView):
    """
    GET: Get all negotiations for a bid
    POST: Add a negotiation message to a bid
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CreateNegotiationSerializer
        return BidNegotiationSerializer
    
    def get_queryset(self):
        bid_id = self.kwargs.get('bid_id')
        bid = get_object_or_404(Bid, id=bid_id)
        user = self.request.user
        
        # Only job owner or bid provider can see negotiations
        if bid.job.customer == user or bid.provider == user:
            return BidNegotiation.objects.filter(bid=bid)
        
        return BidNegotiation.objects.none()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['bid_id'] = self.kwargs.get('bid_id')
        return context


class ProviderBidStatsView(generics.GenericAPIView):
    """
    GET: Get bidding statistics for a provider
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        if not request.user.is_provider:
            return Response(
                {"error": "Only providers can view bid statistics"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        bids = Bid.objects.filter(provider=request.user)
        
        stats = {
            'total_bids': bids.count(),
            'pending_bids': bids.filter(status='pending').count(),
            'accepted_bids': bids.filter(status='accepted').count(),
            'rejected_bids': bids.filter(status='rejected').count(),
            'withdrawn_bids': bids.filter(status='withdrawn').count(),
            'total_earned': self.calculate_earnings(bids),
            'average_bid_amount': bids.aggregate(avg=models.Avg('amount'))['avg'] or 0,
        }
        
        return Response(stats)
    
    def calculate_earnings(self, bids):
        """Calculate total earnings from completed jobs"""
        accepted_bids = bids.filter(status='accepted', job__status='completed')
        total = accepted_bids.aggregate(total=models.Sum('amount'))['total']
        return total or 0