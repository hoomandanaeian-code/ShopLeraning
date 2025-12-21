from store.models import Product, Order
from users.models import PersonUser


def get_total_product():
    return Product.objects.all().count()


def get_total_orders():
    return Order.objects.all().count()


def get_total_members():
    cus = PersonUser.objects.filter(is_staff=False).count()
    return cus


def get_list_orders():
    return Order.objects.order_by('-id')[:5]

# Emkan Error
