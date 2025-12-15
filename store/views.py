from time import timezone
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.sessions.middleware import SessionMiddleware
from django.db.models import Q, F, Case, When, FloatField
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from payment.models import Cart, CartItem, PaymentMethod, ShippingMethod
from payment.services import get_payment_service
from store.forms import VoteSubmitForm, ContactUsSubmitForm, CheckoutForm
from store.models import Product, VoteProduct, BannerMain, SpecialProduct, Category, CategoryDiscount, Country, City, \
    Customer, Coupon
from django.utils import timezone
from store.services import create_order_item_from_cart, create_invoices_pending, create_transactions_pending, \
    check_stock
from store.utils import get_user_or_session


# Create your views here.
def home_page(request):
    now = timezone.now()
    categories = Category.objects.all()
    banners = BannerMain.objects.all()
    specials = SpecialProduct.objects.all().filter(
        quantity__gte=F('sold'),
        start_date__lt=now,
        end_date__gt=now
    )

    category_discount = CategoryDiscount.objects.all().filter(
        is_active=True,
        start_date__lt=now,
        end_date__gt=now
    )

    return render(request, 'main/home_store.html', {'banners': banners, 'specials': specials, 'categories': categories,
                                                    'category_discount': category_discount})


def contact_page(request):
    if request.method == 'POST':
        forms = ContactUsSubmitForm(request.POST)
        if forms.is_valid():
            forms.save()
            messages.success(request, 'Thank you for reaching out! Well get back to you as soon as possible.')
    return render(request, 'main/contact_us.html')


def about_page(request):
    return render(request, 'main/about_us.html')


def product_page(request):
    list_products = Product.objects.all()
    all_category = Category.objects.all()
    query = request.GET.get('q')
    query_min_price = request.GET.get('min_price')
    query_max_price = request.GET.get('max_price')

    category_query = request.GET.get('category')
    if category_query and category_query != 'all':
        list_products = list_products.filter(category=category_query)

    if query:
        list_products = list_products.filter(name__icontains=query)

    list_products = list_products.annotate(
        effective_price=Case(When(
            discount_price__gt=0, then=F('discount_price')),
            default=F('price'),
            output_field=FloatField()
        ))

    if query_min_price:
        list_products = list_products.filter(effective_price__gte=query_min_price)

    if query_max_price:
        list_products = list_products.filter(effective_price__lte=query_max_price)

    sorted_by = request.GET.get('sort_by')

    if sorted_by == 'price_asc':
        list_products = list_products.order_by('effective_price')

    elif sorted_by == 'price_desc':
        list_products = list_products.order_by('-effective_price')

    elif sorted_by == 'newest':
        list_products = list_products.order_by('-created_at')

    else:
        list_products = list_products.order_by('created_at')

    paginator = Paginator(list_products, 6)
    page_number = request.GET.get('page')

    try:
        products_page = paginator.page(page_number)
    except PageNotAnInteger:
        products_page = paginator.page(1)

    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)

    context = {
        'products': products_page,
        'current': query,
        'current_sort': sorted_by,
        'current_category': category_query,
        'all_category': all_category,
    }

    return render(request, 'main/products.html', context)


def product_detail_page(request, pk):
    product = get_object_or_404(Product, id=pk)
    if request.method == 'POST':
        forms = VoteSubmitForm(request.POST)
        if forms.is_valid():
            votes = forms.save(commit=False)
            votes.product = product
            votes.save()
            messages.success(request, 'Your review has been submitted.')

    votes = VoteProduct.objects.filter(
        Q(is_publish__exact=True, product_id__exact=product.id)
    )

    return render(request, 'main/detail_product.html',
                  {
                      'product': product,
                      'range': range(0, 3),
                      'votes': votes,
                  })


