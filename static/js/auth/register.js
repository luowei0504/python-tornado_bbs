document.addEventListener('DOMContentLoaded', function () {
    // 登录按钮跳转
    const indexBtn = document.getElementById('indexBtn');
    if (indexBtn) {
        indexBtn.addEventListener('click', function () {
            window.location.href = "/login";
        });
    }

    // 点击验证码刷新
    const captchaImg = document.getElementById('captchaImg');
    if (captchaImg) {
        console.log('找到验证码图片元素'); // 调试用

        captchaImg.addEventListener('click', function () {
            console.log('点击验证码'); // 调试用
            const url = this.dataset.url;
            const newSrc = url + "?t=" + new Date().getTime();
            console.log('新URL:', newSrc); // 调试用
            this.src = newSrc;
        });

        // 确保图片可见
        captchaImg.style.display = 'block';
        captchaImg.style.height = '40px';
    } else {
        console.log('未找到验证码图片元素'); // 调试用
    }
});