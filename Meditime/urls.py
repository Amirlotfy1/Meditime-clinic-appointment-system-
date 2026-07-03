# config/urls.py
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # صفحه روت که مستقیماً به لیست پزشکان ریدایرکت می‌شود
    path('', lambda r: redirect('doctor_list')), 
    
    # آدرس‌های وب اپلیکیشن
    path('appointments/', include('appointments.urls')),
    
    # API Schema and Docs (Swagger)
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]
