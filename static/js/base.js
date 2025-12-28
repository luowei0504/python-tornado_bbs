// 导航栏滚动效果
window.addEventListener('scroll', function() {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
    } else {
        navbar.classList.remove('scrolled');
    }
});

// 统一模态框的JavaScript功能
// 声明全局变量
let modal, modalTitle, modalMessage, modalConfirmBtn;
let modalCloseBtn, modalCancelBtn;
let confirmCallback = null;
let countdownTimer = null;
let originalConfirmBtnText = '确定';

// 显示统一模态框
function showUnifiedModal(title, message, confirmAction, delaySeconds = 0) {
    if (modal && modalTitle && modalMessage && modalConfirmBtn) {
        // 清除之前的计时器
        if (countdownTimer) {
            clearInterval(countdownTimer);
            countdownTimer = null;
        }
        
        // 设置模态框标题和消息
        modalTitle.textContent = title || '提示';
        modalMessage.textContent = message || '请确认您的操作';
        
        // 存储确认回调
        confirmCallback = confirmAction || null;
        
        // 设置确认按钮状态
        if (delaySeconds > 0) {
            let countdown = delaySeconds;
            modalConfirmBtn.textContent = `确定 (${countdown})`;
            modalConfirmBtn.disabled = true;
            
            // 开始倒计时
            countdownTimer = setInterval(function() {
                countdown--;
                if (countdown > 0) {
                    modalConfirmBtn.textContent = `确定 (${countdown})`;
                } else {
                    clearInterval(countdownTimer);
                    countdownTimer = null;
                    modalConfirmBtn.textContent = originalConfirmBtnText;
                    modalConfirmBtn.disabled = false;
                    modalConfirmBtn.focus();
                }
            }, 1000);
        } else {
            modalConfirmBtn.textContent = originalConfirmBtnText;
            modalConfirmBtn.disabled = false;
        }
        
        // 显示模态框
        modal.style.display = 'flex';
        document.body.classList.add('modal-open');
        
        // 聚焦确认按钮
        if (delaySeconds === 0) {
            modalConfirmBtn.focus();
        }
    }
}

// 隐藏统一模态框
function closeUnifiedModal() {
    if (modal) {
        // 清除计时器
        if (countdownTimer) {
            clearInterval(countdownTimer);
            countdownTimer = null;
        }
        
        modal.style.display = 'none';
        document.body.classList.remove('modal-open');
        confirmCallback = null;
        
        // 恢复确认按钮原始状态
        if (modalConfirmBtn) {
            modalConfirmBtn.textContent = originalConfirmBtnText;
            modalConfirmBtn.disabled = false;
        }
    }
}

// 退出登录确认函数
function showLogoutConfirm(event) {
    // 阻止默认的<a>标签跳转行为
    if (event) {
        event.preventDefault();
    }
    
    // 显示退出登录确认模态框，不设置延迟
    showUnifiedModal(
        '退出登录确认',
        '确定要退出登录吗？',
        function() {
            // 确认回调：执行退出登录操作
            window.location.href = '/logout';
        },
        0 // 不设置延迟
    );
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 获取模态框相关DOM元素
    modal = document.getElementById('unified-modal');
    modalTitle = document.getElementById('modal-title');
    modalMessage = document.getElementById('modal-message');
    modalConfirmBtn = document.getElementById('modal-confirm-btn');
    modalCloseBtn = document.querySelector('.modal-close');
    modalCancelBtn = modal ? modal.querySelector('.btn-outline') : null;
    
    // 存储原始按钮文本
    if (modalConfirmBtn) {
        originalConfirmBtnText = modalConfirmBtn.textContent;
    }
    
    // 确认按钮点击事件
    if (modalConfirmBtn) {
        modalConfirmBtn.addEventListener('click', function() {
            if (confirmCallback && !modalConfirmBtn.disabled) {
                confirmCallback();
            }
            closeUnifiedModal();
        });
    }
    
    // 模态框关闭按钮点击事件
    if (modalCloseBtn) {
        modalCloseBtn.addEventListener('click', closeUnifiedModal);
    }
    
    // 模态框取消按钮点击事件
    if (modalCancelBtn) {
        modalCancelBtn.addEventListener('click', closeUnifiedModal);
    }
    
    // 点击模态框外部区域关闭模态框
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                closeUnifiedModal();
            }
        });
    }
    
    // 退出登录链接事件监听
    const logoutLink = document.querySelector('a[href="/logout"]');
    if (logoutLink) {
        logoutLink.addEventListener('click', showLogoutConfirm);
    }
    
    // 按ESC键关闭模态框
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && modal && modal.style.display === 'flex') {
            closeUnifiedModal();
        }
    });
    
    // 初始化通知系统
    initNotificationSystem();
});

// 通知系统逻辑
let notificationContainer;
let lastCheckTime = null;
let displayedNotifications = new Set(); // 用于记录已显示的通知ID

