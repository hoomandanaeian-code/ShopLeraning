import os
from admin_dashboard.decorator import is_superuser_required, SuperUserRequiredMixin
from admin_dashboard.forms import OrderStatusForm, CategoryForm, ProductForm, BannerForm, SpecialProductsForm, \
    CouponForm, CategoryDiscountForm, ProductDiscountForm, AdminForm, PasswordAdminForm
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, FormView
from store.models import Order, Customer, VoteProduct, ContactUs, Category, Product, BannerMain, SettingSite, \
    SpecialProduct, Coupon, CategoryDiscount, ProductDiscount
from store.utils import get_tuple_status, STATUS_CHOICE, display_status
from users.models import PersonUser
from admin_dashboard.utils import get_total_product, get_total_members, get_total_orders, get_list_orders


@is_superuser_required
def sign_out_admin(request):
    logout(request)
    return redirect('home')

@is_superuser_required
def dashboard_admin(request):
    total_product = get_total_product()
    total_orders = get_total_orders()
    total_members = get_total_members()
    list_orders = get_list_orders()
    context = {
        'total_product': total_product,
        'total_members': total_members,
        'total_orders': total_orders,
        'list_orders': list_orders,
    }

    return render(request, 'dashboard_admin/dashboard_main.html', context)


# ------------------------------------------------------------------------------------------------


class ListUsers(SuperUserRequiredMixin, ListView):
    model = PersonUser
    template_name = 'dashboard_admin/list_users.html'
    paginate_by = 10
    context_object_name = 'users'


# ------------------------------------------------------------------------------------------------

class ListOrders(SuperUserRequiredMixin, ListView):
    model = Order
    template_name = 'dashboard_admin/all_orders_site.html'
    paginate_by = 5
    context_object_name = 'orders'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['choices'] = get_tuple_status()
        return context


@is_superuser_required
def update_order_status(request):
    if request.method == 'POST':
        form = OrderStatusForm(request.POST)
        if form.is_valid():
            order_id = form.cleaned_data['order_id']
            status = form.cleaned_data['status']

            order = get_object_or_404(Order, id=order_id)
            order.status = status
            order.save()

    return redirect('all_orders_site')


class DetailOrderView(SuperUserRequiredMixin, DetailView):
    model = Order
    template_name = 'dashboard_admin/detail_order.html'
    context_object_name = 'order'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        order = self.get_object()
        context['order_invoices'] = order.invoices.all()
        context['order_details'] = order.detail.all()
        return context


# ------------------------------------------------------------------------------------------------
@is_superuser_required
def search_customers(request):
    if request.method == 'GET':
        query = request.GET.get('q', '')
        customers = Customer.objects.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query)
        ).values('id', 'user__first_name', 'user__last_name', 'user__email')[:10]

        result = [
            {
                'id': customer['id'],
                'text': f"{customer['user__first_name']} {customer['user__last_name']}"
            }
            for customer in customers
        ]
        return JsonResponse(result, safe=False)


@is_superuser_required
def search_product_item(request):
    if request.method == 'GET':
        query = request.GET.get('q', '')
        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        ).values('id', 'name', 'description', 'price')

        result = [
            {
                'id': product['id'],
                'text': f" {product['name']}   --    {product['price']}"
            }
            for product in products
        ]
        return JsonResponse(result, safe=False)


# ------------------------------------------------------------------------------------------------

@is_superuser_required
def new_orders_site(request):
    if request.method == 'POST':
        customer_id = request.POST.get('customer')
        order_notes = request.POST.get('note')
        status = request.POST.get('status')
        is_paid = request.POST.get('is_paid')
        manual = False
        order_items = request.POST.getlist('order_item[]')
        if not customer_id:
            messages.error(request, 'Please enter a customer')
        if not order_items:
            messages.error(request, 'Please enter a order item')

        is_paid = True if is_paid == 'Yes' else False
        print(f"Status: {status}  *** {display_status(status)} ")

        try:
            customer = Customer.objects.get(id=customer_id)
            Order.objects.create(
                customer=customer,
                note=order_notes,
                status=status,
                is_paid=is_paid,
                method_auto=manual
            )

        except ValueError as e:
            print(e)

    statuses = STATUS_CHOICE
    return render(request, 'dashboard_admin/new_orders_site.html', context={'statuses': statuses})


# ------------------------------------------------------------------------------------------------


class InboxManager(SuperUserRequiredMixin, ListView):
    paginate_by = 4
    context_object_name = 'inboxes'
    model = ContactUs
    template_name = 'dashboard_admin/inbox_show.html'


# ------------------------------------------------------------------------------------------------

