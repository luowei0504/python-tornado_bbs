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
});
