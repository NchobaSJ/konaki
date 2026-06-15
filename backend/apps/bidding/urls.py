# apps/bidding/urls.py
from django.urls import path
from . import views

app_name = 'bidding'

urlpatterns = [
    # Place and view bids
    path('place/', views.PlaceBidView.as_view(), name='place-bid'),
    path('my-bids/', views.MyBidsView.as_view(), name='my-bids'),
    path('received/', views.BidsReceivedView.as_view(), name='bids-received'),
    path('stats/', views.ProviderBidStatsView.as_view(), name='bid-stats'),
    
    # Job specific bids
    path('job/<int:job_id>/', views.JobBidsView.as_view(), name='job-bids'),
    
    # Individual bid actions
    path('<int:id>/', views.BidDetailView.as_view(), name='bid-detail'),
    path('<int:id>/accept/', views.AcceptBidView.as_view(), name='accept-bid'),
    path('<int:id>/reject/', views.RejectBidView.as_view(), name='reject-bid'),
    
    # Negotiations
    path('<int:bid_id>/negotiate/', views.BidNegotiationView.as_view(), name='bid-negotiate'),
]