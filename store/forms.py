from django import forms
from store.models import VoteProduct, ContactUs, Order


class VoteSubmitForm(forms.ModelForm):
    class Meta:
        model = VoteProduct
        fields = ['name', 'email', 'rating', 'description']


class ContactUsSubmitForm(forms.ModelForm):
    class Meta:
        model = ContactUs
        fields = ['name', 'email', 'message']


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['address_line', 'city', 'postal_code', 'shipping_method', 'payment_method']

    def __init__(self, *args, **kwargs):
        self.customer = kwargs.pop('customer', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.customer:
            instance.customer = self.customer

        if commit:
            instance.save()

        return instance