def cart_page(request):
    if request.user.is_authenticated:
        user = request.user
        session_key = None
    else:
        user = None
        session_key = request.session.session_key
        if session_key is None:
            request.session.create()
            session_key = request.session.session_key
    cart, created = Cart.objects.get_or_create(user=user, session_key=session_key)
    carts_items = cart.items.all()

    context = {
        'cart': cart,
        'carts_items': carts_items
    }

    return render(request, 'main/cart.html', context)


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)

    else:
        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()
        session_key = request.session.session_key

        cart, created = Cart.objects.get_or_create(session_key=session_key)

    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product,
                                                        price_item=product.get_final_price())
    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('cart_page')


def remove_from_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()
        session_key = request.session.session_key

        cart, created = Cart.objects.get_or_create(session_key=session_key)

    try:
        cart_item = CartItem.objects.get(cart=cart, product=product)
        cart_item.delete()
    except CartItem.DoesNotExist:
        pass

    return redirect('cart_page')


def update_cart(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        quantity = request.POST.get('quantity')

        check = check_stock(product, quantity)

        if check:
            user, session_key = get_user_or_session(request)
            cart, created = Cart.objects.get_or_create(user=user, session_key=session_key)
            cart_item = CartItem.objects.get(cart=cart, product=product)

            cart_item.quantity = quantity
            cart_item.save()

        else:
            messages.error(request, 'Not Stock Available.')

    return redirect('cart_page')


def apply_discount(request):
    if request.method == 'POST':
        discount_code = request.POST.get('discount_code')
        if not discount_code:
            messages.error(request, 'Please enter a coupon code.')
        else:
            try:
                coupon = Coupon.objects.get(code=discount_code, is_active=True)

                if coupon.is_valid():
                    user, session_key = get_user_or_session(request)

                    cart, created = Cart.objects.get_or_create(user=user, session_key=session_key)

                    cart_items = cart.items.all()

                    if not cart.has_applied_coupon:
                        for cart_item in cart_items:
                            coupon_discount = coupon.percentage
                            price = cart_item.price_item
                            price -= ((coupon_discount * price) / 100)
                            cart_item.price_item = price
                            cart_item.save()
                        messages.error(request, 'Successfully applied discount code.')
                        cart.has_applied_coupon = True
                        cart.save()
                        coupon.increment_use()
                    else:
                        messages.error(request, 'This code was use for this cart.')

            except Coupon.DoesNotExist:
                messages.error(request, 'Invalid Discount code.')

    return redirect('cart_page')


def checkout_page(request):
    if not request.user.is_authenticated:
        request.session['checkout_redirect'] = True
        return redirect('show_login')

    customer, created = Customer.objects.get_or_create(user=request.user)

    cart_model, created_cart = Cart.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = CheckoutForm(request.POST, customer=customer)
        if form.is_valid():
            order_model = form.save(commit=False)
            total_price = sum(item.get_total_price_item() for item in cart_model.items.all())
            order_model.total_price = total_price

            order_model.save()

            create_order_item_from_cart(cart_model, order_model)

            invoice = create_invoices_pending(order_model)

            transaction = create_transactions_pending(invoice, order_model)

            cart_model.delete()

            payment_method_identifier = order_model.payment_method.identifier
            gateway = get_payment_service(payment_method_identifier)

            callback_url = request.build_absolute_uri(reverse('payment_callback', args=[transaction.transaction_code]))

            redirect_url = gateway.initiate_payment(
                amount=transaction.amount,
                transaction_code=transaction.transaction_code,
                return_url=callback_url,
            )
            return redirect_url
        else:
            print(form.errors)

    country = Country.objects.all()
    city = City.objects.all()

    payment_methods = PaymentMethod.objects.all()
    shipping_methods = ShippingMethod.objects.all()

    context = {
        'country': country,
        'city': city,
        'payment_methods': payment_methods,
        'shipping_methods': shipping_methods,
        'cart_model': cart_model,
        'cart_items': cart_model.items.all(),
    }

    return render(request, 'main/checkout_page.html', context)


def test(request):
    return render(request, 'dashboard_admin/base/base_dashboard_admin.html')
