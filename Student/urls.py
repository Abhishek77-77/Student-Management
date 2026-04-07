from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('adminapp/', include('Adminapp.urls')),
    path('auth/', include('auth.urls')),
    path('user/', include('User.urls')),
    # Redirect root URL to login page
    path('', lambda request: redirect('auth:login'), name='root'),
]