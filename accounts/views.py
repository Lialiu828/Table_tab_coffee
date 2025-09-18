# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm  # 引入自定义表单
from subscription.models import Subscription

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)  # 使用自定义表单
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully. You can now log in.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()  # 使用自定义表单
    return render(request, 'accounts/signup.html', {'form': form})

@login_required
def profile(request):
    return render(request, 'accounts/profile.html')

@login_required
def login_success(request):
    """
    登录成功视图，根据用户类型进行不同的重定向
    """
    from accounts.models import StaffProfile
    from subscription.models import Subscription
    
    print(f"\n--- LOGIN SUCCESS DEBUG INFO ---")
    print(f"User: {request.user.username} (ID: {request.user.id})")
    print(f"Is superuser: {request.user.is_superuser}")
    print(f"Is staff in Django admin: {request.user.is_staff}")
    
    # 直接从数据库查询 StaffProfile
    staff_profile = StaffProfile.objects.filter(user=request.user).first()
    print(f"StaffProfile from DB query: {staff_profile}")
    
    # 尝试通过属性访问
    has_staff_profile = hasattr(request.user, 'staffprofile')
    print(f"Has staffprofile attribute: {has_staff_profile}")
    
    if has_staff_profile:
        try:
            profile = request.user.staffprofile
            print(f"Profile via attribute: {profile}")
            print(f"Associated subscription: {profile.subscription}")
        except Exception as e:
            print(f"Error accessing profile via attribute: {e}")
    
    # 获取用户的订阅
    subscriptions = Subscription.objects.filter(owner=request.user)
    print(f"User has {subscriptions.count()} subscriptions")
    if subscriptions.exists():
        for sub in subscriptions:
            print(f"- {sub.shop_name} (ID: {sub.id})")
    
    # 添加明确的标志到上下文
    is_staff_user = staff_profile is not None
    
    context = {
        'user': request.user,
        'subscriptions': subscriptions,
        'is_staff': is_staff_user,  # 添加明确的标志
    }
    
    print(f"Context is_staff: {is_staff_user}")
    print(f"--- END DEBUG ---\n")
    
    return render(request, 'accounts/login_success.html', context)