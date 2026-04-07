from django.urls import path
from . import views

app_name = 'adminapp'  # Add namespace to avoid URL conflicts

urlpatterns = [
    # Existing dashboard URLs
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('students/', views.student_list, name='student_list'),
    path('subjects/', views.subject_list, name='subject_list'),
    path('student/<int:student_id>/', views.student_detail, name='student_detail'),
    path('student/add/', views.add_student, name='add_student'),
    path('student/<int:student_id>/attendance/', views.manage_attendance, name='manage_attendance'),
    path('student/<int:student_id>/marks/', views.manage_marks, name='manage_marks'),
    path('students/<int:student_id>/delete/', views.delete_student, name='delete_student'),
    path('queries/', views.manage_queries, name='manage_queries'),
    path('view-queries/', views.manage_queries, name='view_queries'),
    path('query/<int:query_id>/respond/', views.respond_to_query, name='respond_to_query'),
    
    # Add URL for subjects management
    path('subject/add/', views.add_subject, name='add_subject'),
    path('subject/<int:subject_id>/', views.subject_detail, name='subject_detail'),
    path('subject/<int:subject_id>/edit/', views.edit_subject, name='edit_subject'),
    path('subject/<int:subject_id>/delete/', views.delete_subject, name='delete_subject'),
    
    # Add URL for editing student
    path('student/<int:student_id>/edit/', views.edit_student, name='edit_student'),
]