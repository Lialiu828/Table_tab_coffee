# cafe/admin.py
from django.contrib import admin
from .models import MenuItem, Table, Order, OrderItem

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'subscription', 'category', 'price')
    list_filter = ('category', 'subscription')
    search_fields = ('name', 'description')

@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ('table_number', 'subscription', 'seats')
    list_filter = ('subscription',)
    search_fields = ('table_number',)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'subscription', 'table', 'customer_name', 'status', 'created_at')
    list_filter = ('status', 'subscription')
    search_fields = ('customer_name',)
    date_hierarchy = 'created_at'
    inlines = [OrderItemInline]