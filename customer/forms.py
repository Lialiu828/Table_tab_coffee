# customer/forms.py
from django import forms
from cafe.models import Order

class PlaceOrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer_name', 'special_instructions']
        widgets = {
            'customer_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Name'}),
            'special_instructions': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Any special requests?', 'rows': 3}),
        }