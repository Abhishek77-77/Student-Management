from django.urls import path
from . import views

app_name = 'auth'  # Namespace

urlpatterns = [
    path('', views.login_view, name='login'),  # Root path shows the login choice page
    path('logout/', views.logout_view, name='logout'),
    path('user/login/', views.user_login, name='user_login'),
    path('admin/login/', views.admin_login, name='admin_login'),
    path('user/dashboard/', views.user_dashboard, name='user_dashboard'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
]