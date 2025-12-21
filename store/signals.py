from django.utils import timezone
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from store.models import ProductDiscount, CategoryDiscount, SpecialProduct


# --------------------- ProductDiscount ---------------------
@receiver(post_save, sender=ProductDiscount)
@receiver(post_delete, sender=ProductDiscount)
def update_product_discount_price(sender, instance, **kwargs):
    product = instance.product
    new_price = product.get_final_price(refresh_db=True)
    if product.discount_price != new_price:
        product.discount_price = new_price
        product.save(update_fields=['discount_price'])

# --------------------- CategoryDiscount ---------------------
@receiver(post_save, sender=CategoryDiscount)
@receiver(post_delete, sender=CategoryDiscount)
def update_category_discount_price(sender, instance, **kwargs):
    # همه محصولات آن دسته‌بندی
    for product in instance.category.products.all():
        new_price = product.get_final_price(refresh_db=True)
        if product.discount_price != new_price:
            product.discount_price = new_price
            product.save(update_fields=['discount_price'])


# --------------------- SpecialProduct ---------------------
@receiver(post_save, sender=SpecialProduct)
@receiver(post_delete, sender=SpecialProduct)
def update_special_product_discount_price(sender, instance, **kwargs):
    product = instance.product
    new_price = product.get_final_price(refresh_db=True)
    if product.discount_price != new_price:
        product.discount_price = new_price
        product.save(update_fields=['discount_price'])


# --------------------- SpecialProduct ---------------------


def generate_unique_invoice_number(order_id):
    now = timezone.now()
    time_now_str = now.strftime("%Y_%m_%d_%H_%M_%S")
    return f'INVOICE_{order_id}_{time_now_str}'


def generate_unique_transaction_invoice_number(invoice_id):
    now = timezone.now()
    time_now_str = now.strftime("%Y_%m_%d_%H_%M_%S")
    return f'T_{invoice_id}_{time_now_str}'

#
# @receiver(post_save, sender=Order)
# def create_invoice_order(sender, instance, created, **kwargs):
#     if created:
#         invoice = InVoice.objects.create(
#             invoice_number=generate_unique_invoice_number(instance.id),
#             order=instance,
#             amount=instance.total_price,
#             status='pending',
#             expired_at=timezone.now() + timezone.timedelta(hours=24)
#         )
#         Transaction.objects.create(
#             invoice=invoice,
#             amount=instance.total_price,
#             status='pending',
#             transaction_code=generate_unique_transaction_invoice_number(instance.id),
#             payment_method=instance.payment_method,
#
#         )


# @receiver(post_save, sender=CategoryDiscount)
# def update_category_product_discount_save(sender, instance, created, **kwargs):
#     for product in instance.category.products.all():
#         product.save()
#
#
#
# @receiver(post_delete, sender=CategoryDiscount)
# def delete_category_product_discount_delete(sender, instance, **kwargs):
#     for product in instance.category.products.all():
#         product.save()
#
#
# # ----------------------------------------------------------------------------------------------------------------
# @receiver(post_save, sender=SpecialProduct)
# def update_special_product_discount_save(sender, instance, created, **kwargs):
#     product = instance.product
#     product.save()
#
#
#
# @receiver(post_save, sender=ProductDiscount)
# def update_product_discount_save(sender, instance, created, **kwargs):
#     product = instance.product
#     product.save()
#
#
# @receiver(post_delete, sender=ProductDiscount)
# def delete_product_discount_delete(sender, instance, **kwargs):
#     product = instance.product
#     product.save()




