document.addEventListener('DOMContentLoaded', function() {
    const saveBtn = document.querySelector('.submit-btn');
    const form = document.querySelector('form');
    
    if (saveBtn && form) {
        saveBtn.addEventListener('click', function(e) {
            e.preventDefault();
            showUnifiedModal(
                '保存修改',
                '是否保存当前修改内容？',
                function() {
                    form.submit();
                }
            );
        });
    }
});
