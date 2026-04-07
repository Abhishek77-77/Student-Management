from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User, Group

def login_view(request):
    """View for user login"""
    if request.user.is_authenticated:
        # Redirect based on user role
        if request.user.is_staff or request.user.groups.filter(name='Admin').exists():
            return redirect('adminapp:dashboard')
        else:
            return redirect('user:user_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome, {user.first_name}!")
            
            # Redirect based on user role
            if user.is_staff or user.groups.filter(name='Admin').exists():
                return redirect('adminapp:dashboard')
            else:
                return redirect('user:user_dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    
    return render(request, 'Authapp/login.html')

def logout_view(request):
    """View for user logout"""
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('authapp:login')

def register_admin(request):
    """View for admin registration - should be restricted"""
    # This should only be accessible by superusers
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to access this page.")
        return redirect('authapp:login')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'Authapp/register_admin.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'Authapp/register_admin.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, 'Authapp/register_admin.html')
        
        # Create admin user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            is_staff=True
        )
        
        # Add to Admin group
        admin_group, created = Group.objects.get_or_create(name='Admin')
        user.groups.add(admin_group)
        
        messages.success(request, f"Admin account for {username} created successfully.")
        return redirect('adminapp:dashboard')
    
    return render(request, 'Authapp/register_admin.html')