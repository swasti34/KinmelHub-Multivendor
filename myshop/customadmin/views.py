from django.shortcuts import render

from django.views import View
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login
from .models import CustomUser  # Adjust import as needed

class adminLog_in(View):
    def get(self, request):
        if request.user.is_authenticated:
            if request.user.is_staff or request.user.is_superuser:
                return redirect('adminbase')  # Or 'admin:index' for default Django admin
            return redirect('index')
        return render(request, 'auth/log_in.html')

    def post(self, request):
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            messages.error(request, "Please enter both username and password.")
            return redirect('log_in')

        if not CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username does not exist!")
            return redirect('log_in')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if not user.is_active:
                messages.error(request, "This account is disabled.")
                return redirect('log_in')

            login(request, user)

            if user.is_staff or user.is_superuser:
                # Redirect to custom admin dashboard or Django admin dashboard
                return redirect('adminbase')  # or redirect('admin:index')

            # Redirect normal users to homepage
            return redirect('index')

        else:
            messages.error(request, "Invalid password!")
            return redirect('log_in')

