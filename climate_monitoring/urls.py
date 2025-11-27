from django.urls import path
from . import views

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('history/', views.history_view, name='history'),
    path('alerts/', views.alerts_view, name='alerts'),
    path('add-data/', views.add_data_view, name='add_data'),
    
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # API endpoints
    path('api/latest-data/', views.api_latest_data, name='api_latest_data'),
    path('api/chart-data/', views.api_chart_data, name='api_chart_data'),
    path('fetch-api-data/', views.fetch_api_data, name='fetch_api_data'),
    
    # Alert management
    path('alerts/resolve/<int:alert_id>/', views.resolve_alert, name='resolve_alert'),
]
