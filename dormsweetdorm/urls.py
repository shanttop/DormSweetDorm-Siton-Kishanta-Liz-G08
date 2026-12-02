from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='accounts/landing.html'), name='landing'),
    path('properties/', include('properties.urls')),
    path('accounts/', include('accounts.urls')),
]