# customer/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('menu/<int:subscription_id>/<int:table_id>/', views.menu, name='customer_menu'),
    path('checkout/<int:subscription_id>/<int:table_id>/', views.checkout, name='checkout'),
    path('place-order/<int:subscription_id>/<int:table_id>/', views.place_order, name='place_order'),
    path('order-status/<int:order_id>/', views.order_status, name='order_status'),
    path('menu/<int:subscription_id>/<int:table_id>/add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('menu/<int:subscription_id>/<int:table_id>/remove-from-cart/', views.remove_from_cart, name='remove_from_cart'),
    path('menu/<int:subscription_id>/<int:table_id>/update-cart/', views.update_cart, name='update_cart'),
]