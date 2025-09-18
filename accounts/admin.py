# accounts/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

# 如果使用自定义用户模型
# from .models import CustomUser
# admin.site.register(CustomUser, UserAdmin)