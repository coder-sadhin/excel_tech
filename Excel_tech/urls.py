
from django.contrib import admin
from django.urls import path, include
from . import settings
from django.conf.urls.static import static
from django.contrib.staticfiles.urls import static, staticfiles_urlpatterns


urlpatterns = [
    path('maisallover/', admin.site.urls),
    path('', include('Core.urls')),
    path('accounts/', include('allauth.urls')),  # Add allauth URLs
    path('custom-accounts/', include('accounts.urls')),
    path('user_dashboard/', include('UserDashBoard.urls')),
    path('blogs/', include('Blogs.urls')),
]
# Add custom 404 handler
handler404 = 'Core.views.custom_404_view'
urlpatterns += staticfiles_urlpatterns()
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
