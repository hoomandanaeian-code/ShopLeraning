from django.contrib import messages
from django.db.models import Sum
from payment.models import Transaction
from user_dashboard.forms import UserForm, PasswordForm
from users.decorator import PersonUserRequiredMixin
from django.contrib.auth import logout
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView
from store.models import Order, Customer
from store.utils import get_tuple_status
from django.contrib.auth.decorators import login_required
from users.models import PersonUser
from django.contrib.auth import update_session_auth_hash


# @ sync_to_async
# @ await


def get_transactions_sum(user):
    customer, created = Customer.objects.get_or_create(user=user)
    trans = Transaction.objects.filter(
        status='complete',
        invoice__order__customer=customer
    ).aggregate(total_amount=Sum('amount'))['total_amount']

    return trans or 0


def sum_orders(user):
    customer, created = Customer.objects.get_or_create(user=user)
    return Order.objects.filter(customer=customer).count()


def get_orders_users(user):
    orders = Order.objects.filter(customer__user=user)
    return orders

@login_required(login_url='show_login')
def dashboard_user(request):
    date_join = request.user.date_joined

    transaction_sum = get_transactions_sum(request.user)

    sum_order = sum_orders(request.user)

    list_orders = get_orders_users(request.user)

    context = {
        'date_join': date_join,
        'transaction_sum': transaction_sum,
        'sum_orders': sum_order,
        'list_orders': list_orders,
    }
    return render(request, 'dashboard_user/dashboard.html', context)


@login_required(login_url='show_login')
def sign_out_user(request):
    logout(request)
    return redirect('home')


class DetailOrderView(PersonUserRequiredMixin, DetailView):
    model = Order
    template_name = 'dashboard_user/detail_order_show_user.html'
    context_object_name = 'order'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        order = self.get_object()
        context['order_invoices'] = order.invoices.all()
        context['order_details'] = order.detail.all()
        return context


class ListOrders(PersonUserRequiredMixin, ListView):
    model = Order
    template_name = 'dashboard_user/order_management.html'
    paginate_by = 5
    context_object_name = 'orders'

    def get_queryset(self):
        customer, created = Customer.objects.get_or_create(user=self.request.user)
        return Order.objects.filter(customer=customer)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['choices'] = get_tuple_status()
        return context


@login_required(login_url='show_login')
def profile_user_show(request):
    user_instant = get_object_or_404(PersonUser, id=request.user.id)
    if request.method == 'POST':

        forms = UserForm(request.POST, instance=user_instant)
        if forms.is_valid():
            forms.save()
    else:
        forms = UserForm(instance=user_instant)
    return render(request, 'dashboard_user/profile.html', {'forms': forms})


@login_required(login_url='show_login')
def change_profile_new_password(request):
    user_instant = get_object_or_404(PersonUser, id=request.user.id)
    if request.method == 'POST':
        forms = PasswordForm(request.POST)
        if forms.is_valid():
            new_password = forms.cleaned_data['new_password']
            user = request.user
            user.set_password(new_password)
            user.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated.')
        else:
            messages.error(request, 'Please correct the password!')

    return redirect('profile_user_show')

#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
# def change_profile(request):
#     user_instant = get_object_or_404(PersonUser, id=request.user.id)
#     if request.method == 'POST':
#
#         forms = UserForm(request.POST, instance=user_instant)
#         if forms.is_valid():
#             forms.save()
#     else:
#         forms = UserForm(instance=user_instant)
#     return render(request, 'dashboard_user/profile.html', {'forms': forms})
