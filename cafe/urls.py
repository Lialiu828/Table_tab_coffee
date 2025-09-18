# cafe/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # 菜单管理
    path('menu/', views.menu_list, name='menu_list'),
    path('menu/add/', views.add_menu_item, name='add_menu_item'),
    path('menu/edit/<int:item_id>/', views.edit_menu_item, name='edit_menu_item'),
    path('menu/delete/<int:item_id>/', views.delete_menu_item, name='delete_menu_item'),
    
    # 表格管理
    path('tables/', views.table_list, name='table_list'),
    path('tables/add/', views.add_table, name='add_table'),
    path('tables/delete/<int:table_id>/', views.delete_table, name='delete_table'),
    path('tables/<int:table_id>/qrcode/', views.table_qrcode, name='table_qrcode'),
    
    # 订单管理
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/update-status/', views.update_order_status, name='update_order_status'),
]