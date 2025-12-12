from django import forms
from store.models import Order, Category, Product, BannerMain, SpecialProduct, Coupon, CategoryDiscount, ProductDiscount
from store.untils import get_tuple_status


class OrderStatusForm(forms.Form):
    order_id = forms.IntegerField(widget=forms.HiddenInput())
    status = forms.ChoiceField(choices=get_tuple_status)


class OrderManualForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer', 'status', 'total_price', 'note', 'method_auto']


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug', 'parent', 'image']

    def clean_parent(self):
        parent = self.cleaned_data.get('parent')
        if parent == '':
            return None
        return parent


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'name', 'slug', 'description', 'price', 'image', 'stock']


class BannerForm(forms.ModelForm):
    class Meta:
        model = BannerMain
        fields = ['title', 'description', 'picture']


class SpecialProductsForm(forms.ModelForm):
    class Meta:
        model = SpecialProduct
        fields = ['product', 'start_date', 'end_date', 'special_percentage', 'quantity']


class CouponForm(forms.ModelForm):
    class Meta:
        model = Coupon
        fields = ['code', 'percentage', 'start_date', 'end_date', 'max_use', 'times_use', 'is_active', 'products',
                  'is_general']


class CategoryDiscountForm(forms.ModelForm):
    class Meta:
        model = CategoryDiscount
        fields = ['category', 'percentage', 'is_active', 'start_date', 'end_date']

class ProductDiscountForm(forms.ModelForm):
    class Meta:
        model = ProductDiscount
        fields = ['product', 'percentage', 'is_active', 'start_date', 'end_date']