class VoteManager(SuperUserRequiredMixin, ListView):
    paginate_by = 10
    context_object_name = 'votes'
    model = VoteProduct
    template_name = 'dashboard_admin/vote_manager.html'


@is_superuser_required
def change_publish_vote(request, pk):
    vote = get_object_or_404(VoteProduct, pk=pk)
    vote.is_publish = not vote.is_publish
    vote.save()
    print(vote.name)
    return redirect('vote_manager')


# ------------------------------------------------------------------------------------------------


class BannerManagement(SuperUserRequiredMixin, ListView, FormView):
    context_object_name = 'banners'
    model = BannerMain
    form_class = BannerForm
    template_name = 'dashboard_admin/new_banner_site.html'
    success_url = reverse_lazy('banner_management')

    def get_context_data(self, *, object_list=None, **kwargs):
        context = super().get_context_data(**kwargs)
        context['forms'] = self.get_form()
        return context

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)

    def post(self, request, *args, **kwargs):
        forms = self.get_form()
        if forms.is_valid():
            return self.form_valid(forms)
        else:
            return self.form_invalid(forms)


@is_superuser_required
def delete_banner(request, pk):
    banner = get_object_or_404(BannerMain, id=pk)
    banner.delete()
    return redirect('banner_management')


# ------------------------------------------------------------------------------------------------

class CategoryList(SuperUserRequiredMixin, ListView):
    paginate_by = 10
    context_object_name = 'all_category'
    model = Category
    template_name = 'dashboard_admin/category_list.html'


@is_superuser_required
def category_add(request, id=None):
    if id:
        category_object = get_object_or_404(Category, id=id)
    else:
        category_object = None

    all_category = Category.objects.all()
    if request.method == 'POST':
        forms = CategoryForm(request.POST, request.FILES, instance=category_object)
        if forms.is_valid():
            forms.save()
            messages.success(request, 'Category Save successfully')
            forms = CategoryForm()
        else:
            messages.error(request, 'Category fail to add')
    else:
        forms = CategoryForm(instance=category_object)
    return render(request, 'dashboard_admin/category_add.html', {'all_category': all_category, 'forms': forms})


@is_superuser_required
def category_delete(request, pk):
    category = get_object_or_404(Category, id=pk)
    if category.image:
        file_path = os.path.join(settings.MEDIA_ROOT, str(category.image))
        if os.path.exists(file_path):
            os.remove(file_path)
    category.delete()
    return redirect('category_list')


# ------------------------------------------------------------------------------------------------
class ProductList(SuperUserRequiredMixin, ListView):
    paginate_by = 10
    context_object_name = 'products'
    model = Product
    template_name = 'dashboard_admin/product_list.html'


@is_superuser_required
def product_add(request, id=None):
    category = Category.objects.all()
    if id:
        product_object = get_object_or_404(Product, id=id)
    else:
        product_object = None

    if request.method == 'POST':
        forms = ProductForm(request.POST, request.FILES, instance=product_object)
        if forms.is_valid():
            forms.save()
            messages.success(request, 'Product Save successfully')
            forms = ProductForm()
        else:
            messages.error(request, 'Product fail to add')
    else:
        forms = ProductForm(instance=product_object)
    return render(request, 'dashboard_admin/product_add.html', {'category': category, 'forms': forms})


@is_superuser_required
def delete_product(request, pk):
    product = get_object_or_404(Product, id=pk)
    if product.image:
        file_path = os.path.join(settings.MEDIA_ROOT, str(product.image))
        if os.path.exists(file_path):
            os.remove(file_path)
    product.delete()
    return redirect('product_list')


# ------------------------------------------------------------------------------------------------
@is_superuser_required
def special_products(request):
    special = SpecialProduct.objects.all()
    if request.method == 'POST':
        forms = SpecialProductsForm(request.POST)
        if forms.is_valid():
            forms.save()
        else:
            print(forms.errors)
    return render(request, 'dashboard_admin/special_products.html', {'special': special})


@is_superuser_required
def delete_special_product(request, pk):
    special = get_object_or_404(SpecialProduct, id=pk)
    special.delete()
    return redirect('special_product')


# ------------------------------------------------------------------------------------------------

@is_superuser_required
def get_coupon(request):
    coupons = Coupon.objects.all()
    edit_id = request.GET.get('edit')
    edit_instance = None
    if edit_id:
        edit_instance = get_object_or_404(Coupon, id=edit_id)

    if request.method == 'POST':
        if edit_instance:
            forms = CouponForm(request.POST, instance=edit_instance)
        else:
            forms = CouponForm(request.POST)

        if forms.is_valid():
            forms.save()
            messages.success(request, 'Coupon Save successfully')
            forms = CouponForm()
        else:
            messages.error(request, 'Coupon fail to add')
    else:
        forms = CouponForm(instance=edit_instance) if edit_instance else CouponForm()
    return render(request, 'dashboard_admin/coupon.html', {'coupons': coupons, 'forms': forms})


