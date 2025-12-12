from django.utils import timezone
from django.test import TestCase
from datetime import timedelta

from store.models import Customer, Category, Product, CategoryDiscount, ProductDiscount, SpecialProduct, Coupon
from users.models import PersonUser


# Create your tests here.

class ProductDiscountTest(TestCase):

    def setUp(self) -> None:
        today = timezone.now().date()
        future_date = today + timedelta(days=10)
        past_date = today + timedelta(days=-10)

        self.user = PersonUser.objects.create_user("example@ex.com", '123123')
        self.customer = Customer.objects.create(user=self.user, phone='1132', address='ssss')
        self.category = Category.objects.create(name='Electrical', slug='Electrical')

        self.product = Product.objects.create(category=self.category, name='Laptop', slug='laptops', price=1000,
                                              stock=12)

        self.category_discount = CategoryDiscount.objects.create(category=self.category,
                                                                 percentage=5, is_active=True,
                                                                 start_date=past_date, end_date=future_date)

        self.product_discount = ProductDiscount.objects.create(product=self.product,
                                                               percentage=4, is_active=True,
                                                               start_date=past_date, end_date=future_date)

        self.special_product = SpecialProduct.objects.create(product=self.product,
                                                             start_date=timezone.now() - timedelta(hours=5),
                                                             end_date=timezone.now() + timedelta(hours=5),
                                                             sold=0, quantity=10,
                                                             special_percentage=3)

        self.coupon = Coupon.objects.create(code='Test', percentage=2,
                                            max_use=10, start_date=past_date, end_date=future_date, is_general=True)

    def test_is_discount_product(self):
        self.assertTrue(self.product.is_discount_product())


    def test_final_price_apply(self):
        excepted_price = 1000
        excepted_price -= excepted_price * 0.05
        excepted_price -= excepted_price * 0.04
        excepted_price -= excepted_price * 0.03
        excepted_price -= excepted_price * 0.02

        final_price = self.product.get_final_price(coupon_code='Test')
        self.assertAlmostEqual(round(final_price,2), round(excepted_price,2))

