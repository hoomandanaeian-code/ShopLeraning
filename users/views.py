from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, \
    PasswordResetCompleteView
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.urls import reverse_lazy
from users.forms import RegisterForm
from users.models import PersonUser
from users.utils import checkout_redirect_done, merge_session_cart_to_user, get_role_user, redirect_user_dashboard


def show_register(request):
    role = get_role_user(request.user)
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = PersonUser.objects.create_user(
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                phone_number=form.cleaned_data['phone_number'])
            session_before = request.session.session_key
            login(request, user)
            merge_session_cart_to_user(request, user, session_before)
            checkout_redirect_done(request)
            messages.error(request, 'Email or Password is Wrong')
            # return redirect('dashboard_admin')
            return redirect_user_dashboard(request, role)
    else:
        form = RegisterForm()

    return render(request, 'main/register.html', {'form': form})


def show_login(request):
    role = get_role_user(request.user)

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)
        if user is not None:
            session_before = request.session.session_key
            login(request, user)
            merge_session_cart_to_user(request, user, session_before)
            checkout_redirect_done(request)

            return redirect_user_dashboard(request, role)

            # return redirect('dashboard_admin')
        else:
            messages.error(request, 'Email or Password is Wrong')

    return redirect_user_dashboard(request, role)


class CustomPasswordResetView(PasswordResetView):
    template_name = 'main/forget/forget_password.html'
    email_template_name = 'main/forget/email_template.html'
    success_url = reverse_lazy('forget_password_done')
    form_class = PasswordResetForm


class CustomPasswordResetDone(PasswordResetDoneView):
    template_name = 'main/forget/forget_password_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'main/forget/password_confirm.html'
    success_url = reverse_lazy('forget_password_reset_done')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'main/forget/password_reset_complete.html'
