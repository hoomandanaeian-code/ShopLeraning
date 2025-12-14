from django.shortcuts import get_object_or_404
from django.utils import timezone
from payment.models import Transaction
from store.models import InVoice, OrderItem, Product
from store.signals import generate_unique_invoice_number, generate_unique_transaction_invoice_number


def create_invoices_pending(order):
    invoice = InVoice.objects.create(
        invoice_number=generate_unique_invoice_number(order.id),
        order=order,
        amount=order.total_price,
        status='pending',
        expired_at=timezone.now() + timezone.timedelta(hours=24)
    )
    return invoice


def create_transactions_pending(invoice, order_model):
    transaction = Transaction.objects.create(
        invoice=invoice,
        amount=invoice.amount,
        status='pending',
        transaction_code=generate_unique_transaction_invoice_number(invoice.id),
        payment_method=order_model.payment_method,
    )
    return transaction


def create_order_item_from_cart(cart_model, order_model):
    for item in cart_model.items.all():
        OrderItem.objects.create(
            order=order_model,
            product=item.product,
            quantity=item.quantity,
            price=item.price_item
        )


def decrease_stock_cart(product, count):
    product.stock -= count
    product.save()


def check_stock(product, quantity):
    if product.stock - quantity >= 0:
        return True
    else:
        return False


def increase_stock_cart(product, count):
    product.stock += count
    product.save()
