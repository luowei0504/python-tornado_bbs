// 关注/粉丝页面交互功能
document.addEventListener('DOMContentLoaded', function() {
    // 处理关注按钮点击事件
    document.querySelectorAll('.follow-btn').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const userId = this.getAttribute('data-user-id');
            const isFollowing = this.classList.contains('following');
            
            // 显示加载状态
            const originalText = this.textContent;
            this.disabled = true;
            this.textContent = '处理中...';
            
            // 发送AJAX请求
            fetch('/api/user/follow', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRF-Token': getCsrfToken()
                },
                body: JSON.stringify({
                    user_id: userId,
                    action: isFollowing ? 'unfollow' : 'follow'
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // 更新按钮状态
                    if (isFollowing) {
                        this.classList.remove('following', 'btn-primary');
                        this.classList.add('btn-outline');
                        this.textContent = '关注';
                    } else {
                        this.classList.add('following', 'btn-primary');
                        this.classList.remove('btn-outline');
                        this.textContent = '已关注';
                    }
                    
                    // 显示成功提示
                    showToast(data.message || '操作成功', 'success');
                    
                    // 更新关注计数
                    updateFollowCount();
                } else {
                    // 显示错误提示
                    showToast(data.message || '操作失败', 'error');
                    this.textContent = originalText;
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('网络错误，请重试', 'error');
                this.textContent = originalText;
            })
            .finally(() => {
                this.disabled = false;
            });
        });
    });
    
    // 处理取消关注按钮点击事件
    document.querySelectorAll('.unfollow-btn, .following-btn').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const userId = this.getAttribute('data-user-id');
            const followingItem = this.closest('.following-item');
            
            // 参数验证：检查用户ID是否为空
            if (!userId || userId === 'null' || userId === 'undefined' || userId === '') {
                showToast('无效的用户ID', 'error');
                return;
            }
            
            // 显示确认模态框
            showUnifiedModal(
                '取消关注确认',
                '确定要取消关注吗？',
                function() {
                    // 确认回调：执行取消关注操作
                    cancelUnfollow(userId, button, followingItem);
                },
                0 // 不设置延迟
            );
        });
    });
    
    // 取消关注的AJAX请求函数
    function cancelUnfollow(userId, button, followingItem) {
        // 显示加载状态
        const originalText = button.textContent;
        button.disabled = true;
        button.textContent = '处理中...';
        
        // 发送AJAX请求
        fetch('/api/user/unfollow', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRF-Token': getCsrfToken()
            },
            body: JSON.stringify({
                user_id: userId
            })
        })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // 添加淡出动画
                    followingItem.style.opacity = '0';
                    followingItem.style.transform = 'scale(0.9)';
                    
                    // 延迟移除元素
                    setTimeout(() => {
                        followingItem.remove();
                        
                        // 检查是否还有关注的人
                        const remainingItems = document.querySelectorAll('.following-item');
                        if (remainingItems.length === 0) {
                            // 显示空状态
                            const container = document.querySelector('.following-grid');
                            if (container) {
                                container.innerHTML = `
                                    <div class="empty-state empty-following">
                                        <div class="empty-icon">👥</div>
                                        <h3>还没有关注任何人</h3>
                                        <p>关注感兴趣的用户，获取他们的最新动态</p>
                                        <a href="/post" class="btn btn-primary">浏览文章</a>
                                    </div>
                                `;
                            }
                        }
                        
                        // 更新关注计数
                        updateFollowCount();
                    }, 300);
                    
                    // 显示成功提示
                    showToast(data.message || '已取消关注', 'success');
                } else {
                    // 显示错误提示
                    showToast(data.message || '操作失败', 'error');
                    this.textContent = originalText;
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('网络错误，请重试', 'error');
                this.textContent = originalText;
            })
            .finally(() => {
                this.disabled = false;
            });
        });
    });
    
    // 获取CSRF Token
    function getCsrfToken() {
        const metaTag = document.querySelector('meta[name="csrf-token"]');
        return metaTag ? metaTag.getAttribute('content') : '';
    }
    
    // 显示提示消息
    function showToast(message, type = 'info') {
        // 创建提示元素
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.textContent = message;
        
        // 添加样式
        Object.assign(toast.style, {
            position: 'fixed',
            top: '20px',
            right: '20px',
            padding: '12px 20px',
            borderRadius: '4px',
            color: 'white',
            fontWeight: '500',
            zIndex: '9999',
            opacity: '0',
            transform: 'translateY(-20px)',
            transition: 'all 0.3s ease'
        });
        
        // 根据类型设置背景色
        switch (type) {
            case 'success':
                toast.style.backgroundColor = '#4CAF50';
                break;
            case 'error':
                toast.style.backgroundColor = '#F44336';
                break;
            default:
                toast.style.backgroundColor = '#2196F3';
        }
        
        // 添加到页面
        document.body.appendChild(toast);
        
        // 显示动画
        setTimeout(() => {
            toast.style.opacity = '1';
            toast.style.transform = 'translateY(0)';
        }, 10);
        
        // 自动隐藏
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-20px)';
            
            // 移除元素
            setTimeout(() => {
                document.body.removeChild(toast);
            }, 300);
        }, 3000);
    }
    
    // 更新关注计数
    function updateFollowCount() {
        // 获取当前用户ID
        const currentUserId = document.querySelector('.user-profile').getAttribute('data-user-id');
        
        if (!currentUserId) return;
        
        // 发送请求获取最新的用户数据
        fetch(`/api/user/${currentUserId}/profile`)
            .then(response => response.json())
            .then(data => {
                if (data.success && data.data) {
                    // 更新关注数
                    const followingCount = document.querySelector('.following-count');
                    if (followingCount) {
                        followingCount.textContent = data.data.following_count || 0;
                    }
                    
                    // 更新粉丝数
                    const followersCount = document.querySelector('.followers-count');
                    if (followersCount) {
                        followersCount.textContent = data.data.followers_count || 0;
                    }
                }
            })
            .catch(error => {
                console.error('Error updating follow count:', error);
            });
    }
    
    // 添加页面加载动画
    const items = document.querySelectorAll('.following-item, .follower-item');
    items.forEach((item, index) => {
        item.style.opacity = '0';
        item.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            item.style.transition = 'all 0.5s ease';
            item.style.opacity = '1';
            item.style.transform = 'translateY(0)';
        }, index * 100);
    });
});