@is_superuser_required
def coupon_delete(request, pk):
    coupons = get_object_or_404(Coupon, id=pk)
    coupons.delete()
    return redirect('get_coupon')


# ------------------------------------------------------------------------------------------------

@is_superuser_required
def setting_admin(request):
    settings = SettingSite.objects.all()
    if request.method == 'POST':
        for key, value in request.POST.items():
            if key.startswith("settings"):
                setting_id = key.split("[")[1].split("]")[0]
                try:
                    setting = SettingSite.objects.get(id=setting_id)
                    setting.value = value
                    setting.save()
                except SettingSite.DoesNotExist:
                    messages.error(request, f'setting with ID {setting_id} not found')

        messages.success(request, 'Settings update successfully')

    return render(request, 'dashboard_admin/setting_admin.html', {'settings': settings})


@is_superuser_required
def create_default_setting(request):
    try:
        SettingSite.objects.create(key='site_name', value='').save()
        SettingSite.objects.create(key='site_description', value='').save()
        SettingSite.objects.create(key='site_logo', value='').save()
        SettingSite.objects.create(key='contact_email', value='').save()
        SettingSite.objects.create(key='social_links', value='').save()

    except Exception as e:
        print('created')
    return redirect('setting_admin')


# ------------------------------------------------------------------------------------------------
@is_superuser_required
def category_discount(request):
    categories = Category.objects.all()
    edit_id = request.GET.get('edit')
    edit_instance = None
    if edit_id:
        edit_instance = get_object_or_404(CategoryDiscount, id=edit_id)

    category_discount = CategoryDiscount.objects.all()
    if request.method == 'POST':
        if edit_instance:
            forms = CategoryDiscountForm(request.POST, instance=edit_instance)
        else:
            forms = CategoryDiscountForm(request.POST)

        if forms.is_valid():
            forms.save()
        else:
            print(forms.errors)
    else:
        forms = CategoryDiscountForm(instance=edit_instance) if edit_instance else CategoryDiscountForm()

    return render(request, 'dashboard_admin/category_discount.html',
                  {'categories': categories, 'category_discount': category_discount, 'forms': forms})


@is_superuser_required
def category_discount_delete(request, pk):
    c_d = get_object_or_404(CategoryDiscount, id=pk)
    c_d.delete()
    return redirect('category_discount')


# ------------------------------------------------------------------------------------------------
@is_superuser_required
def product_discount(request):
    products = Product.objects.all()
    product_discount = ProductDiscount.objects.all()
    edit_id = request.GET.get('edit')
    edit_instance = None
    if edit_id:
        edit_instance = get_object_or_404(ProductDiscount, id=edit_id)

    if request.method == 'POST':
        if edit_instance:
            forms = ProductDiscountForm(request.POST, instance=edit_instance)
        else:
            forms = ProductDiscountForm(request.POST)

        if forms.is_valid():
            forms.save()
        else:
            forms = ProductDiscountForm()
    else:
        forms = ProductDiscountForm(instance=edit_instance) if edit_instance else ProductDiscountForm()

    return render(request, 'dashboard_admin/product_discount.html',
                  {'products': products, 'product_discount': product_discount, 'forms': forms})


@is_superuser_required
def product_discount_delete(request, pk):
    p_d = get_object_or_404(ProductDiscount, id=pk)
    p_d.delete()
    return redirect('product_discount')


# ------------------------------------------------------------------------------------------------

@login_required(login_url='show_login')
def profile_admin_show(request):
    user_instant = get_object_or_404(PersonUser, id=request.user.id)
    if request.method == 'POST':

        forms = AdminForm(request.POST, instance=user_instant)
        if forms.is_valid():
            forms.save()
    else:
        forms = AdminForm(instance=user_instant)
    return render(request, 'dashboard_admin/profile_admin.html', {'forms': forms})


@login_required(login_url='show_login')
def change_profile_admin_new_password(request):
    user_instant = get_object_or_404(PersonUser, id=request.user.id)
    if request.method == 'POST':
        forms = PasswordAdminForm(request.POST)
        if forms.is_valid():
            new_password = forms.cleaned_data['new_password']
            user = request.user
            user.set_password(new_password)
            user.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated.')
        else:
            messages.error(request, 'Please correct the password!')

    return redirect('profile_admin_show')
