from django.http import HttpResponseRedirect
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django import forms
from django.contrib.auth.models import User
from .models import UserProfile, Preferences


class CustomUserCreationForm(forms.ModelForm):
    """Custom registration form with additional fields"""
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
    
    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists")
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


def index(request):
    """User dashboard - redirect to login if not authenticated"""
    if not request.user.is_authenticated:
        return redirect('login')
    return redirect('dashboard')


# def register(request):
#     """User registration with form validation"""
#     if request.user.is_authenticated:
#         return redirect('dashboard')
    
#     if request.method == 'POST':
#         form = CustomUserCreationForm(request.POST)
#         if form.is_valid():
#             user = form.save()
#             # Create linked profile and preferences automatically
#             UserProfile.objects.get_or_create(user=user)
#             Preferences.objects.get_or_create(user=user)
#             messages.success(request, 'Account created successfully! Please log in.')
#             return redirect('login')
#         else:
#             # Form will display errors automatically
#             pass
#     else:
#         form = CustomUserCreationForm()
    
#     return render(request, 'users/register.html', {'form': form})

def register(request):
    """User registration with form validation"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    # Clear any lingering messages (e.g., from login/logout)
    storage = messages.get_messages(request)
    for _ in storage:
        pass

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.get_or_create(user=user)
            Preferences.objects.get_or_create(user=user)
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    """User login with proper error handling"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            # Redirect to next page if specified, otherwise dashboard
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'users/login.html')


@login_required
def logout_view(request):
    """User logout"""
    logout(request)
    messages.info(request, 'You have been logged out successfully')
    return redirect('login')


@login_required
def profile(request):
    from flight.models import UserProfile
    """User profile page with preferences"""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    preferences, _ = Preferences.objects.get_or_create(user=request.user)
   
    
    # Get or create user profile
    # profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        # Update profile
        profile.phone = request.POST.get('phone', '')
        profile.passport_number = request.POST.get('passport_number', '')
        profile.frequent_flyer_number = request.POST.get('frequent_flyer_number', '')
        
        # Update user info
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        
        profile.save()
        request.user.save()

        # Update preferences if present
        if 'seat_preference' in request.POST:
            preferences.seat_preference = request.POST.get('seat_preference')
        if 'meal_preference' in request.POST:
            preferences.meal_preference = request.POST.get('meal_preference')
        preferences.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    return render(request, 'users/profile.html', {
        'profile': profile,
        'preferences': preferences
        })


@login_required
def change_password(request):
    """Allow user to change password"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # keep user logged in
            messages.success(request, 'Your password was updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'users/change_password.html', {'form': form})