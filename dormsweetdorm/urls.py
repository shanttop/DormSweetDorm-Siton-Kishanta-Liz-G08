from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('properties/', include('properties.urls')),  # <--- ADD THIS LINE
    path('accounts/', include('accounts.urls')),
    path('', include('accounts.urls')),
]