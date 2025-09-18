# subscription/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Subscription
from .forms import SubscriptionForm
from cafe.models import Order, Table
from accounts.models import CustomUser, StaffProfile

@login_required
def subscription_list(request):
    subscriptions = Subscription.objects.filter(owner=request.user)
    return render(request, 'subscription/subscription_list.html', {'subscriptions': subscriptions})

@login_required
def create_subscription(request):
    if request.method == 'POST':
        form = SubscriptionForm(request.POST)
        if form.is_valid():
            subscription = form.save(commit=False)
            subscription.owner = request.user
            subscription.save()
            
            # 获取员工账号信息
            staff_username = form.cleaned_data.get('staffaccount')
            staff_password = form.cleaned_data.get('staffpassword')
            
            if staff_username and staff_password:
                # 创建员工用户
                try:
                    # 检查用户名是否已存在
                    if CustomUser.objects.filter(username=staff_username).exists():
                        messages.error(request, f'用户名 {staff_username} 已存在，请选择其他用户名')
                        return redirect('create_subscription')
                    
                    # 创建用户，注意使用 CustomUser 而不是 User
                    staff_user = CustomUser.objects.create_user(
                        username=staff_username,
                        password=staff_password
                    )
                    # 设置员工权限
                    staff_user.is_cafe_admin = False
                    staff_user.is_platform_admin = False
                    staff_user.is_customer = False
                    staff_user.is_staff = True  # 如果要让员工在Django admin中有权限
                    staff_user.save()
                    
                    # 创建员工档案
                    StaffProfile.objects.create(
                        user=staff_user,
                        subscription=subscription
                    )
                    
                    # 将员工凭证存入会话中，以便在成功页面显示
                    request.session['staff_username'] = staff_username
                    request.session['staff_password'] = staff_password
                    
                    messages.success(request, '订阅创建成功！员工账号已创建')
                    return redirect('subscription_staff_created', subscription_id=subscription.id)
                    
                except Exception as e:
                    messages.error(request, f'创建员工账号时出错: {str(e)}')
                    # 如果创建员工账号失败，仍然返回订阅列表
            
            messages.success(request, '订阅创建成功！')
            return redirect('subscription_list')
    else:
        form = SubscriptionForm()
    return render(request, 'subscription/subscription_form.html', {'form': form})

@login_required
def edit_subscription(request, subscription_id):
    subscription = get_object_or_404(Subscription, id=subscription_id, owner=request.user)
    if request.method == 'POST':
        form = SubscriptionForm(request.POST, instance=subscription)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subscription updated successfully!')
            return redirect('subscription_list')
    else:
        form = SubscriptionForm(instance=subscription)
    return render(request, 'subscription/subscription_form.html', {'form': form, 'editing': True})

@login_required
def delete_subscription(request, subscription_id):
    subscription = get_object_or_404(Subscription, id=subscription_id, owner=request.user)
    if request.method == 'POST':
        subscription.delete()
        messages.success(request, 'Subscription deleted successfully!')
        return redirect('subscription_list')
    return render(request, 'subscription/subscription_confirm_delete.html', {'subscription': subscription})

@login_required
def dashboard(request):
    # 获取用户的所有订阅
    subscriptions = Subscription.objects.filter(owner=request.user)
    
    if not subscriptions.exists():
        messages.info(request, "You don't have any subscriptions. Please create one first.")
        return redirect('create_subscription')
    
    # 确定当前选择的订阅
    subscription_id = request.GET.get('subscription_id')
    if subscription_id:
        try:
            current_subscription = Subscription.objects.get(id=subscription_id, owner=request.user)
        except Subscription.DoesNotExist:
            current_subscription = subscriptions.first()
    else:
        current_subscription = subscriptions.first()
    
    # 获取今天的日期（从午夜开始）
    today = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # 计算当天订单数
    try:
        orders_today = Order.objects.filter(
            subscription=current_subscription,
            created_at__gte=today
        ).count()
    except:
        orders_today = 0
    
    # 计算当天收入
    try:
        today_orders = Order.objects.filter(
            subscription=current_subscription,
            created_at__gte=today
        )
        revenue_today = 0
        for order in today_orders:
            for item in order.items.all():
                revenue_today += float(item.total_price)
    except:
        revenue_today = 0
    
    # 获取活动表格数和总表格数
    try:
        total_tables = Table.objects.filter(subscription=current_subscription).count()
        active_tables = Table.objects.filter(
            subscription=current_subscription,
            orders__created_at__gte=today
        ).distinct().count()
    except:
        total_tables = 0
        active_tables = 0
    
    # 获取待处理的订单
    try:
        pending_orders = Order.objects.filter(
            subscription=current_subscription,
            status='pending'
        ).count()
    except:
        pending_orders = 0
    
    # 获取最近的订单
    try:
        recent_orders = Order.objects.filter(
            subscription=current_subscription
        ).order_by('-created_at')[:5]
    except:
        recent_orders = []
    
    context = {
        'subscriptions': subscriptions,
        'current_subscription': current_subscription,
        'orders_today': orders_today,
        'revenue_today': revenue_today,
        'total_tables': total_tables,
        'active_tables': active_tables,
        'pending_orders': pending_orders,
        'recent_orders': recent_orders
    }
    
    return render(request, 'subscription/dashboard.html', context)

@login_required
def subscription_staff_created(request, subscription_id):
    subscription = get_object_or_404(Subscription, id=subscription_id, owner=request.user)
    
    # 从会话中获取员工凭证
    staff_username = request.session.get('staff_username', '')
    staff_password = request.session.get('staff_password', '')
    
    # 使用后清除会话中的敏感信息
    if 'staff_username' in request.session:
        del request.session['staff_username']
    if 'staff_password' in request.session:
        del request.session['staff_password']
    
    context = {
        'subscription': subscription,
        'staff_username': staff_username,
        'staff_password': staff_password,
    }
    
    return render(request, 'subscription/staff_created.html', context)