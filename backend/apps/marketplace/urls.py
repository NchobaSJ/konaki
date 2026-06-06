# apps/marketplace/urls.py
from django.urls import path
from . import views

app_name = 'marketplace'

urlpatterns = [
    # Verticals (main categories)
    path('verticals/', views.VerticalListView.as_view(), name='vertical-list'),
    path('verticals/<slug:slug>/', views.VerticalDetailView.as_view(), name='vertical-detail'),
    path('verticals/<slug:vertical_slug>/categories/', views.VerticalCategoriesView.as_view(), name='vertical-categories'),
    
    # Categories (sub-categories)
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    path('categories/<slug:slug>/', views.CategoryDetailView.as_view(), name='category-detail'),
]