from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from .forms import RegistrationForm, CustomLoginForm

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')
    
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your account has been created.')
            return redirect('dashboard_redirect')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')
    
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name}!')
                return redirect('dashboard_redirect')
            else:
                messages.error(request, 'Invalid email or password.')
        else:
            messages.error(request, 'Invalid email or password.')
    else:
        form = CustomLoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

@login_required
def dashboard_redirect(request):
    user = request.user
    if user.role == 'Student':
        return redirect('student_dashboard')
    elif user.role == 'Landlord':
        return redirect('landlord_dashboard')
    elif user.role == 'Admin':
        return redirect('admin_dashboard')
    else:
        return HttpResponseForbidden("Unknown role.")

@login_required
def student_dashboard(request):
    if request.user.role != 'Student':
        return HttpResponseForbidden("Access denied: This page is for Students only.")
    return render(request, 'accounts/student_dashboard.html')

@login_required
def landlord_dashboard(request):
    if request.user.role != 'Landlord':
        return HttpResponseForbidden("Access denied: This page is for Landlords only.")
    return render(request, 'accounts/landlord_dashboard.html')

@login_required
def admin_dashboard(request):
    if request.user.role != 'Admin':
        return HttpResponseForbidden("Access denied: This page is for Admins only.")
    return render(request, 'accounts/admin_dashboard.html')

@login_required
def profile_view(request):
    """View own profile"""
    user = request.user
    profile_data = {}

    if user.role == 'Student' and hasattr(user, 'student_profile'):
        profile_data = {
            'student_number': user.student_profile.student_number,
            'course': user.student_profile.course,
            'year_level': user.student_profile.year_level,
        }
    elif user.role == 'Landlord' and hasattr(user, 'landlord_profile'):
        profile_data = {
            'business_name': user.landlord_profile.business_name,
            'verification_status': user.landlord_profile.verification_status,
        }

    return render(request, 'accounts/profile.html', {
        'profile_user': user,
        'profile_data': profile_data,
    })

@login_required
def profile_edit(request):
    """Edit own profile """
    from .forms import ProfileUpdateForm # Import the form here
    
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('profile_view')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile_edit.html', {'form': form})