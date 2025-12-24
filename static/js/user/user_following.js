document.addEventListener('DOMContentLoaded', function() {
    // 取消关注功能
    const handleUnfollowAction = async (button, userId) => {
        const originalText = button.textContent;
        
        // 显示加载状态
        button.disabled = true;
        button.textContent = '处理中...';
        
        try {
            const response = await fetch('/api/user/unfollow', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ user_id: userId })
            });
            
            const result = await response.json();
            
            if (result.success) {
                // 移除关注项
                const followingItem = button.closest('.following-item');
                if (followingItem) {
                    followingItem.style.opacity = '0';
                    followingItem.style.transform = 'translateX(-100px)';
                    setTimeout(() => {
                        followingItem.remove();
                        
                        // 更新关注数量
                        const cardSubtitle = document.querySelector('.card-subtitle');
                        if (cardSubtitle) {
                            const match = cardSubtitle.textContent.match(/共关注 (\d+) 人/);
                            if (match) {
                                const count = parseInt(match[1]) - 1;
                                cardSubtitle.textContent = `共关注 ${count} 人`;
                            }
                        }
                    }, 300);
                }
                
                // 显示成功提示
                showNotification(result.message, 'success');
            } else {
                // 显示失败提示
                showNotification(result.message, 'error');
            }
        } catch (error) {
            console.error('Unfollow action failed:', error);
            showNotification('操作失败，请稍后重试', 'error');
        } finally {
            // 恢复按钮状态
            button.textContent = originalText;
            button.disabled = false;
        }
    };
    
    // 绑定取消关注按钮事件
    document.querySelectorAll('.unfollow-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            e.stopPropagation(); // 阻止事件冒泡
            e.preventDefault(); // 阻止链接跳转
            const userId = button.dataset.userId;
            handleUnfollowAction(button, userId);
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
