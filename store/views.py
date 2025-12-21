from time import timezone
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.sessions.middleware import SessionMiddleware
from django.db.models import Q, F, Case, When, FloatField
from django.shortcuts import render, get_object_or_404
from payment.models import Cart, CartItem, PaymentMethod, ShippingMethod

from store.forms import VoteSubmitForm, ContactUsSubmitForm, CheckoutForm
from store.models import Product, VoteProduct, BannerMain, SpecialProduct, Category, CategoryDiscount, Country, City, \
    Customer, Coupon
from django.utils import timezone
from store.services import check_stock, init_checkout_cart, init_checkout_payment_cart, cart_items_is_empty
from store.utils import get_user_or_session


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

    return render(request, 'main/home_store.html', {
        'banners': banners,
        'specials': specials,
        'categories': categories,
        'category_discount': category_discount
    })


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
                                                        price_item=product.get_final_price(None))

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('cart_page')


def remove_from_cart(request, cart_item_id):
    cart_item = get_object_or_404(CartItem, id=cart_item_id)
    cart_item.delete()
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

    cart_model, created_cart = Cart.objects.get_or_create(user=request.user)

    try:
        cart_items_is_empty(cart_model)
    except ValueError :
        return redirect('cart_page')

    customer, created = Customer.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = CheckoutForm(request.POST, customer=customer)
        if form.is_valid():
            # Create Order, Invoice, Transaction
            try:
                order_model, invoice, transaction_model = init_checkout_cart(form, cart_model)
                # Gateway
                redirect_url = init_checkout_payment_cart(request, order_model, transaction_model)
                return redirect_url

            except ValueError :
                redirect('cart_page')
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
