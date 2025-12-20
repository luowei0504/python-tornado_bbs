// 帖子详情页面JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // 点赞按钮事件
    const likeBtn = document.querySelector('.btn-like');
    if (likeBtn) {
        likeBtn.addEventListener('click', function() {
            // 这里可以添加点赞功能的AJAX请求
            alert('点赞功能已触发');
            // 更新点赞数逻辑
        });
    }

    // 评论按钮事件
    const commentBtn = document.querySelector('.btn-comment');
    if (commentBtn) {
        commentBtn.addEventListener('click', function() {
            // 滚动到评论区
            const commentsSection = document.querySelector('.comments-section');
            if (commentsSection) {
                commentsSection.scrollIntoView({ behavior: 'smooth' });
                // 聚焦到评论输入框
                const commentTextarea = document.querySelector('.comment-form textarea');
                if (commentTextarea) {
                    commentTextarea.focus();
                }
            }
        });
    }

    // 分享按钮事件
    const shareBtn = document.querySelector('.btn-share');
    if (shareBtn) {
        shareBtn.addEventListener('click', function() {
            // 分享功能
            if (navigator.share) {
                navigator.share({
                    title: document.title,
                    text: '查看这篇有趣的帖子',
                    url: window.location.href
                })
                .then(() => console.log('分享成功'))
                .catch((error) => console.log('分享失败:', error));
            } else {
                //  fallback: 复制链接到剪贴板
                navigator.clipboard.writeText(window.location.href)
                .then(() => {
                    alert('链接已复制到剪贴板');
                })
                .catch(err => {
                    console.error('无法复制链接:', err);
                    alert('无法复制链接，请手动复制');
                });
            }
        });
    }

    // 关注按钮事件
    const followBtn = document.querySelector('.btn-follow');
    if (followBtn) {
        followBtn.addEventListener('click', function() {
            // 这里可以添加关注功能的AJAX请求
            if (followBtn.textContent.includes('关注')) {
                followBtn.textContent = '已关注';
                followBtn.style.background = '#f0f0f0';
                followBtn.style.color = '#666';
            } else {
                followBtn.textContent = '➕ 关注';
                followBtn.style.background = 'linear-gradient(135deg, #6a11cb, #2575fc)';
                followBtn.style.color = '#fff';
            }
        });
    }

    // 提交评论按钮事件
    const submitCommentBtn = document.querySelector('.btn-submit-comment');
    if (submitCommentBtn) {
        submitCommentBtn.addEventListener('click', function() {
            const commentTextarea = document.querySelector('.comment-form textarea');
            if (commentTextarea && commentTextarea.value.trim()) {
                // 这里可以添加提交评论的AJAX请求
                alert('评论已提交');
                // 清空输入框
                commentTextarea.value = '';
            } else {
                alert('请输入评论内容');
            }
        });
    }

    // 评论输入框回车提交
    const commentTextarea = document.querySelector('.comment-form textarea');
    if (commentTextarea) {
        commentTextarea.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                // Ctrl+Enter 或 Cmd+Enter 提交评论
                const submitCommentBtn = document.querySelector('.btn-submit-comment');
                if (submitCommentBtn) {
                    submitCommentBtn.click();
                }
            }
        });
    }

    // 图片查看功能
    const postImages = document.querySelectorAll('.post-content img');
    postImages.forEach(img => {
        img.addEventListener('click', function() {
            // 这里可以添加图片预览功能
            console.log('图片查看功能已触发');
        });
    });

    // 平滑滚动
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            document.querySelector(this.getAttribute('href')).scrollIntoView({
                behavior: 'smooth'
            });
        });
    });

    // 删除帖子按钮事件
    const deleteBtn = document.querySelector('.delete-btn');
    if (deleteBtn) {
        deleteBtn.addEventListener('click', function() {
            const postId = this.getAttribute('data-post-id');
            
            // 显示统一模态框
            showUnifiedModal(
                '删除帖子',
                '确定要删除此帖子吗？此操作不可恢复。',
                function() {
                    // 确认后跳转到删除页面
                    window.location.href = `/post/delete/${postId}`;
                }
            );
        });
    }
});