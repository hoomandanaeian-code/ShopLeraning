from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
from users.models import PersonUser


class Customer(models.Model):
    user = models.OneToOneField(PersonUser, on_delete=models.CASCADE, null=True, blank=True,related_name='customer')
    phone = models.CharField(max_length=50)
    address = models.TextField()

    def __str__(self):
        return f'{self.user.email}'


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    image = models.ImageField(upload_to='category/', blank=True, null=True)
    parent = models.ForeignKey('self', null=True, blank=True, related_name='category', on_delete=models.CASCADE)


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)
    price = models.IntegerField()
    discount_price = models.FloatField(default=0)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    stock = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.discount_price = self.get_final_price(None, False)
        if self.discount_price == self.price:
            self.discount_price = 0
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_final_price(self, coupon_code=None, refresh_db=True):
        if refresh_db:
            self.refresh_from_db()

        final_price = self.price

        try:
            product_discount = self.product_discount
            if product_discount:
                final_price -= (final_price * product_discount.percentage / 100)

        except ProductDiscount.DoesNotExist:
            pass

        try:
            category_discount = self.category.category_discount
            if category_discount:
                final_price -= (final_price * category_discount.percentage / 100)

        except CategoryDiscount.DoesNotExist:
            pass

        if hasattr(self, 'special_products') and self.special_products.is_valid():
            dis = self.special_products.special_percentage
            final_price -= (final_price * dis / 100)

        if coupon_code:
            try:
                coupon = Coupon.objects.get(code=coupon_code, is_active=True)
                if coupon.is_valid():
                    if coupon.is_general or self in coupon.category.all() or self in coupon.products.all():
                        final_price -= (final_price * coupon.percentage / 100)
                        coupon.increment_use()

            except Coupon.DoesNotExist:
                pass

        if final_price < 0:
            return 0

        return final_price

    def is_discount_product(self, coupon=False):
        last_price = self.get_final_price(coupon)
        if self.price > last_price:
            return True
        return False

    def calculate_discount_percentage(self):
        price1 = self.price
        price2 = self.get_final_price()
        result = ((price1 - price2) / price1) * 100
        return result


class SpecialProduct(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='special_products')
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    special_percentage = models.FloatField()
    quantity = models.PositiveIntegerField(default=0)
    sold = models.PositiveIntegerField(default=0)

    def is_valid(self):
        now = timezone.now()
        return self.quantity > self.sold and self.start_date <= now <= self.end_date


class ProductDiscount(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='product_discount')
    percentage = models.FloatField(help_text='Percentage discount example 2.5%')
    is_active = models.BooleanField(default=True)
    start_date = models.DateField()
    end_date = models.DateField()

    def is_valid(self):
        today = timezone.now().date()
        is_active = self.is_active
        valid_time = self.start_date <= today <= self.end_date
        if is_active and valid_time:
            return True
        else:
            return False


class CategoryDiscount(models.Model):
    category = models.OneToOneField(Category, on_delete=models.CASCADE, related_name='category_discount')
    percentage = models.FloatField(help_text='Percentage discount example 2.5%')
    is_active = models.BooleanField(default=True)
    start_date = models.DateField()
    end_date = models.DateField()

    def is_valid(self):
        today = timezone.now().date()
        is_active = self.is_active
        valid_time = self.start_date <= today <= self.end_date
        if is_active and valid_time:
            return True
        else:
            return False


class Coupon(models.Model):
    code = models.CharField(max_length=50, unique=True)
    percentage = models.FloatField(help_text='Percentage discount example 2.5%')
    products = models.ManyToManyField(Product, related_name='coupons', blank=True)
    category = models.ManyToManyField(Category, related_name='coupons', blank=True)
    is_active = models.BooleanField(default=True)
    start_date = models.DateField()
    end_date = models.DateField()
    max_use = models.PositiveIntegerField(default=1)
    times_use = models.PositiveIntegerField(default=0)
    is_general = models.BooleanField(default=False)

    def is_valid(self):
        today = timezone.now().date()
        is_active = self.is_active
        valid_time = self.start_date <= today <= self.end_date
        use = self.times_use < self.max_use
        if is_active and valid_time and use:
            return True
        else:
            return False

    def increment_use(self):
        if self.times_use < self.max_use:
            self.times_use += 1
            self.save()


class VoteProduct(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='vote_product')
    rating = models.PositiveIntegerField()
    description = models.TextField()
    is_publish = models.BooleanField(null=True, blank=True, default=False)


class Country(models.Model):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return self.name


class City(models.Model):
    name = models.CharField(max_length=50)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='city')

    def __str__(self):
        return self.name


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    is_paid = models.BooleanField(default=False)
    total_price = models.BigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.IntegerField(default=-1)
    note = models.CharField(blank=True, null=True,max_length=500)
    method_auto = models.BooleanField(default=True)
    address_line = models.CharField(max_length=250, null=True, blank=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, related_name='orders_city', null=True)
    postal_code = models.CharField(max_length=20, null=True, blank=True)

    shipping_method = models.ForeignKey('payment.ShippingMethod', on_delete=models.SET_NULL, null=True,
                                        related_name='orders_shipping_method')
    payment_method = models.ForeignKey('payment.PaymentMethod', on_delete=models.SET_NULL, null=True,
                                       related_name='orders_payment_method')

    def __str__(self):
        return f'Order is:{self.id}'

    def get_status_order(self):
        if self.status == 1:
            return 'paid'
        elif self.status == -2:
            return 'failed'
        else:
            return 'uncompleted failed'


class InVoice(models.Model):
    order = models.ForeignKey('store.Order', on_delete=models.CASCADE, related_name='invoices')
    amount = models.FloatField()
    invoice_number = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=50,choices=[
        ('pending', 'pending'),
        ('paid', 'paid'),
        ('fail', 'fail'),
        ('refunded', 'refunded'),
        ('expired', 'expired'),
    ])

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expired_at = models.DateTimeField(null=True, blank=True)
    gateway_response = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f'{self.invoice_number} - {self.amount} -{self.status}'

    def is_expired(self):
        if self.expired_at and timezone.now() > self.expired_at:
            return True
        return False

    def mark_as_paid(self):
        self.status = 'paid'
        self.order.is_paid = True
        self.order.save()
        self.save()

    def mark_as_fail(self):
        self.status = 'fail'
        self.save()


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='detail')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.FloatField(default=0)

    def __str__(self):
        return f'{self.product.name} * {self.quantity}'


class ContactUs(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    seen = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, null=True)


class BannerMain(models.Model):
    title = models.CharField(max_length=50)
    description = models.CharField(max_length=100)
    picture = models.ImageField(upload_to='banners/')


class SettingSite(models.Model):
    key = models.CharField(unique=True, max_length=100)
    value = models.CharField(max_length=100)