// 初始化通知系统
function initNotificationSystem() {
    notificationContainer = document.getElementById('notification-container');
    
    // 从SessionStorage加载已显示的通知ID
    loadDisplayedNotificationsFromStorage();
    
    // 只有当用户登录并且通知容器存在时才启动长轮询
    if (notificationContainer && isUserLoggedIn()) {
        startNotificationPolling();
    }
}

// 检查用户是否登录
function isUserLoggedIn() {
    // 检查是否存在用户相关的DOM元素，比如个人中心链接
    return document.querySelector('a[href="/user"]') !== null;
}

// 启动通知长轮询
function startNotificationPolling() {
    if (!notificationContainer) return;
    
    // 从SessionStorage加载上一次的检查时间，如果没有则设置为当前时间
    lastCheckTime = sessionStorage.getItem('lastCheckTime');
    if (!lastCheckTime) {
        lastCheckTime = new Date().toISOString().slice(0, 19).replace('T', ' ');
    }
    
    // 立即执行一次轮询
    pollNotifications();
}

// 轮询获取通知
async function pollNotifications() {
    try {
        // 构建请求URL，包含last_check_time参数
        const url = `/api/notifications?last_check_time=${encodeURIComponent(lastCheckTime)}`;
        
        const response = await fetch(url, {
            method: 'GET',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // 更新最后检查时间并保存到SessionStorage
            if (data.last_check_time) {
                lastCheckTime = data.last_check_time;
                sessionStorage.setItem('lastCheckTime', lastCheckTime);
            }
            
            if (data.notifications && data.notifications.length > 0) {
                // 显示新通知，过滤已显示的通知
                data.notifications.forEach(notification => {
                    // 使用notification.id作为唯一标识，确保每个通知只显示一次
                    if (notification.id && !displayedNotifications.has(notification.id)) {
                        showNotification(notification);
                        displayedNotifications.add(notification.id);
                        // 保存到SessionStorage
                        saveDisplayedNotificationsToStorage();
                    }
                });
            }
        }
    } catch (error) {
        console.error('获取通知失败:', error);
    } finally {
        // 使用setTimeout添加延迟，避免连续请求
        setTimeout(pollNotifications, 5000); // 5秒后再次轮询
    }
}

// 从SessionStorage加载已显示的通知ID
function loadDisplayedNotificationsFromStorage() {
    try {
        const stored = sessionStorage.getItem('displayedNotifications');
        if (stored) {
            const ids = JSON.parse(stored);
            ids.forEach(id => displayedNotifications.add(id));
        }
    } catch (error) {
        console.error('从SessionStorage加载已显示通知失败:', error);
    }
}

// 保存已显示的通知ID到SessionStorage
function saveDisplayedNotificationsToStorage() {
    try {
        sessionStorage.setItem('displayedNotifications', JSON.stringify([...displayedNotifications]));
    } catch (error) {
        console.error('保存已显示通知到SessionStorage失败:', error);
    }
}

// 显示通知
function showNotification(notification) {
    if (!notificationContainer || !notification.content) return;
    
    // 创建通知元素
    const notificationElement = document.createElement('div');
    notificationElement.className = 'notification-item';
    
    // 创建通知标题
    const titleElement = document.createElement('div');
    titleElement.className = 'notification-title';
    titleElement.textContent = '新通知';
    
    // 创建通知内容
    const contentElement = document.createElement('div');
    contentElement.className = 'notification-content';
    contentElement.textContent = notification.content;
    
    // 创建通知时间
    const timeElement = document.createElement('div');
    timeElement.className = 'notification-time';
    timeElement.textContent = getCurrentTime();
    
    // 创建关闭按钮
    const closeButton = document.createElement('button');
    closeButton.className = 'notification-close';
    closeButton.innerHTML = '&times;';
    closeButton.addEventListener('click', function(e) {
        e.stopPropagation();
        closeNotification(notificationElement);
    });
    
    // 组装通知元素
    notificationElement.appendChild(titleElement);
    notificationElement.appendChild(contentElement);
    notificationElement.appendChild(timeElement);
    notificationElement.appendChild(closeButton);
    
    // 添加点击事件，跳转到相关的评论位置
    notificationElement.addEventListener('click', function() {
        if (notification.related_id && notification.related_type) {
            // 构建跳转URL
            let url;
            if (notification.related_type === 'comment') {
                // 对于评论类型的通知，需要先获取评论所属的帖子ID
                // 这里我们假设可以直接构建URL，实际情况可能需要额外的API调用
                url = `/post/${notification.post_id}#comment-${notification.related_id}`;
            } else if (notification.related_type === 'post') {
                url = `/post/${notification.related_id}`;
            }
            
            if (url) {
                window.location.href = url;
            }
        }
    });
    
    // 添加到容器
    notificationContainer.appendChild(notificationElement);
    
    // 5秒后自动移除通知（与CSS动画配合）
    setTimeout(function() {
        closeNotification(notificationElement);
    }, 5000);
}

// 关闭通知
function closeNotification(notificationElement) {
    if (notificationElement && notificationElement.parentNode) {
        notificationElement.parentNode.removeChild(notificationElement);
    }
}

// 获取当前时间
function getCurrentTime() {
    const now = new Date();
    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');
    return `${hours}:${minutes}`;
}
