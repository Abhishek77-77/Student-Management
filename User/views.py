from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Student, Mark, Attendance, Query, Subject
from django.db.models import Avg, Count, Sum, Case, When, IntegerField

@login_required
def user_dashboard(request):
    """Dashboard view for students"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found. Please contact an administrator.")
        return redirect('authapp:logout')
    
    # Get attendance statistics
    attendance_records = Attendance.objects.filter(student=student)
    total_days = attendance_records.count()
    present_days = attendance_records.filter(present=True).count()
    attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 0
    
    # Get recent marks
    recent_marks = Mark.objects.filter(student=student).select_related('subject').order_by('-date')[:5]
    
    # Get subject averages
    subject_averages = Mark.objects.filter(student=student).values('subject__name').annotate(
        avg_score=Avg('percentage')
    ).order_by('-avg_score')
    
    # Get recent queries
    recent_queries = Query.objects.filter(student=student).order_by('-created_at')[:3]
    
    context = {
        'student': student,
        'attendance_percentage': round(attendance_percentage, 1),
        'total_days': total_days,
        'present_days': present_days,
        'recent_marks': recent_marks,
        'subject_averages': subject_averages,
        'recent_queries': recent_queries,
    }
    
    return render(request, 'User/dashboard.html', context)

@login_required
def profile(request):
    """View for student profile"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found. Please contact an administrator.")
        return redirect('authapp:logout')
    
    if request.method == 'POST':
        # Update profile information
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        
        # Update user information
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        
        # Update student information
        student.phone = phone
        student.address = address
        student.save()
        
        messages.success(request, "Profile updated successfully.")
        return redirect('user:profile')
    
    return render(request, 'User/profile.html', {'student': student})

@login_required
def view_marks(request):
    """View for students to see their marks"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found. Please contact an administrator.")
        return redirect('authapp:logout')
    
    # Filter by subject if provided
    subject_id = request.GET.get('subject')
    exam_type = request.GET.get('exam_type')
    
    marks = Mark.objects.filter(student=student).select_related('subject')
    
    if subject_id:
        marks = marks.filter(subject_id=subject_id)
    
    if exam_type:
        marks = marks.filter(exam_type=exam_type)
    
    # Calculate percentage for each mark
    for mark in marks:
        mark.percentage = (mark.score / mark.max_score * 100) if mark.max_score > 0 else 0
    
    # Get all subjects for filter dropdown
    subjects = Subject.objects.all()
    
    # Get unique exam types for filter dropdown
    exam_types = Mark.objects.filter(student=student).values_list('exam_type', flat=True).distinct()
    
    context = {
        'student': student,
        'marks': marks,
        'subjects': subjects,
        'exam_types': exam_types,
        'selected_subject': int(subject_id) if subject_id else None,
        'selected_exam_type': exam_type,
    }
    
    return render(request, 'User/view_marks.html', context)

@login_required
def view_attendance(request):
    """View for students to see their attendance"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found. Please contact an administrator.")
        return redirect('authapp:logout')
    
    # Date range filter
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    attendance_records = Attendance.objects.filter(student=student)
    
    if start_date:
        attendance_records = attendance_records.filter(date__gte=start_date)
    
    if end_date:
        attendance_records = attendance_records.filter(date__lte=end_date)
    
    # Calculate statistics
    total_days = attendance_records.count()
    present_days = attendance_records.filter(present=True).count()
    absent_days = total_days - present_days
    attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 0
    
    context = {
        'student': student,
        'attendance_records': attendance_records,
        'total_days': total_days,
        'present_days': present_days,
        'absent_days': absent_days,
        'attendance_percentage': round(attendance_percentage, 1),
        'start_date': start_date,
        'end_date': end_date,
    }
    
    return render(request, 'User/view_attendance.html', context)

@login_required
def submit_query(request):
    """View for students to submit queries"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found. Please contact an administrator.")
        return redirect('authapp:logout')
    
    if request.method == 'POST':
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        if subject and message:
            query = Query.objects.create(
                student=student,
                subject=subject,
                message=message
            )
            messages.success(request, "Query submitted successfully. An administrator will respond shortly.")
            return redirect('user:view_queries')
        else:
            messages.error(request, "Please fill in all required fields.")
    
    return render(request, 'User/submit_query.html')

@login_required
def view_queries(request):
    """View for students to see their queries"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found. Please contact an administrator.")
        return redirect('authapp:logout')
    
    # Filter by status if provided
    status = request.GET.get('status')
    
    queries = Query.objects.filter(student=student)
    
    if status:
        queries = queries.filter(status=status)
    
    context = {
        'student': student,
        'queries': queries,
        'selected_status': status,
    }
    
    return render(request, 'User/view_queries.html', context)