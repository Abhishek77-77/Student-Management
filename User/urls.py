from django.urls import path
from . import views

app_name = 'user'

urlpatterns = [
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('profile/', views.profile, name='student_profile'),
    path('marks/', views.view_marks, name='view_marks'),
    path('attendance/', views.view_attendance, name='view_attendance'),
    path('queries/', views.view_queries, name='view_queries'),
    path('submit-query/', views.submit_query, name='submit_query'),
]