from django.contrib import admin
from django.urls import include, path

from apps.consultations.views import home

urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls')),
    path('consultations/', include('apps.consultations.urls')),
    path('reports/', include('apps.reports.urls')),
]
