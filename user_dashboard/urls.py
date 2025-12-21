from django.urls import path
from user_dashboard.views import dashboard_user, sign_out_user, ListOrders, DetailOrderView, profile_user_show, \
    change_profile_new_password

urlpatterns = [
    path('', dashboard_user, name='dashboard_user'),
    path('sign_out', sign_out_user, name='sign_out_user'),
    path('order_management', ListOrders.as_view(), name='order_management_user'),
    path('detail_order_show_user/<int:pk>', DetailOrderView.as_view(), name='detail_order_show_user'),
    path('profile_user_show', profile_user_show, name='profile_user_show'),
    path('change_profile_new_password', change_profile_new_password, name='change_profile_new_password'),
]
