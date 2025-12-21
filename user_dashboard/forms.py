from django import forms
from users.models import PersonUser


class UserForm(forms.ModelForm):
    class Meta:
        model = PersonUser
        fields = ('first_name', 'last_name', 'phone_number', 'email')


class PasswordForm(forms.Form):
    new_password = forms.CharField(label='new_password', widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    confirm_password = forms.CharField(label='confirm_password',
                                       widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def clean(self):
        cleans_data = super().clean()
        new_password = cleans_data.get('new_password')
        confirm_password = cleans_data.get('confirm_password')
        if new_password != confirm_password:
            raise forms.ValidationError('Passwords do not match')
