from django.contrib.auth import logout
from django.shortcuts import render, redirect
from django.views.generic import ListView, DetailView
from store.models import Order, Customer
from store.utils import get_tuple_status
from django.contrib.auth.mixins import LoginRequiredMixin


def dashboard_user(request):
    return render(request, 'dashboard_user/dashboard.html')


def sign_out_user(request):
    logout(request)
    return redirect('home')


class ListOrders(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'dashboard_user/order_management.html'
    paginate_by = 10
    context_object_name = 'orders'

    def get_queryset(self):
        customer, created = Customer.objects.get_or_create(user=self.request.user)
        return Order.objects.filter(customer=customer)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['choices'] = get_tuple_status()
        return context


class DetailOrderView(DetailView):
    model = Order
    template_name = 'dashboard_user/detail_order_show_user.html'
    context_object_name = 'order'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        order = self.get_object()
        context['order_invoices'] = order.invoices.all()
        context['order_details'] = order.detail.all()
        return context
