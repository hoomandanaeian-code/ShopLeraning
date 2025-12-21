from functools import wraps

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def is_superuser_required(func):
    @wraps(func)
    def wrap(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('show_login')
        if not request.user.is_superuser:
            raise PermissionDenied("You are not permission")

        return func(request, *args, **kwargs)

    return wrap


class SuperUserRequiredMixin(LoginRequiredMixin):
    login_url = 'show_login'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('show_login')

        if not request.user.is_superuser:
            raise PermissionDenied("You are not permission")

        return super().dispatch(request, *args, **kwargs)
