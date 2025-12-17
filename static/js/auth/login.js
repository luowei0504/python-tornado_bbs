document.addEventListener('DOMContentLoaded', function() {
    const tabs = document.querySelectorAll('.login-tabs span');
    const accountForm = document.querySelector('.account-form');
    const qrForm = document.querySelector('.qr-form');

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
