from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from User.models import Student, Mark, Attendance, Query, Subject
from django.http import JsonResponse

# Helper function to check if user is admin
def is_admin(user):
    return user.is_staff or user.is_superuser or user.groups.filter(name='Admin').exists()

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Dashboard view for administrators"""
    # Get counts for dashboard
    student_count = Student.objects.count()
    subject_count = Subject.objects.count()
    query_count = Query.objects.count()
    pending_query_count = Query.objects.filter(status='pending').count()
    
    # Get recent queries
    recent_queries = Query.objects.select_related('student__user').order_by('-created_at')[:5]
    
    # Recent students
    recent_students = Student.objects.select_related('user').order_by('-created_at')[:5]
    
    context = {
        'student_count': student_count,
        'subject_count': subject_count,
        'query_count': query_count,
        'pending_query_count': pending_query_count,
        'recent_queries': recent_queries,
        'recent_students': recent_students,
    }
    
    return render(request, 'Adminapp/dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def student_list(request):
    """View to list all students"""
    students = Student.objects.select_related('user').all()
    return render(request, 'Adminapp/student_list.html', {'students': students})

@login_required
@user_passes_test(is_admin)
def student_detail(request, student_id):
    """View detailed information about a student"""
    student = get_object_or_404(Student.objects.select_related('user'), pk=student_id)
    
    # Get attendance statistics
    attendance = Attendance.objects.filter(student=student)
    total_days = attendance.count()
    present_days = attendance.filter(present=True).count()
    absent_days = total_days - present_days
    attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 0
    
    # Get marks by subject
    marks_by_subject = {}
    for subject in Subject.objects.all():
        marks = Mark.objects.filter(student=student, subject=subject)
        if marks.exists():
            marks_by_subject[subject.name] = marks
    
    # Get recent queries
    recent_queries = Query.objects.filter(student=student).order_by('-created_at')[:5]
    
    context = {
        'student': student,
        'total_days': total_days,
        'present_days': present_days,
        'absent_days': absent_days,
        'attendance_percentage': round(attendance_percentage, 1),
        'marks_by_subject': marks_by_subject,
        'recent_queries': recent_queries,
    }
    
    return render(request, 'Adminapp/student_detail.html', context)

@login_required
@user_passes_test(is_admin)
def add_student(request):
    """View to add a new student"""
    if request.method == 'POST':
        # Extract form data
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')
        roll_number = request.POST.get('roll_number')
        class_name = request.POST.get('class_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        dob = request.POST.get('date_of_birth')
        
        try:
            # Create user account
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            # Add user to Student group
            student_group, created = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            
            # Create student profile
            student = Student.objects.create(
                user=user,
                roll_number=roll_number,
                class_name=class_name,
                phone=phone,
                address=address,
                date_of_birth=dob if dob else None
            )
            
            messages.success(request, f"Student {first_name} {last_name} added successfully.")
            return redirect('adminapp:student_detail', student_id=student.id)
        
        except Exception as e:
            messages.error(request, f"Error adding student: {str(e)}")
    
    return render(request, 'Adminapp/add_student.html')

@login_required
@user_passes_test(is_admin)
def manage_attendance(request, student_id):
    """View to manage attendance for a specific student"""
    student = get_object_or_404(Student, pk=student_id)
    
    if request.method == 'POST':
        date = request.POST.get('date')
        status = request.POST.get('status')
        reason = request.POST.get('reason', '')
        
        if date and status:
            present = (status == 'present')
            
            # Update or create attendance record
            attendance, created = Attendance.objects.update_or_create(
                student=student,
                date=date,
                defaults={
                    'present': present,
                    'reason': reason if not present else '',
                }
            )
            
            messages.success(request, "Attendance record updated successfully.")
            return redirect('adminapp:student_detail', student_id=student.id)
        else:
            messages.error(request, "Please fill in all required fields.")
    
    # Get existing attendance records
    attendance_records = Attendance.objects.filter(student=student).order_by('-date')
    
    context = {
        'student': student,
        'attendance_records': attendance_records,
        'today': timezone.now().date(),
    }
    
    return render(request, 'Adminapp/manage_attendance.html', context)

@login_required
@user_passes_test(is_admin)
def manage_marks(request, student_id):
    """View to manage marks for a specific student"""
    student = get_object_or_404(Student, pk=student_id)
    subjects = Subject.objects.all()
    
    if request.method == 'POST':
        subject_id = request.POST.get('subject')
        exam_type = request.POST.get('exam_type')
        score = request.POST.get('score')
        max_score = request.POST.get('max_score', 100)
        date = request.POST.get('date')
        remarks = request.POST.get('remarks', '')
        
        if subject_id and exam_type and score and date:
            try:
                subject = Subject.objects.get(pk=subject_id)
                
                # Create mark record
                mark = Mark.objects.create(
                    student=student,
                    subject=subject,
                    exam_type=exam_type,
                    score=float(score),
                    max_score=float(max_score),
                    date=date,
                    remarks=remarks
                )
                
                messages.success(request, "Mark record added successfully.")
                return redirect('adminapp:student_detail', student_id=student.id)
            except Exception as e:
                messages.error(request, f"Error adding mark: {str(e)}")
        else:
            messages.error(request, "Please fill in all required fields.")
    
    # Get existing marks
    marks = Mark.objects.filter(student=student).select_related('subject').order_by('-date')
    
    context = {
        'student': student,
        'subjects': subjects,
        'marks': marks,
        'today': timezone.now().date(),
    }
    
    return render(request, 'Adminapp/manage_marks.html', context)

@login_required
@user_passes_test(is_admin)
def manage_queries(request):
    """View to manage queries from students"""
    query_filter = request.GET.get('filter', 'all')
    
    if query_filter == 'pending':
        queries = Query.objects.filter(status='pending')
    elif query_filter == 'in_progress':
        queries = Query.objects.filter(status='in_progress')
    elif query_filter == 'resolved':
        queries = Query.objects.filter(status='resolved')
    else:
        queries = Query.objects.all()
    
    queries = queries.select_related('student__user').order_by('-created_at')
    
    context = {
        'queries': queries,
        'current_filter': query_filter,
        'pending_count': Query.objects.filter(status='pending').count(),
        'in_progress_count': Query.objects.filter(status='in_progress').count(),
        'resolved_count': Query.objects.filter(status='resolved').count(),
    }
    
    return render(request, 'Adminapp/manage_queries.html', context)

@login_required
@user_passes_test(is_admin)
def respond_to_query(request, query_id):
    """View to respond to a specific query"""
    query = get_object_or_404(Query, pk=query_id)
    
    if request.method == 'POST':
        response = request.POST.get('response')
        status = request.POST.get('status')
        
        if response and status:
            query.response = response
            query.status = status
            query.response_date = timezone.now()
            query.save()
            
            messages.success(request, "Response submitted successfully.")
            return redirect('adminapp:manage_queries')
        else:
            messages.error(request, "Please fill in all required fields.")
    
    return render(request, 'Adminapp/respond_to_query.html', {'query': query})

@login_required
@user_passes_test(is_admin)
def delete_student(request, student_id):
    """View to delete a student"""
    student = get_object_or_404(Student, pk=student_id)
    
    if request.method == 'POST':
        # Get the user associated with the student
        user = student.user
        
        # Delete the student (this will also delete related records due to CASCADE)
        student.delete()
        
        # Delete the user account as well
        user.delete()
        
        messages.success(request, f"Student {student} has been deleted successfully.")
        return redirect('adminapp:student_list')
    
    return render(request, 'Adminapp/confirm_delete_student.html', {'student': student})

@login_required
@user_passes_test(is_admin)
def subject_list(request):
    """View to list all subjects"""
    subjects = Subject.objects.all()
    return render(request, 'Adminapp/subject_list.html', {'subjects': subjects})

@login_required
@user_passes_test(is_admin)
def add_subject(request):
    """View to add a new subject"""
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        description = request.POST.get('description', '')
        
        if name and code:
            try:
                subject = Subject.objects.create(
                    name=name,
                    code=code,
                    description=description
                )
                messages.success(request, f"Subject '{name}' added successfully.")
                return redirect('adminapp:subject_list')
            except Exception as e:
                messages.error(request, f"Error adding subject: {str(e)}")
        else:
            messages.error(request, "Please fill in all required fields.")
            
    return render(request, 'Adminapp/add_subject.html')

@login_required
@user_passes_test(is_admin)
def subject_detail(request, subject_id):
    """View detailed information about a subject"""
    subject = get_object_or_404(Subject, pk=subject_id)
    return render(request, 'Adminapp/subject_detail.html', {'subject': subject})

@login_required
@user_passes_test(is_admin)
def edit_subject(request, subject_id):
    """View to edit a subject"""
    subject = get_object_or_404(Subject, pk=subject_id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        description = request.POST.get('description', '')
        
        if name and code:
            try:
                subject.name = name
                subject.code = code
                subject.description = description
                subject.save()
                
                messages.success(request, f"Subject '{name}' updated successfully.")
                return redirect('adminapp:subject_list')
            except Exception as e:
                messages.error(request, f"Error updating subject: {str(e)}")
        else:
            messages.error(request, "Please fill in all required fields.")
            
    return render(request, 'Adminapp/edit_subject.html', {'subject': subject})

@login_required
@user_passes_test(is_admin)
def delete_subject(request, subject_id):
    """View to delete a subject"""
    subject = get_object_or_404(Subject, pk=subject_id)
    
    if request.method == 'POST':
        try:
            subject_name = subject.name
            subject.delete()
            messages.success(request, f"Subject '{subject_name}' deleted successfully.")
            return redirect('adminapp:subject_list')
        except Exception as e:
            messages.error(request, f"Error deleting subject: {str(e)}")
    
    return render(request, 'Adminapp/delete_subject.html', {'subject': subject})

@login_required
@user_passes_test(is_admin)
def edit_student(request, student_id):
    """View to edit student information"""
    student = get_object_or_404(Student, pk=student_id)
    
    if request.method == 'POST':
        # Extract form data
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        roll_number = request.POST.get('roll_number')
        class_name = request.POST.get('class_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        dob = request.POST.get('date_of_birth')
        
        try:
            # Update user information
            user = student.user
            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            user.save()
            
            # Update student profile
            student.roll_number = roll_number
            student.class_name = class_name
            student.phone = phone
            student.address = address
            student.date_of_birth = dob if dob else None
            student.save()
            
            messages.success(request, f"Student {first_name} {last_name} updated successfully.")
            return redirect('adminapp:student_detail', student_id=student.id)
        
        except Exception as e:
            messages.error(request, f"Error updating student: {str(e)}")
    
    return render(request, 'Adminapp/edit_student.html', {'student': student})