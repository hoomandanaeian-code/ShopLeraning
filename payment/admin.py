from django.contrib import admin
from payment.models import PaymentMethod, ShippingMethod


@admin.register(PaymentMethod)
class OrderAdmin(admin.ModelAdmin):
    list_per_page = 4
    

@admin.register(ShippingMethod)
class OrderAdmin(admin.ModelAdmin):
    list_per_page = 4
