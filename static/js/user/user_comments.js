document.addEventListener('DOMContentLoaded', function() {
    // 点击被删除帖子的评论链接时显示确认模态框
    document.querySelectorAll(".comment-post-link").forEach(link => {
        link.addEventListener("click", e => {
            e.preventDefault();
            const commentId = link.getAttribute("data-comment-id");
            showUnifiedModal(
                '确认删除',
                '该帖子已被删除，是否删除该评论？',
                () => deleteComment(commentId),
                0
            );
        });
    });

    // 评论删除按钮事件
    document.querySelectorAll('.comment-delete-btn').forEach(btn => {
        btn.addEventListener('click', e => {
            e.preventDefault();
            const commentId = btn.closest('.comment-item').dataset.commentId;
            showUnifiedModal(
                '确认删除',
                '确定要删除这条评论吗？',
                () => deleteComment(commentId),
                0
            );
        });
    });

    // 编辑按钮点击事件
    document.querySelectorAll('.comment-edit-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const commentItem = btn.closest('.comment-item');
            const contentView = commentItem.querySelector('.comment-content-view');
            const contentEdit = commentItem.querySelector('.comment-content-edit');
            const editBtn = commentItem.querySelector('.comment-edit-btn');
            const deleteBtn = commentItem.querySelector('.comment-delete-btn');
            const editActions = commentItem.querySelector('.comment-edit-actions');

            contentView.style.display = 'none';
            contentEdit.style.display = 'block';
            editBtn.style.display = 'none';
            deleteBtn.style.display = 'none';
            editActions.style.display = 'inline-block';

            // 自动聚焦到textarea
            const textarea = contentEdit.querySelector('.comment-edit-textarea');
            textarea.focus();
            textarea.setSelectionRange(textarea.value.length, textarea.value.length);
        });
    });

    // 取消按钮点击事件
    document.querySelectorAll('.comment-cancel-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const commentItem = btn.closest('.comment-item');
            const contentView = commentItem.querySelector('.comment-content-view');
            const contentEdit = commentItem.querySelector('.comment-content-edit');
            const editBtn = commentItem.querySelector('.comment-edit-btn');
            const deleteBtn = commentItem.querySelector('.comment-delete-btn');
            const editActions = commentItem.querySelector('.comment-edit-actions');

            contentView.style.display = 'block';
            contentEdit.style.display = 'none';
            editBtn.style.display = 'inline-block';
            deleteBtn.style.display = 'inline-block';
            editActions.style.display = 'none';
        });
    });

    // 保存按钮点击事件
    document.querySelectorAll('.comment-save-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const commentItem = btn.closest('.comment-item');
            const commentId = commentItem.dataset.commentId;
            const textarea = commentItem.querySelector('.comment-edit-textarea');
            const newContent = textarea.value.trim();

            if (!newContent) {
                alert('评论内容不能为空');
                textarea.focus();
                return;
            }

            fetch(`/user/comment/edit/${commentId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: `content=${encodeURIComponent(newContent)}`
            })
            .then(response => {
                if (response.ok) {
                    const contentView = commentItem.querySelector('.comment-content-view');
                    contentView.textContent = newContent;

                    const contentEdit = commentItem.querySelector('.comment-content-edit');
                    const editBtn = commentItem.querySelector('.comment-edit-btn');
                    const deleteBtn = commentItem.querySelector('.comment-delete-btn');
                    const editActions = commentItem.querySelector('.comment-edit-actions');

                    contentView.style.display = 'block';
                    contentEdit.style.display = 'none';
                    editBtn.style.display = 'inline-block';
                    deleteBtn.style.display = 'inline-block';
                    editActions.style.display = 'none';
                } else {
                    alert('保存评论失败，请重试');
                }
            })
            .catch(error => {
                console.error('保存评论时发生错误:', error);
                alert('保存评论失败，请重试');
            });
        });
    });
});

function deleteComment(commentId) {
    fetch("/comment/delete/" + commentId, {
        method: "POST",
        headers: { "Content-Type": "application/json" }
    }).then(response => {
        if (response.ok) {
            window.location.reload();
        } else {
            showUnifiedModal('操作失败', '删除评论失败，请稍后重试。', null, 0);
        }
    }).catch(error => {
        showUnifiedModal('网络错误', '网络连接失败，请检查网络后重试。', null, 0);
    });
}