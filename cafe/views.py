# cafe/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .models import MenuItem, Table, Order, OrderItem
from subscription.models import Subscription
from .forms import MenuItemForm, TableForm  # 需要创建这些表单类

def get_current_subscription(request):
    """获取当前选择的订阅，或者第一个订阅"""
    from subscription.models import Subscription
    
    # 检查用户是否是员工
    if hasattr(request.user, 'staffprofile'):
        return request.user.staffprofile.subscription
    
    # 获取用户的所有订阅
    subscriptions = Subscription.objects.filter(owner=request.user)
    
    if not subscriptions.exists():
        return None
    
    # 从查询参数中获取订阅ID，或使用第一个订阅
    subscription_id = request.GET.get('subscription_id')
    if subscription_id:
        try:
            return subscriptions.get(id=subscription_id)
        except (Subscription.DoesNotExist, ValueError):
            return subscriptions.first()
    
    return subscriptions.first()

# 菜单管理视图
@login_required
def menu_list(request):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    # 获取菜单项
    menu_items = MenuItem.objects.filter(subscription=subscription)
    
    # 获取所有分类供导航使用
    categories = MenuItem.CATEGORY_CHOICES
    
    # 过滤菜单项（如果指定了分类）
    category = request.GET.get('category')
    if category:
        menu_items = menu_items.filter(category=category)
    
    return render(request, 'cafe/menu_management.html', {
        'menu_items': menu_items, 
        'subscription': subscription,
        'categories': categories,
        'category': category
    })

@login_required
def add_menu_item(request):
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES)
        if form.is_valid():
            menu_item = form.save(commit=False)
            menu_item.subscription = subscription
            menu_item.save()
            messages.success(request, 'Menu item added successfully!')
            return redirect('menu_list')
    else:
        form = MenuItemForm()
    return render(request, 'cafe/menu_item_form.html', {'form': form})

@login_required
def edit_menu_item(request, item_id):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    # 确保菜单项属于当前订阅
    menu_item = get_object_or_404(MenuItem, id=item_id, subscription=subscription)
    
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES, instance=menu_item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Menu item updated successfully!')
            return redirect('menu_list')
    else:
        form = MenuItemForm(instance=menu_item)
    return render(request, 'cafe/menu_item_form.html', {'form': form, 'editing': True})

@login_required
def delete_menu_item(request, item_id):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    # 确保菜单项属于当前订阅
    menu_item = get_object_or_404(MenuItem, id=item_id, subscription=subscription)
    
    if request.method == 'POST':
        menu_item.delete()
        messages.success(request, 'Menu item deleted successfully!')
        return redirect('menu_list')
    return render(request, 'cafe/menu_item_confirm_delete.html', {'menu_item': menu_item})

# 表格管理视图
@login_required
def table_list(request):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    # 获取表格
    tables = Table.objects.filter(subscription=subscription)
    
    return render(request, 'cafe/table_management.html', {'tables': tables, 'subscription': subscription})

@login_required
def add_table(request):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    if request.method == 'POST':
        form = TableForm(request.POST)
        if form.is_valid():
            table = form.save(commit=False)
            table.subscription = subscription
            table.save()
            messages.success(request, 'Table added successfully!')
            return redirect('table_list')
    else:
        form = TableForm()
    return render(request, 'cafe/table_form.html', {'form': form})

@login_required
def delete_table(request, table_id):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    # 确保表格属于当前订阅
    table = get_object_or_404(Table, id=table_id, subscription=subscription)
    
    if request.method == 'POST':
        table.delete()
        messages.success(request, 'Table deleted successfully!')
        return redirect('table_list')
    return render(request, 'cafe/table_confirm_delete.html', {'table': table})

@login_required
def table_qrcode(request, table_id):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    # 确保表格属于当前订阅
    table = get_object_or_404(Table, id=table_id, subscription=subscription)
    
    # 构建客户URL以在模板中显示
    domain = request.get_host()  # 获取当前域名
    customer_url = f"http://{domain}/menu/{table.subscription.id}/{table.id}/"
    
    return render(request, 'cafe/table_qrcode.html', {
        'table': table,
        'customer_url': customer_url
    })

# 订单管理视图
@login_required
def order_list(request):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    # 获取该订阅的订单
    status = request.GET.get('status')
    if status:
        orders = Order.objects.filter(subscription=subscription, status=status)
    else:
        orders = Order.objects.filter(subscription=subscription)
    
    # 获取所有订阅以供导航
    if hasattr(request.user, 'staffprofile'):
        # 员工只能看到关联的订阅
        subscriptions = [subscription]
    else:
        # 普通用户看到所有自己的订阅
        subscriptions = Subscription.objects.filter(owner=request.user)
    
    context = {
        'orders': orders,
        'status': status,
        'subscription': subscription,
        'subscriptions': subscriptions,
    }
    
    return render(request, 'cafe/order_management.html', context)

@login_required
def order_detail(request, order_id):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    # 确保订单属于当前订阅
    order = get_object_or_404(Order, id=order_id, subscription=subscription)
    
    # 计算订单总价
    order_total = sum(item.total_price for item in order.items.all())
    
    return render(request, 'cafe/order_detail.html', {
        'order': order,
        'order_total': order_total
    })

@login_required
def update_order_status(request, order_id):
    # 获取当前订阅
    subscription = get_current_subscription(request)
    
    if not subscription:
        messages.info(request, "You don't have any subscriptions.")
        return redirect('subscription_list')
    
    # 确保订单属于当前订阅
    order = get_object_or_404(Order, id=order_id, subscription=subscription)
    
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in [s[0] for s in Order.STATUS_CHOICES]:
            order.status = status
            order.save()
            messages.success(request, f'Order status updated to {order.get_status_display()}')
        return redirect('order_list')
    return render(request, 'cafe/order_status_form.html', {'order': order})