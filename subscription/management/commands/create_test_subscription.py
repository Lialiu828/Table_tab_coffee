from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from subscription.models import Subscription

class Command(BaseCommand):
    help = 'Creates a test subscription for the first user'

    def handle(self, *args, **kwargs):
        User = get_user_model()
        
        # 获取第一个用户
        user = User.objects.first()
        
        if not user:
            self.stdout.write(self.style.ERROR('No users found. Please create a user first.'))
            return
        
        # 检查是否已有订阅
        existing_subs = Subscription.objects.filter(owner=user)
        if existing_subs.exists():
            self.stdout.write(self.style.SUCCESS(f"User '{user.username}' already has {existing_subs.count()} subscriptions."))
            for sub in existing_subs:
                self.stdout.write(f"- {sub.shop_name} (Plan: {sub.plan}, Status: {sub.status})")
        else:
            # 创建新订阅
            subscription = Subscription.objects.create(
                owner=user,
                shop_name="Test Coffee Shop",
                plan="basic",
                status="active"
            )
            self.stdout.write(self.style.SUCCESS(f"Created new subscription '{subscription.shop_name}' for user '{user.username}'"))