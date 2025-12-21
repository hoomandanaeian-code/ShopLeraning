from django import forms
from store.models import Order, Category, Product, BannerMain, SpecialProduct, Coupon, CategoryDiscount, ProductDiscount
from store.utils import get_tuple_status
from users.models import PersonUser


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


class AdminForm(forms.ModelForm):
    class Meta:
        model = PersonUser
        fields = ('first_name', 'last_name', 'phone_number', 'email')


class PasswordAdminForm(forms.Form):
    new_password = forms.CharField(label='new_password', widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    confirm_password = forms.CharField(label='confirm_password',
                                       widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def clean(self):
        cleans_data = super().clean()
        new_password = cleans_data.get('new_password')
        confirm_password = cleans_data.get('confirm_password')
        if new_password != confirm_password:
            raise forms.ValidationError('Passwords do not match')
