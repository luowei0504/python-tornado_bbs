// 为注销账号按钮添加统一模态框确认
function initDeleteAccountButton() {
    const deleteAccountBtn = document.getElementById('delete-account-btn');
    if (deleteAccountBtn) {
        deleteAccountBtn.addEventListener('click', function() {
            // 使用统一模态框，添加5秒延迟
            showUnifiedModal(
                '确认注销账号',
                '注销账号后，您的所有数据将被标记为已删除，该操作不可恢复。\n请确认您是否要继续注销账号？',
                function() {
                    // 确认后跳转到注销页面
                    window.location.href = '/account/delete';
                },
                5 // 5秒延迟
            );
        });
    }
}

// 显示帖子删除确认模态框
function showPostDeleteModal(postId) {
    // 使用统一模态框
    showUnifiedModal(
        '确认删除帖子',
        '删除帖子后，该操作不可恢复。\n请确认您是否要继续删除该帖子？',
        function() {
            // 确认后跳转到删除页面
            window.location.href = `/post/delete/${postId}`;
        }
    );
}

// 初始化帖子删除按钮
function initPostDeleteButtons() {
    const deleteButtons = document.querySelectorAll('.btn-danger[data-post-id]:not(.btn-unfavorite)');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function() {
            const postId = this.getAttribute('data-post-id');
            showPostDeleteModal(postId);
        });
    });
}

// 页面加载完成后初始化
window.addEventListener('DOMContentLoaded', function() {
    initDeleteAccountButton();
    initPostDeleteButtons();
});