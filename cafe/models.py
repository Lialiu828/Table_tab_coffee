# cafe/models.py
from django.db import models
from django.conf import settings
from subscription.models import Subscription
import qrcode
from io import BytesIO
from django.core.files import File
from PIL import Image

class MenuItem(models.Model):
    CATEGORY_CHOICES = (
        ('coffee', 'Coffee'),
        ('tea', 'Tea'),
        ('pastry', 'Pastry'),
    )
    
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='menu_items')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    image = models.ImageField(upload_to='menu_items/', blank=True, null=True)
    
    def __str__(self):
        return self.name

class Table(models.Model):
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='tables')
    table_number = models.IntegerField()
    seats = models.IntegerField()
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)
    
    def save(self, *args, **kwargs):
        # 检查是否是新记录
        was_new = self.pk is None
        # 先保存以获取ID
        super().save(*args, **kwargs)
        
        # 生成QR码（如果不存在或是新记录）
        if not self.qr_code or was_new:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            
            # 使用完整URL，包含域名
            domain = "localhost:8000"  # 开发环境使用localhost
            
            # QR码链接到菜单，包含订阅ID和表ID
            qr_url = f'http://{domain}/menu/{self.subscription.id}/{self.id}/'
            qr.add_data(qr_url)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            
            # 保存QR码图像
            self.qr_code.save(f'table_{self.table_number}.png', 
                File(buffer), save=False)
            
            # 再次保存模型，但只更新qr_code字段
            super().save(update_fields=['qr_code'])
    
    def __str__(self):
        return f'Table {self.table_number}'

class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('completed', 'Completed'),
    )
    
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='orders')
    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name='orders')
    customer_name = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    special_instructions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f'Order {self.id} - Table {self.table.table_number}'

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    size = models.CharField(max_length=20, default='Medium')
    milk = models.CharField(max_length=20, default='Regular')
    sugar = models.CharField(max_length=20, default='Normal')
    
    @property
    def total_price(self):
        return self.menu_item.price * self.quantity
    
    def __str__(self):
        return f'{self.quantity} x {self.menu_item.name}'