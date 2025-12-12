from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError


class LoginForm(forms.Form):
    email = forms.EmailField(label='Email', required=True)
    password = forms.CharField(widget=forms.PasswordInput, required=True)


User = get_user_model()


class RegisterForm(forms.Form):
    email = forms.EmailField(label='Email', required=True)
    first_name = forms.CharField(max_length=30)
    last_name = forms.CharField(max_length=50)
    phone_number = forms.CharField(max_length=20, required=True)
    password = forms.CharField(widget=forms.PasswordInput, required=True)
    confirm_password = forms.CharField(widget=forms.PasswordInput, required=True)

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('Email is Exist')
        return email

    # def clean_password(self):
    #     clean_data = super().clean()
    #     if clean_data.get('password') != clean_data.get('confirm_password'):
    #         raise ValidationError('Password and Confirm Password do not match')
    #
    #     return clean_data


    def clean(self):
        clean_data = super().clean()
        if clean_data.get('password') != clean_data.get('confirm_password'):
            raise ValidationError('Password and Confirm Password do not match')
        return clean_data
