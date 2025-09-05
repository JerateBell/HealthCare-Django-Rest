from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', lambda request: redirect('patients:dashboard')),
    path('patients/', include('patients.urls')),
    path('doctors/', include('doctors.urls')),
]
