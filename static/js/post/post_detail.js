// 帖子详情页面JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // 点赞按钮事件
    const likeBtns = document.querySelectorAll('.btn-like');
    likeBtns.forEach(likeBtn => {
        likeBtn.addEventListener('click', async function() {
            const postId = this.getAttribute('data-post-id');
            const commentId = this.getAttribute('data-comment-id');
            
            // 如果是评论点赞，不需要postId；如果是帖子点赞，需要postId
            if (!commentId && !postId) return;
            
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

    // 收藏按钮事件
    const favoriteBtns = document.querySelectorAll('.btn-favorite');
    favoriteBtns.forEach(favoriteBtn => {
        favoriteBtn.addEventListener('click', async function() {
            const postId = this.getAttribute('data-post-id');
            
            if (!postId) return;
            
            try {
                const response = await fetch('/api/post/favorite', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        post_id: postId
                    })
                });
                
                if (response.ok) {
                    const data = await response.json();
                    if (data.success) {
                        // 更新按钮样式
                        if (data.favorited) {
                            this.style.backgroundColor = '#fff3e0';
                            this.style.color = '#ff9800';
                        } else {
                            this.style.backgroundColor = '';
                            this.style.color = '';
                        }
                    } else {
                        alert('操作失败: ' + (data.message || '未知错误'));
                    }
                } else {
                    alert('请求失败，请稍后重试');
                }
            } catch (error) {
                console.error('收藏请求失败:', error);
                alert('网络错误，请稍后重试');
            }
        });
    });

    // 关注按钮事件
    const followBtn = document.querySelector('.btn-follow');
    if (followBtn) {
        followBtn.addEventListener('click', async function() {
            const userId = this.getAttribute('data-user-id');
            const username = this.getAttribute('data-username');
            
            if (!userId) return;
            
            // 判断当前是关注还是取消关注
            const isFollowing = this.textContent.includes('已关注');
            const action = isFollowing ? 'unfollow' : 'follow';
            
            try {
                const response = await fetch('/api/user/follow', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: `target_user_id=${userId}&action=${action}`
                });
                
                if (response.ok) {
                    const data = await response.json();
                    if (data.success) {
                        // 更新按钮样式和文本
                        if (action === 'follow') {
                            this.textContent = '✅ 已关注';
                            this.style.background = '#f0f0f0';
                            this.style.color = '#666';
                            
                            // 更新粉丝数显示
                            updateFollowerCount(1);
                        } else {
                            this.textContent = '➕ 关注';
                            this.style.background = '';
                            this.style.color = '';
                            
                            // 更新粉丝数显示
                            updateFollowerCount(-1);
                        }
                        
                        // 显示成功消息
                        showNotification(data.message, 'success');
                    } else {
                        showNotification('操作失败: ' + (data.message || '未知错误'), 'error');
                    }
                } else {
                    showNotification('请求失败，请稍后重试', 'error');
                }
            } catch (error) {
                console.error('关注请求失败:', error);
                showNotification('网络错误，请稍后重试', 'error');
            }
        });
    }
    
    // 更新粉丝数显示
    function updateFollowerCount(change) {
        const authorStats = document.querySelector('.author-stats');
        if (authorStats) {
            const followerSpan = Array.from(authorStats.children).find(span => 
                span.textContent.includes('粉丝数')
            );
            if (followerSpan) {
                const currentCount = parseInt(followerSpan.textContent.match(/粉丝数: (\d+)/)[1]);
                const newCount = Math.max(0, currentCount + change);
                followerSpan.textContent = `粉丝数: ${newCount}`;
            }
        }
    }
    
    // 显示通知消息
    function showNotification(message, type = 'info') {
        // 创建通知元素
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;
        
        // 设置样式
        notification.style.position = 'fixed';
        notification.style.top = '20px';
        notification.style.right = '20px';
        notification.style.padding = '10px 20px';
        notification.style.borderRadius = '4px';
        notification.style.color = '#fff';
        notification.style.zIndex = '1000';
        notification.style.opacity = '0';
        notification.style.transition = 'opacity 0.3s ease';
        
        // 根据类型设置背景色
        switch (type) {
            case 'success':
                notification.style.backgroundColor = '#4caf50';
                break;
            case 'error':
                notification.style.backgroundColor = '#f44336';
                break;
            default:
                notification.style.backgroundColor = '#2196f3';
        }
        
        // 添加到页面
        document.body.appendChild(notification);
        
        // 显示动画
        setTimeout(() => {
            notification.style.opacity = '1';
        }, 10);
        
        // 3秒后自动消失
        setTimeout(() => {
            notification.style.opacity = '0';
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 300);
        }, 3000);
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
                            
                            // 重新绑定回复按钮事件
                            bindReplyButtons();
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
    
    // 绑定回复按钮事件
    function bindReplyButtons() {
        const replyBtns = document.querySelectorAll('.btn-reply');
        replyBtns.forEach(btn => {
            // 先移除已有的事件监听器，避免重复绑定
            const newBtn = btn.cloneNode(true);
            btn.parentNode.replaceChild(newBtn, btn);
            
            newBtn.addEventListener('click', function() {
                const commentId = this.getAttribute('data-comment-id');
                const commentItem = this.closest('.comment-item');
                
                // 检查是否已经存在回复输入框
                if (commentItem.querySelector('.reply-form')) {
                    return;
                }
                
                // 创建回复输入框
                const replyFormHtml = `
                    <div class="reply-form">
                        <textarea class="reply-content" placeholder="写下你的回复..." rows="2"></textarea>
                        <div class="reply-actions">
                            <button class="btn btn-sm btn-primary btn-submit-reply" data-comment-id="${commentId}">提交回复</button>
                            <button class="btn btn-sm btn-secondary btn-cancel-reply">取消</button>
                        </div>
                    </div>
                `;
                
                // 在评论内容后添加回复表单
                const commentContent = commentItem.querySelector('.comment-content');
                commentContent.insertAdjacentHTML('afterend', replyFormHtml);
                
                // 绑定回复表单的事件
                bindReplyFormEvents();
            });
        });
    }
    
    // 绑定回复表单的事件
    function bindReplyFormEvents() {
        // 提交回复
        const submitReplyBtns = document.querySelectorAll('.btn-submit-reply');
        submitReplyBtns.forEach(btn => {
            btn.addEventListener('click', async function() {
                const replyContent = this.closest('.reply-form').querySelector('.reply-content');
                const commentId = this.getAttribute('data-comment-id');
                const postId = document.querySelector('.btn-submit-comment').getAttribute('data-post-id');
                
                if (!replyContent || !replyContent.value.trim() || !commentId || !postId) {
                    alert('请输入回复内容');
                    return;
                }
                
                const content = replyContent.value.trim();
                
                try {
                    const response = await fetch('/api/post/comment', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            post_id: postId,
                            content: content,
                            parent_id: commentId
                        })
                    });
                    
                    if (response.ok) {
                        const data = await response.json();
                        if (data.success) {
                            // 获取评论项和回复容器
                            const commentItem = this.closest('.comment-item');
                            const replyForm = this.closest('.reply-form');
                            
                            // 删除回复表单
                            replyForm.remove();
                            
                            // 查找或创建回复列表
                            let repliesContainer = commentItem.querySelector('.comment-replies');
                            if (!repliesContainer) {
                                repliesContainer = document.createElement('div');
                                repliesContainer.className = 'comment-replies';
                                commentItem.appendChild(repliesContainer);
                            }
                            
                            // 添加新回复
                            const newReply = data.comment;
                            const replyHtml = `
                                <div class="comment-item reply-item">
                                    <div class="comment-meta">
                                        <span class="comment-author">${escapeHtml(newReply.username)}</span>
                                        <span class="comment-date">${escapeHtml(newReply.created_at)}</span>
                                    </div>
                                    <div class="comment-content">
                                        ${escapeHtml(newReply.content)}
                                    </div>
                                    <div class="comment-actions">
                                        <button class="btn btn-sm btn-like" data-comment-id="${newReply.id}" data-post-id="${postId}">👍 0</button>
                                        <button class="btn btn-sm btn-reply" data-comment-id="${newReply.id}">回复</button>
                                    </div>
                                </div>
                            `;
                            
                            repliesContainer.insertAdjacentHTML('beforeend', replyHtml);
                            
                            // 更新帖子的评论数
                            const postComments = document.querySelector('.post-comments');
                            if (postComments) {
                                const newCommentCount = postComments.textContent.match(/评论: (\d+)/);
                                if (newCommentCount) {
                                    const newCount = parseInt(newCommentCount[1]) + 1;
                                    postComments.textContent = `评论: ${newCount}`;
                                }
                            }
                            
                            // 重新绑定回复按钮事件
                            bindReplyButtons();
                        } else {
                            alert('回复提交失败: ' + (data.message || '未知错误'));
                        }
                    } else {
                        alert('请求失败，请稍后重试');
                    }
                } catch (error) {
                    console.error('回复提交失败:', error);
                    alert('网络错误，请稍后重试');
                }
            });
        });
        
        // 取消回复
        const cancelReplyBtns = document.querySelectorAll('.btn-cancel-reply');
        cancelReplyBtns.forEach(btn => {
            btn.addEventListener('click', function() {
                const replyForm = this.closest('.reply-form');
                replyForm.remove();
            });
        });
    }
    
    // 初始化回复按钮事件
    bindReplyButtons();
    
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