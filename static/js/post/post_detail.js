// 帖子详情页面JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // 点赞按钮事件
    const likeBtns = document.querySelectorAll('.btn-like');
    likeBtns.forEach(likeBtn => {
        likeBtn.addEventListener('click', async function() {
            const postId = this.getAttribute('data-post-id');
            const commentId = this.getAttribute('data-comment-id');
            
            if (!postId) return;
            
            try {
                const url = commentId ? '/api/comment/like' : '/api/post/like';
                const response = await fetch(url, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        post_id: postId,
                        comment_id: commentId
                    })
                });
                
                if (response.ok) {
                    const data = await response.json();
                    if (data.success) {
                        // 更新按钮样式和点赞数
                        if (data.liked) {
                            this.style.backgroundColor = '#e8f5e9';
                            this.style.color = '#2e7d32';
                        } else {
                            this.style.backgroundColor = '';
                            this.style.color = '';
                        }
                        
                        // 更新点赞数显示
                        if (commentId) {
                            // 更新评论点赞数
                            const likeCountText = this.textContent.match(/👍\s*(\d+)/);
                            if (likeCountText) {
                                const newCount = parseInt(likeCountText[1]) + (data.liked ? 1 : -1);
                                this.textContent = `👍 ${newCount}`;
                            }
                        } else {
                            // 更新帖子点赞数显示
                            const postLikes = document.querySelector('.post-likes');
                            if (postLikes) {
                                const newLikeCount = postLikes.textContent.match(/点赞: (\d+)/);
                                if (newLikeCount) {
                                    const newCount = parseInt(newLikeCount[1]) + (data.liked ? 1 : -1);
                                    postLikes.textContent = `点赞: ${newCount}`;
                                }
                            }
                        }
                    } else {
                        alert('操作失败: ' + (data.message || '未知错误'));
                    }
                } else {
                    alert('请求失败，请稍后重试');
                }
            } catch (error) {
                console.error('点赞请求失败:', error);
                alert('网络错误，请稍后重试');
            }
        });
    });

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
        submitCommentBtn.addEventListener('click', async function() {
            const commentTextarea = document.querySelector('#comment-content');
            const postId = this.getAttribute('data-post-id');
            
            if (!commentTextarea || !commentTextarea.value.trim() || !postId) {
                alert('请输入评论内容');
                return;
            }
            
            const content = commentTextarea.value.trim();
            
            try {
                const response = await fetch('/api/post/comment', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        post_id: postId,
                        content: content
                    })
                });
                
                if (response.ok) {
                    const data = await response.json();
                    if (data.success) {
                        // 清空输入框
                        commentTextarea.value = '';
                        
                        // 更新评论数显示
                        const postComments = document.querySelector('.post-comments');
                        if (postComments) {
                            const newCommentCount = postComments.textContent.match(/评论: (\d+)/);
                            if (newCommentCount) {
                                const newCount = parseInt(newCommentCount[1]) + 1;
                                postComments.textContent = `评论: ${newCount}`;
                            }
                        }
                        
                        // 添加新评论到评论列表
                        const commentsList = document.querySelector('.comments-list');
                        if (commentsList) {
                            const newComment = data.comment;
                            const commentHtml = `
                                <div class="comment-item">
                                    <div class="comment-meta">
                                        <span class="comment-author">${escapeHtml(newComment.username)}</span>
                                        <span class="comment-date">${escapeHtml(newComment.created_at)}</span>
                                    </div>
                                    <div class="comment-content">
                                        ${escapeHtml(newComment.content)}
                                    </div>
                                    <div class="comment-actions">
                                        <button class="btn btn-sm btn-like" data-comment-id="${newComment.id}" data-post-id="${postId}">👍 0</button>
                                        <button class="btn btn-sm btn-reply" data-comment-id="${newComment.id}">回复</button>
                                    </div>
                                </div>
                            `;
                            
                            // 检查是否有"暂无评论"提示
                            const noComments = commentsList.querySelector('.no-comments');
                            if (noComments) {
                                noComments.remove();
                            }
                            
                            // 添加新评论
                            commentsList.insertAdjacentHTML('beforeend', commentHtml);
                        }
                        
                    } else {
                        alert('评论提交失败: ' + (data.message || '未知错误'));
                    }
                } else {
                    alert('请求失败，请稍后重试');
                }
            } catch (error) {
                console.error('评论提交失败:', error);
                alert('网络错误，请稍后重试');
            }
        });
    }
    
    // 简单的HTML转义函数
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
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