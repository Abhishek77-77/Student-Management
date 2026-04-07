from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    roll_number = models.CharField(max_length=20, unique=True)
    class_name = models.CharField(max_length=20)
    phone = models.CharField(max_length=15, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.roll_number}"

class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return self.name

class Mark(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='marks')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    exam_type = models.CharField(max_length=50)  # e.g., Midterm, Final, Quiz
    score = models.FloatField()
    max_score = models.FloatField(default=100.0)
    date = models.DateField(default=timezone.now)
    remarks = models.TextField(null=True, blank=True)
    
    class Meta:
        ordering = ['-date']
        
    def __str__(self):
        return f"{self.student} - {self.subject.name} - {self.exam_type}"
    
    @property
    def percentage(self):
        """Calculate percentage score"""
        return (self.score / self.max_score) * 100 if self.max_score > 0 else 0

class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    date = models.DateField()
    present = models.BooleanField(default=True)
    reason = models.TextField(null=True, blank=True)  # For absence reason
    
    class Meta:
        ordering = ['-date']
        unique_together = ['student', 'date']  # One attendance record per student per day
        
    def __str__(self):
        status = "Present" if self.present else "Absent"
        return f"{self.student} - {self.date} - {status}"

class Query(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    )
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='queries')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    response = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    response_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Queries"
    
    def __str__(self):
        return f"{self.subject} - {self.student}"
    
    def save(self, *args, **kwargs):
        # Auto update response date when response is provided
        if self.response and not self.response_date:
            self.response_date = timezone.now()
        super().save(*args, **kwargs)
