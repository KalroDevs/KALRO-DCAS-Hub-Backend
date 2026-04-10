# config/urls.py
"""
Main URL configuration for KALRO Agro-Weather Advisory System.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView, RedirectView
from drf_spectacular.views import (
    SpectacularAPIView, 
    SpectacularSwaggerView, 
    SpectacularRedocView
)

urlpatterns = [
    # Admin Interface
    path('admin/', admin.site.urls),
    
    # # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    # path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    # path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # # Core System
    # path('core/', include('core.urls')),
    
    # # Location Management (fixed typo from 'ocations/' to 'locations/')
    # path('locations/', include('locations.urls')),
    
    # # Agricultural Reference Data
    # path('agriculture/', include('agriculture.urls')),
    
    # # Farmer Management
    # path('beneficiaries/', include('beneficiaries.urls')),
    
    # # Weather Data
    # path('weather/', include('weather.urls')),
    
    # # Advisory Management
    # path('advisories/', include('advisories.urls')),
    
    # # Staff Management
    # path('staff/', include('staff.urls')),
    
    # # Field Agents
    # path('agents/', include('agents.urls')),
    
    # # Communications
    # path('communications/', include('communications.urls')),
    
    # # Analytics
    # path('analytics/', include('analytics.urls')),
    
    # # Reports and Dashboards
    # path('reports/', include('reports.urls')),
    
    # # Translations
    # path('translations/', include('translations.urls')),
    
    # # USSD Gateway
    # path('ussd/', include('ussd.urls')),
        
    # # API v1 (unified REST endpoints)
    # path('api/', include('api.v1.urls')),
    
    # # Authentication
    # path('api/auth/', include('dj_rest_auth.urls')),
    # path('api/auth/registration/', include('dj_rest_auth.registration.urls')),
    
    # # Dashboard (React/Vue SPA)
    # path('dashboard/', TemplateView.as_view(template_name='dashboard/index.html'), name='dashboard'),
    # path('', RedirectView.as_view(url='/dashboard/', permanent=False), name='home'),
]

# Serve media and static files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
   # Debug toolbar
    if 'debug_toolbar' in settings.INSTALLED_APPS:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns

# Custom error handlers (uncomment if implemented)
# handler400 = 'core.views.handler400'
# handler403 = 'core.views.handler403'
# handler404 = 'core.views.handler404'
# handler500 = 'core.views.handler500'