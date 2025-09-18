# customer/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from cafe.models import MenuItem, Table, Order, OrderItem
from subscription.models import Subscription
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
import json
import logging

# 设置日志
logger = logging.getLogger(__name__)

def index(request):
    return render(request, 'index.html')

def menu(request, subscription_id, table_id):
    subscription = get_object_or_404(Subscription, id=subscription_id)
    table = get_object_or_404(Table, id=table_id, subscription=subscription)
    
    # 获取菜单项并按类别分组
    menu_items = MenuItem.objects.filter(subscription=subscription)
    categories = {}
    for item in menu_items:
        category = item.get_category_display()
        if category not in categories:
            categories[category] = []
        categories[category].append(item)
    
    # 检查会话中是否有购物车
    if 'cart' not in request.session:
        request.session['cart'] = []
    
    context = {
        'subscription': subscription,
        'table': table,
        'categories': categories,
    }
    return render(request, 'customer/menu.html', context)

def checkout(request, subscription_id, table_id):
    subscription = get_object_or_404(Subscription, id=subscription_id)
    table = get_object_or_404(Table, id=table_id, subscription=subscription)
    
    # 从会话中获取购物车
    cart = request.session.get('cart', [])
    
    if not cart:
        messages.info(request, 'Your cart is empty. Please add some items before checking out.')
        return redirect('customer_menu', subscription_id=subscription_id, table_id=table_id)
    
    # 获取购物车中的菜单项
    cart_items = []
    total = 0
    for item in cart:
        try:
            menu_item = get_object_or_404(MenuItem, id=item['menu_item_id'])
            item_data = {
                'menu_item': menu_item,
                'quantity': item['quantity'],
                'size': item['size'],
                'milk': item['milk'],
                'sugar': item['sugar'],
                'subtotal': float(menu_item.price) * int(item['quantity'])
            }
            cart_items.append(item_data)
            total += item_data['subtotal']
        except Exception as e:
            logger.error(f"Error processing cart item: {e}")
            # 移除无效的购物车项
            cart.remove(item)
            request.session.modified = True
    
    context = {
        'subscription': subscription,
        'table': table,
        'cart_items': cart_items,
        'total': total
    }
    return render(request, 'customer/checkout.html', context)

def place_order(request, subscription_id, table_id):
    if request.method == 'POST':
        subscription = get_object_or_404(Subscription, id=subscription_id)
        table = get_object_or_404(Table, id=table_id, subscription=subscription)
        
        # 从会话中获取购物车
        cart = request.session.get('cart', [])
        
        if not cart:
            messages.error(request, 'Your cart is empty')
            return redirect('customer_menu', subscription_id=subscription_id, table_id=table_id)
        
        # 获取客户信息
        customer_name = request.POST.get('customer_name', '')
        if not customer_name.strip():
            customer_name = 'Guest'
        
        # 创建新订单
        order = Order.objects.create(
            subscription=subscription,
            table=table,
            customer_name=customer_name,
            special_instructions=request.POST.get('special_instructions', '')
        )
        
        # 添加订单项
        for item in cart:
            try:
                menu_item = get_object_or_404(MenuItem, id=item['menu_item_id'])
                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=int(item['quantity']),
                    size=item['size'],
                    milk=item['milk'],
                    sugar=item['sugar']
                )
            except Exception as e:
                logger.error(f"Error creating order item: {e}")
                # 继续处理其他项
                continue
        
        # 清空购物车
        request.session['cart'] = []
        request.session.modified = True
        
        messages.success(request, 'Order placed successfully!')
        return redirect('order_status', order_id=order.id)
    
    return redirect('checkout', subscription_id=subscription_id, table_id=table_id)

def order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    
    # 计算订单总金额
    order_total = 0
    for item in order.items.all():
        order_total += item.total_price
    
    return render(request, 'customer/order_status.html', {
        'order': order,
        'order_total': order_total
    })

