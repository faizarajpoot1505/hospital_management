from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from .forms import CustomUserCreationForm, CustomUserLoginForm
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from .models import CustomUser
from django.contrib.auth import get_user_model

User = get_user_model()

# Create your views here.
def login_view(request):
    error = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        #  Safe authentication
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('role_redirect')
        else:
            error = "Invalid username or password"

    return render(request, 'users/login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('login')


def signup_view(request):
    error = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')

        if User.objects.filter(username=username).exists():
            error = "Username already exists"
        else:
            user = User.objects.create_user(
                username=username,
                password=password
            )
            user.role = role
            user.save()

            return redirect('login')

    return render(request, 'users/signup.html', {'error': error})


@login_required
def role_redirect(request):

    if request.user.role == 'doctor':
        return redirect('doctor_appointments')

    elif request.user.role == 'patient':
        return redirect('patient_dashboard')
    else:
        return redirect('login')

    
def doctor_dashboard(request):
    return HttpResponse("Doctor Dashboard")

def patient_dashboard(request):
    return HttpResponse("Patient Dashboard")



