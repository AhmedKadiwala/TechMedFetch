"""
URL configuration for research app.
"""
from django.urls import path
from . import views

app_name = 'research'

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search_papers, name='search'),
    path('export/<int:query_id>/', views.export_results, name='export_csv'),
    path('export/<int:query_id>/json/', views.export_results, {'format': 'json'}, name='export_json'),
    path('api/status/', views.api_status, name='api_status'),
    path("recent-searches/", views.recent_searches, name="recent_searches"),
]
