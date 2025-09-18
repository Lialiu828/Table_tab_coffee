// static/js/cart.js
document.addEventListener('DOMContentLoaded', function() {
    const addToCartButtons = document.querySelectorAll('.add-to-cart');
    const cartCount = document.getElementById('cart-count');
    
    // 添加到购物车事件
    addToCartButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            
            const menuItemId = this.dataset.id;
            const menuItemName = this.dataset.name;
            const menuItemPrice = this.dataset.price;
            const size = document.querySelector(`input[name="size-${menuItemId}"]:checked`)?.value || 'Medium';
            const milk = document.querySelector(`input[name="milk-${menuItemId}"]:checked`)?.value || 'Regular';
            const sugar = document.querySelector(`input[name="sugar-${menuItemId}"]:checked`)?.value || 'Normal';
            const quantity = document.querySelector(`#quantity-${menuItemId}`)?.value || 1;
            
            const data = {
                menu_item_id: menuItemId,
                quantity: parseInt(quantity),
                size: size,
                milk: milk,
                sugar: sugar
            };
            
            // 获取CSRF令牌
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
            
            // 发送AJAX请求
            fetch(this.dataset.url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // 更新购物车计数
                    cartCount.textContent = data.cart_count;
                    
                    // 显示成功消息
                    showAlert('success', `${menuItemName} added to cart!`);
                    
                    // 可选：重置表单
                    document.querySelector(`#quantity-${menuItemId}`).value = 1;
                } else {
                    showAlert('danger', `Error: ${data.error}`);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('danger', 'An error occurred. Please try again.');
            });
        });
    });
    
    // 删除购物车项事件
    document.querySelectorAll('.remove-cart-item').forEach(button => {
        button.addEventListener('click', function() {
            const cartIndex = this.dataset.index;
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
            
            fetch(this.dataset.url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                },
                body: JSON.stringify({ cart_index: parseInt(cartIndex) })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // 更新页面
                    window.location.reload();
                } else {
                    showAlert('danger', `Error: ${data.error}`);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('danger', 'An error occurred. Please try again.');
            });
        });
    });
    
    // 更新购物车项数量事件
    document.querySelectorAll('.update-cart-quantity').forEach(input => {
        input.addEventListener('change', function() {
            const cartIndex = this.dataset.index;
            const quantity = this.value;
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
            
            fetch(this.dataset.url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                },
                body: JSON.stringify({ 
                    cart_index: parseInt(cartIndex),
                    quantity: parseInt(quantity)
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // 更新页面
                    window.location.reload();
                } else {
                    showAlert('danger', `Error: ${data.error}`);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('danger', 'An error occurred. Please try again.');
            });
        });
    });
    
    // 显示提醒消息的辅助函数
    function showAlert(type, message) {
        const alertContainer = document.getElementById('alert-container');
        if (!alertContainer) return;
        
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show`;
        alert.role = 'alert';
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        
        alertContainer.appendChild(alert);
        
        // 5秒后自动关闭
        setTimeout(() => {
            alert.classList.remove('show');
            setTimeout(() => {
                alertContainer.removeChild(alert);
            }, 150);
        }, 5000);
    }
});