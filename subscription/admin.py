# subscription/admin.py
from django.contrib import admin
from .models import Subscription

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('shop_name', 'owner', 'plan', 'status', 'max_tables', 'created_at')
    list_filter = ('plan', 'status')
    search_fields = ('shop_name', 'owner__username')
    date_hierarchy = 'created_at'