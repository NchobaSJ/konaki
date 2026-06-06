# apps/jobs/urls.py
from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    # Customer endpoints
    path('create/', views.CreateJobView.as_view(), name='create-job'),
    path('my-jobs/', views.MyJobsView.as_view(), name='my-jobs'),
    
    # Public/browsing endpoints
    path('available/', views.AvailableJobsView.as_view(), name='available-jobs'),
    path('<int:id>/', views.JobDetailView.as_view(), name='job-detail'),
]