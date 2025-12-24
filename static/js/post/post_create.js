document.addEventListener('DOMContentLoaded', function() {
    const saveBtn = document.querySelector('.submit-btn');
    const form = document.querySelector('form');
    
    if (saveBtn && form) {
        saveBtn.addEventListener('click', function(e) {
            e.preventDefault();
            showUnifiedModal(
                '发布帖子',
                '是否确认发布此帖子？',
                function() {
                    form.submit();
                }
            );
        });
    }
});