@require_http_methods(["POST"])
def add_to_cart(request, subscription_id, table_id):
    """添加商品到购物车"""
    try:
        # 记录接收到的请求
        logger.debug(f"Received add_to_cart request: {request.body}")
        
        # 解析JSON数据
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON: {e}")
            return JsonResponse({'success': False, 'error': 'Invalid JSON format'}, status=400)
        
        menu_item_id = data.get('menu_item_id')
        if not menu_item_id:
            return JsonResponse({'success': False, 'error': 'Menu item ID is required'}, status=400)
        
        quantity = int(data.get('quantity', 1))
        size = data.get('size', 'Medium')
        milk = data.get('milk', 'Regular')
        sugar = data.get('sugar', 'Normal')
        
        logger.debug(f"Processing item {menu_item_id}: {quantity}x {size}, {milk}, {sugar}")
        
        # 获取菜单项并检查它是否存在
        try:
            menu_item = MenuItem.objects.get(id=menu_item_id)
        except MenuItem.DoesNotExist:
            logger.error(f"Menu item {menu_item_id} not found")
            return JsonResponse({'success': False, 'error': 'Menu item not found'}, status=404)
        
        # 初始化购物车
        if 'cart' not in request.session:
            request.session['cart'] = []
        
        # 添加到购物车
        cart_item = {
            'menu_item_id': menu_item_id,
            'name': menu_item.name,
            'price': str(menu_item.price),  # 转换为字符串以避免序列化问题
            'quantity': quantity,
            'size': size,
            'milk': milk,
            'sugar': sugar
        }
        
        request.session['cart'].append(cart_item)
        request.session.modified = True
        
        logger.debug(f"Item added to cart. Cart now has {len(request.session['cart'])} items")
        
        return JsonResponse({
            'success': True,
            'cart_count': len(request.session['cart']),
            'message': f"{menu_item.name} added to cart."
        })
    except Exception as e:
        logger.exception(f"Unexpected error in add_to_cart: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@require_http_methods(["POST"])
def remove_from_cart(request, subscription_id, table_id):
    """从购物车中移除商品"""
    try:
        data = json.loads(request.body)
        cart_index = data.get('cart_index')
        
        if 'cart' not in request.session:
            return JsonResponse({'success': False, 'error': 'Cart is empty'}, status=404)
        
        if not isinstance(cart_index, int) or cart_index < 0 or cart_index >= len(request.session['cart']):
            return JsonResponse({'success': False, 'error': 'Invalid cart index'}, status=400)
        
        removed_item = request.session['cart'].pop(cart_index)
        request.session.modified = True
        
        return JsonResponse({
            'success': True,
            'cart_count': len(request.session['cart']),
            'message': f"{removed_item['name']} removed from cart."
        })
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON format'}, status=400)
    except Exception as e:
        logger.exception(f"Error in remove_from_cart: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@require_http_methods(["POST"])
def update_cart(request, subscription_id, table_id):
    """更新购物车中商品的数量"""
    try:
        data = json.loads(request.body)
        cart_index = data.get('cart_index')
        quantity = int(data.get('quantity', 1))
        
        if quantity < 1:
            return JsonResponse({'success': False, 'error': 'Quantity must be at least 1'}, status=400)
        
        if 'cart' not in request.session:
            return JsonResponse({'success': False, 'error': 'Cart is empty'}, status=404)
        
        if not isinstance(cart_index, int) or cart_index < 0 or cart_index >= len(request.session['cart']):
            return JsonResponse({'success': False, 'error': 'Invalid cart index'}, status=400)
        
        request.session['cart'][cart_index]['quantity'] = quantity
        request.session.modified = True
        
        return JsonResponse({
            'success': True,
            'message': "Cart updated successfully."
        })
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON format'}, status=400)
    except ValueError:
        return JsonResponse({'success': False, 'error': 'Invalid quantity value'}, status=400)
    except Exception as e:
        logger.exception(f"Error in update_cart: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=500)