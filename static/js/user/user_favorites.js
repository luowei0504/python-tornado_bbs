// 取消收藏功能
document.addEventListener('DOMContentLoaded', function() {
    const unfavoriteButtons = document.querySelectorAll('.btn-unfavorite');
    
    unfavoriteButtons.forEach(button => {
        button.addEventListener('click', function() {
            const postId = this.getAttribute('data-post-id');
            
            // 显示确认模态框
            showUnifiedModal(
                '取消收藏确认',
                '确定要取消收藏这篇文章吗？',
                function() {
                    // 确认回调：执行取消收藏操作
                    cancelFavorite(postId, button);
                },
                0 // 不设置延迟
            );
        });
    });
    
    // 取消收藏的AJAX请求
    function cancelFavorite(postId, button) {
        // 禁用按钮，防止重复点击
        button.disabled = true;
        button.textContent = '处理中...';
        
        // 发送POST请求到收藏API
        fetch('/api/post/favorite', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ post_id: postId })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success && !data.favorited) {
                // 成功取消收藏，移除该收藏项
                const favoriteItem = button.closest('.favorite-item');
                if (favoriteItem) {
                    favoriteItem.remove();
                    
                    // 检查是否还有收藏项，如果没有则显示空状态
                    const favoritesList = document.querySelector('.favorites-list');
                    if (favoritesList && favoritesList.children.length === 0) {
                        window.location.reload(); // 刷新页面显示空状态
                    }
                }
            } else {
                // 失败，恢复按钮状态并显示错误信息
                button.disabled = false;
                button.textContent = '取消收藏';
                showUnifiedModal(
                    '操作失败',
                    '取消收藏失败，请稍后重试。',
                    null,
                    0
                );
            }
        })
        .catch(error => {
            // 网络错误或其他异常
            button.disabled = false;
            button.textContent = '取消收藏';
            showUnifiedModal(
                '操作失败',
                '网络错误，请稍后重试。',
                null,
                0
            );
        });
    }
});