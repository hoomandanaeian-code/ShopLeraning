from django.urls import path
from user_dashboard.views import dashboard_user, sign_out_user, order_management

urlpatterns = [
    path('dashboard_user', dashboard_user, name='dashboard_user'),
    path('sign_out', sign_out_user, name='sign_out_user'),
    path('order_management', order_management, name='order_management_user'),
]
