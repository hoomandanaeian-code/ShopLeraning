from django.urls import path
from .views import home_page, contact_page, about_page, product_detail_page, cart_page, checkout_page, product_page, \
    add_to_cart, remove_from_cart, update_cart, apply_discount

urlpatterns = [
    path('', home_page, name='home'),
    path('contact_us/', contact_page, name='contact'),
    path('about_us', about_page, name='about'),
    path('product', product_page, name='product'),
    path('detail_product/<int:pk>', product_detail_page, name='detail_product'),

    path('cart_page', cart_page, name='cart_page'),
    path('cart/add/<int:product_id>', add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:cart_item_id>', remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:product_id>', update_cart, name='update_cart'),
    path('apply_discount', apply_discount, name='apply_discount'),

    path('checkout', checkout_page, name='checkout'),
]
