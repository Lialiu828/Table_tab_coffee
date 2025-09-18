# subscription/forms.py
from django import forms
from .models import Subscription

class SubscriptionForm(forms.ModelForm):
    # 添加员工账号和密码字段
    staffaccount = forms.CharField(
        required=False, 
        label='员工账号', 
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        help_text='为您的员工创建一个登录账号'
    )
    staffpassword = forms.CharField(
        required=False, 
        label='员工密码', 
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text='为员工账号设置密码'
    )
    
    class Meta:
        model = Subscription
        fields = ['shop_name', 'plan', 'max_tables']
        widgets = {
            'shop_name': forms.TextInput(attrs={'class': 'form-control'}),
            'plan': forms.Select(attrs={'class': 'form-control'}),
            'max_tables': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }
        help_texts = {
            'plan': 'Choose a plan that fits your business needs.',
            'max_tables': 'Maximum number of tables for your café or restaurant.',
        }