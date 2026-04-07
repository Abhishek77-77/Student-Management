from django.contrib import admin
from .models import Student, Subject, Mark, Attendance, Query

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'roll_number', 'class_name')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'roll_number')

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')

@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'exam_type', 'score', 'max_score', 'date')
    list_filter = ('subject', 'exam_type', 'date')
    search_fields = ('student__user__username', 'student__user__first_name', 'student__user__last_name')

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'date', 'present', 'reason')
    list_filter = ('present', 'date')
    search_fields = ('student__user__username', 'student__user__first_name', 'student__user__last_name')

@admin.register(Query)
class QueryAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'status', 'created_at', 'updated_at')
    list_filter = ('status', 'created_at')
    search_fields = ('student__user__username', 'student__user__first_name', 'student__user__last_name', 'subject')
