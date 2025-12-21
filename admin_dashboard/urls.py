from django.urls import path
from .views import dashboard_admin, new_orders_site, InboxManager, VoteManager, \
    sign_out_admin, category_add, CategoryList, product_add, ProductList, setting_admin, ListUsers, \
    ListOrders, DetailOrderView, update_order_status, search_customers, change_publish_vote, category_delete, \
    delete_product, delete_banner, BannerManagement, create_default_setting, special_products, search_product_item, \
    delete_special_product, get_coupon, coupon_delete, category_discount_delete, category_discount, product_discount, \
    product_discount_delete, profile_admin_show, change_profile_admin_new_password

urlpatterns = [
    path('', dashboard_admin, name='dashboard_admin'),
    path('list_users', ListUsers.as_view(), name='list_users'),
    # --------------------------------------------------------------------------------------

    # ------------------------------------------- Start Order -------------------------------------------
    path('all_orders_site', ListOrders.as_view(), name='all_orders_site'),
    path('detail_order_show/<int:pk>', DetailOrderView.as_view(), name='detail_order_show'),
    path('order_status_update', update_order_status, name='order_status_update'),
    path('new_orders_site', new_orders_site, name='new_orders_site'),
    #     # ------------------------------------------- End Order -------------------------------------------

    # ------------------------------------------- Start Inbox -------------------------------------------
    path('inbox_manager', InboxManager.as_view(), name='inbox_manager'),
    # ------------------------------------------- End Inbox -------------------------------------------

    # ------------------------------------------- Start Vote -------------------------------------------
    path('vote_manager', VoteManager.as_view(), name='vote_manager'),
    path('change_publish_vote/<int:pk>', change_publish_vote, name='change_publish_vote'),
    # ------------------------------------------- End Vote -------------------------------------------

    # ------------------------------------------- Start Sign -------------------------------------------
    path('sign_out', sign_out_admin, name='sign_out_admin'),
    # ------------------------------------------- End Sign -------------------------------------------

    # ------------------------------------------- Start Banner -------------------------------------------
    path('new_banner', BannerManagement.as_view(), name='banner_management'),
    path('delete_banner/<int:pk>', delete_banner, name='delete_banner'),
    # ------------------------------------------- End Banner -------------------------------------------

    # ------------------------------------------- Start Category -------------------------------------------
    path('category_add/<int:id>', category_add, name='category_edit'),
    path('category_add', category_add, name='category_add'),
    path('category_list', CategoryList.as_view(), name='category_list'),
    path('category_delete/<int:pk>', category_delete, name='category_delete'),
    # ------------------------------------------- End Category -------------------------------------------

    # ------------------------------------------- Start Product -------------------------------------------
    path('product_add/<int:id>', product_add, name='product_edit'),
    path('product_add', product_add, name='product_add'),
    path('product_list', ProductList.as_view(), name='product_list'),
    path('delete_product/<int:pk>', delete_product, name='delete_product'),
    # ------------------------------------------- End Product -------------------------------------------

    # ------------------------------------------- Start Special -------------------------------------------
    path('special_products', special_products, name='special_product'),
    path('delete_special_product/<int:pk>', delete_special_product, name='delete_special_product'),
    # ------------------------------------------- End Special -------------------------------------------

    # ------------------------------------------- Start Setting -------------------------------------------
    path('setting_admin', setting_admin, name='setting_admin'),
    path('create_default_setting', create_default_setting, name='create_default_setting'),
    # ------------------------------------------- End Setting -------------------------------------------

    # ------------------------------------------- Start Coupon -------------------------------------------
    path('get_coupon', get_coupon, name='get_coupon'),
    path('coupon_delete/<int:pk>', coupon_delete, name='coupon_delete'),
    # ------------------------------------------- End Coupon -------------------------------------------

    # ------------------------------------------- Start category_discount -------------------------------------------
    path('category_discount', category_discount, name='category_discount'),
    path('category_discount_edit/<int:pk>', category_discount, name='category_discount_edit'),
    path('category_discount_delete/<int:pk>', category_discount_delete, name='category_discount_delete'),
    # ------------------------------------------- End category_discount -------------------------------------------

    # ------------------------------------------- Start product_discount -------------------------------------------
    path('product_discount', product_discount, name='product_discount'),
    path('product_discount_delete/<int:pk>', product_discount_delete, name='product_discount_delete'),
    # ------------------------------------------- End category_discount -------------------------------------------

    # ------------------------------------------- Start Search -------------------------------------------
    path('search_customers', search_customers, name='search_customers'),
    path('search_product_item', search_product_item, name='search_product_item'),
    # ------------------------------------------- End Search -------------------------------------------
    path('profile_admin_show', profile_admin_show, name='profile_admin_show'),
    path('change_profile_admin_new_password', change_profile_admin_new_password, name='change_profile_admin_new_password'),

]
