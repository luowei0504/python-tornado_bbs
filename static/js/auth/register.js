document.addEventListener('DOMContentLoaded', function () {
    // 登录按钮跳转
    const indexBtn = document.getElementById('indexBtn');
    if (indexBtn) {
        indexBtn.addEventListener('click', function () {
            window.location.href = "/login";
        });
    }

    // 点击验证码图片刷新
    const captchaImg = document.getElementById('captcha-image');
    
    if (captchaImg) {
        captchaImg.addEventListener('click', function () {
            // 使用AJAX请求获取新的验证码
            fetch('/api/captcha')
                .then(response => response.json())
                .then(data => {
                    if (data.captcha_image) {
                        // 更新验证码图片
                        captchaImg.src = data.captcha_image;
                    }
                })
                .catch(error => {
                    console.error('刷新验证码失败:', error);
                });
        });
    }

    // 注册表单验证
    const registerForm = document.querySelector('form');
    if (registerForm) {
        registerForm.addEventListener('submit', function(event) {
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
            
            // 验证确认密码
            if (isValid) {
                const password = document.getElementById('password').value;
                const confirmPassword = document.getElementById('confirm-password').value;
                if (!confirmPassword) {
                    errorMessage = '请确认密码';
                    isValid = false;
                } else if (password !== confirmPassword) {
                    errorMessage = '两次输入的密码不一致';
                    isValid = false;
                }
            }
            
            // 验证验证码
            if (isValid) {
                const captcha = document.getElementById('captcha').value.trim();
                if (!captcha) {
                    errorMessage = '请输入验证码';
                    isValid = false;
                }
            }
            
            // 显示错误信息
            let errorElement = document.querySelector('.error-message');
            if (!errorElement) {
                errorElement = document.createElement('div');
                errorElement.className = 'error-message';
                registerForm.insertBefore(errorElement, registerForm.querySelector('.btn'));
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
});