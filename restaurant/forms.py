from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label="البريد الإلكتروني")  # ایمیل
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
    
class AddToCartForm(forms.Form):
    item_id = forms.IntegerField(widget=forms.HiddenInput)
    quantity = forms.IntegerField(min_value=1, initial=1)  # تعداد

class CheckoutForm(forms.Form):
    table_number = forms.IntegerField(required=False, label='رقم الطاولة')  
    # رقم الطاولة = شماره میز

    installments = forms.IntegerField(min_value=1, max_value=12, initial=1, label='عدد الأقساط')  
    # عدد الأقساط = تعداد اقساط
