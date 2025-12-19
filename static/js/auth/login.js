document.addEventListener('DOMContentLoaded', function() {
    const tabs = document.querySelectorAll('.login-tabs span');
    const accountForm = document.querySelector('.account-form');
    const qrForm = document.querySelector('.qr-form');
    const loginForm = document.querySelector('form');
    const successModal = document.getElementById('success-modal');
    const closeBtn = document.querySelector('.close-btn');
    
    // 显示注册成功弹窗
    if (successModal) {
        successModal.style.display = 'flex';
        
        // 关闭弹窗功能
        closeBtn.addEventListener('click', function() {
            successModal.style.display = 'none';
            window.location.href = "/login";
        });
        
        // 点击弹窗外部关闭
        window.addEventListener('click', function(event) {
            if (event.target === successModal) {
                successModal.style.display = 'none';
                window.location.href = "/login";
            }
        });
        
        // 3秒后自动关闭弹窗
        setTimeout(function() {
            if (successModal.style.display === 'flex') {
                successModal.style.display = 'none';
                window.location.href = "/login";
            }
        }, 3000);
    }
    
    // 登录表单验证
    if (loginForm) {
        loginForm.addEventListener('submit', function(event) {
            let isValid = true;
            let errorMessage = '';
            
            // 验证用户名
            const username = document.getElementById('username').value.trim();
            if (!username) {
                errorMessage = '用户名不能为空';
                isValid = false;
            } else if (username.length > 10) {
                errorMessage = '用户名长度不能超过10个字符';
                isValid = false;
            } else if (!/^[a-zA-Z0-9]+$/.test(username)) {
                errorMessage = '用户名只能包含字母和数字';
                isValid = false;
            }
            
            // 验证密码
            if (isValid) {
                const password = document.getElementById('password').value;
                if (!password) {
                    errorMessage = '密码不能为空';
                    isValid = false;
                } else if (password.length < 6 || password.length > 20) {
                    errorMessage = '密码长度必须在6-20个字符之间';
                    isValid = false;
                } else if (!/^[a-zA-Z0-9]+$/.test(password)) {
                    errorMessage = '密码只能包含字母和数字';
                    isValid = false;
                }
            }
            
            // 显示错误信息
            let errorElement = document.querySelector('.error-message');
            if (!errorElement) {
                errorElement = document.createElement('div');
                errorElement.className = 'error-message';
                loginForm.insertBefore(errorElement, loginForm.querySelector('.btn'));
            }
            
            if (!isValid) {
                errorElement.textContent = errorMessage;
                errorElement.style.display = 'block';
                event.preventDefault();
            } else {
                errorElement.style.display = 'none';
            }
        });
    }

    tabs.forEach(tab => {
        tab.addEventListener('click', function() {
            // 移除所有 tab 的 active
            tabs.forEach(t => t.classList.remove('active'));
            // 当前点击 tab 添加 active
            this.classList.add('active');

            // 切换显示
            if (this.id === 'tab-account') {
                accountForm.style.display = 'block'; //显示
                qrForm.style.display = 'none';
            }
            else if (this.id === 'tab-qr') {
                accountForm.style.display = 'none'; //显示
                qrForm.style.display = 'block';
            }
        });
    });
});
