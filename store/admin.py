from django.contrib import admin
from store.models import Product, Category, Order, Customer, OrderItem, Country, City


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_per_page = 4
    list_display = ('name', 'slug')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_per_page = 4
    list_display = ('name', 'slug')


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_per_page = 4


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_per_page = 4


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_per_page = 4


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_per_page = 4


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_per_page = 4
