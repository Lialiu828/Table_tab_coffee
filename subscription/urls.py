# subscription/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.subscription_list, name='subscription_list'),
    path('create/', views.create_subscription, name='create_subscription'),
    path('edit/<int:subscription_id>/', views.edit_subscription, name='edit_subscription'),
    path('delete/<int:subscription_id>/', views.delete_subscription, name='delete_subscription'),
    path('dashboard/', views.dashboard, name='dashboard'),
    # 添加员工账号创建成功页面
    path('<int:subscription_id>/staff-created/', views.subscription_staff_created, name='subscription_staff_created'),
]