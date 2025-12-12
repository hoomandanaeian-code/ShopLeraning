from django.contrib.auth import logout
from django.shortcuts import render, redirect


def dashboard_user(request):
    return render(request, 'dashboard_user/dashboard.html')


def sign_out_user(request):
    logout(request)
    return redirect('home')


def order_management(request):
    return render(request,'dashboard_user/order_management.html')