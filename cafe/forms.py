# cafe/forms.py
from django import forms
from .models import MenuItem, Table, Order

class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = ['name', 'description', 'price', 'category', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

class TableForm(forms.ModelForm):
    class Meta:
        model = Table
        fields = ['table_number', 'seats']
        widgets = {
            'table_number': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'seats': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }

class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
        }