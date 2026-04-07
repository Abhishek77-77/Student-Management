from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

def user_login(request):
    # If user is already logged in and is not staff, redirect to user dashboard
    if request.user.is_authenticated and not request.user.is_staff:
        return redirect(reverse('auth:user_dashboard'))
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None and not user.is_staff:
            login(request, user)
            return redirect(reverse('auth:user_dashboard'))
        else:
            messages.error(request, 'Invalid username or password for user account.')
    
    return render(request, 'auth/user_login.html')

def admin_login(request):
    # If user is already logged in and is staff, redirect to admin dashboard
    if request.user.is_authenticated and request.user.is_staff:
        # Change from 'auth:admin_dashboard' to 'adminapp:admin_dashboard'
        return redirect(reverse('adminapp:admin_dashboard'))
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_staff:
            login(request, user)
            # Change from 'auth:admin_dashboard' to 'adminapp:admin_dashboard'
            return redirect(reverse('adminapp:admin_dashboard'))
        else:
            messages.error(request, 'Invalid username or password for admin account.')
    
    return render(request, 'auth/admin_login.html')

def user_dashboard(request):
    if not request.user.is_authenticated or request.user.is_staff:
        return redirect(reverse('auth:user_login'))
    return render(request, 'auth/user_dashboard.html')

def admin_dashboard(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect(reverse('auth:admin_login'))
    # Change to redirect to the adminapp dashboard instead of rendering a template
    return redirect(reverse('adminapp:admin_dashboard'))

def logout_view(request):
    """
    Log out the current user and redirect to the home page.
    """
    logout(request)
    # Change this if it's redirecting to 'logout' or if 'home' doesn't exist
    return redirect('auth:login')  # Use 'auth:login' instead of 'home'

def login_view(request):
    """
    Main login view that shows the login choice page
    """
    # If user is already logged in, redirect to appropriate dashboard
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect(reverse('adminapp:admin_dashboard'))
        else:
            return redirect(reverse('auth:user_dashboard'))
    
    # Otherwise show the login choice page
    return render(request, 'auth/login.html')