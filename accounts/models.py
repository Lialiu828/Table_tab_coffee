# accounts/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    is_cafe_admin = models.BooleanField(default=False)
    is_platform_admin = models.BooleanField(default=False)
    is_customer = models.BooleanField(default=True)
    
    # 添加related_name来避免冲突
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='customuser_set',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='customuser_set',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions',
    )

# 新增员工档案模型
class StaffProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='staffprofile')
    subscription = models.ForeignKey('subscription.Subscription', on_delete=models.CASCADE, related_name='staff_profiles')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.subscription.shop_name} 员工"