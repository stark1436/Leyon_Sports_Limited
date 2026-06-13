"""Leyon Sports Limited - URL Configuration"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

# Admin branding
admin.site.site_header = settings.ADMIN_SITE_HEADER
admin.site.site_title = settings.ADMIN_SITE_TITLE
admin.site.index_title = settings.ADMIN_INDEX_TITLE

urlpatterns = [
    # Admin (hidden - no public link)
    path('admin/', admin.site.urls),
    path('dashboard/', include('apps.dashboard.urls')),
    path('live/', include('apps.matches.urls')),

    # Public frontend
    path('', include('apps.core.urls')),
    path('', include('apps.accounts.urls')),
    path('tournaments/', include('apps.tournaments.urls')),
    path('rankings/', include('apps.rankings.urls')),
    path('academies/', include('apps.academies.urls')),
    path('clash/', include('apps.clash.urls')),
    path('payments/', include('apps.payments.urls')),
    path('gallery/', include('apps.content.urls_gallery')),

    # API
    path('api/v1/', include('apps.core.api_urls')),

    # PWA
    path('manifest.json', TemplateView.as_view(
        template_name='manifest.json', content_type='application/json'), name='manifest'),
    path('service-worker.js', TemplateView.as_view(
        template_name='service-worker.js', content_type='application/javascript'), name='sw'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # Static files in DEBUG auto-served by django.contrib.staticfiles

# Error handlers
handler404 = 'apps.core.views.error_404'
handler500 = 'apps.core.views.error_500'
