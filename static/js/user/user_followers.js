document.addEventListener('DOMContentLoaded', function() {
    // 关注/取消关注功能
    const handleFollowAction = async (button, userId, action) => {
        const originalText = button.textContent;
        
        // 显示加载状态
        button.disabled = true;
        button.textContent = '处理中...';
        
        try {
            const url = action === 'follow' ? '/api/user/follow' : '/api/user/unfollow';
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ user_id: userId })
            });
            
            const result = await response.json();
            
            if (result.success) {
                // 更新按钮状态
                if (action === 'follow') {
                    button.classList.remove('btn-primary', 'follow-btn');
                    button.classList.add('btn-secondary', 'following-btn');
                    button.dataset.action = 'unfollow';
                    button.textContent = '已回关';
                } else {
                    button.classList.remove('btn-secondary', 'following-btn');
                    button.classList.add('btn-primary', 'follow-btn');
                    button.dataset.action = 'follow';
                    button.textContent = '关注';
                }
                
                // 显示成功提示
                showNotification(result.message, 'success');
            } else {
                // 显示失败提示
                showNotification(result.message, 'error');
            }
        } catch (error) {
            console.error('Follow action failed:', error);
            showNotification('操作失败，请稍后重试', 'error');
        } finally {
            // 恢复按钮状态
            if (!result || !result.success) {
                button.textContent = originalText;
            }
            button.disabled = false;
        }
    };
    
    // 绑定关注按钮事件
    document.querySelectorAll('.follow-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            e.stopPropagation(); // 阻止事件冒泡
            const userId = button.dataset.userId;
            handleFollowAction(button, userId, 'follow');
        });
    });
    
    // 绑定取消关注按钮事件
    document.querySelectorAll('.following-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            e.stopPropagation(); // 阻止事件冒泡
            const userId = button.dataset.userId;
            handleFollowAction(button, userId, 'unfollow');
        });
    });
    
    // 阻止链接在按钮点击时跳转
    document.querySelectorAll('.following-link').forEach(link => {
        link.addEventListener('click', (e) => {
            if (e.target.closest('button')) {
                e.preventDefault(); // 点击按钮时不跳转
            }
        });
    });
    
    // 显示通知函数
    function showNotification(message, type = 'info') {
        // 创建通知元素
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;
        
        // 添加到页面
        document.body.appendChild(notification);
        
        // 显示通知（添加动画类）
        setTimeout(() => {
            notification.classList.add('show');
        }, 10);
        
        // 3秒后自动隐藏
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 300);
        }, 3000);
    }
});
