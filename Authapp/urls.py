from django.urls import path
from . import views

app_name = 'authapp'

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register-admin/', views.register_admin, name='register_admin'),
]