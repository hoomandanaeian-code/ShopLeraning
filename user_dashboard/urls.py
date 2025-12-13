from django.urls import path
from user_dashboard.views import dashboard_user, sign_out_user, ListOrders, DetailOrderView

urlpatterns = [
    path('dashboard_user', dashboard_user, name='dashboard_user'),
    path('sign_out', sign_out_user, name='sign_out_user'),
    path('order_management', ListOrders.as_view(), name='order_management_user'),
    path('detail_order_show_user/<int:pk>', DetailOrderView.as_view(), name='detail_order_show_user'),
]
