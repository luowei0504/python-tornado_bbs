// static/ranking/rank.js
// 排行榜页面交互脚本

document.addEventListener('DOMContentLoaded', function() {
    // 添加悬停效果
    const rankItems = document.querySelectorAll('.article-rank-item, .author-rank-item');
    rankItems.forEach(item => {
        item.addEventListener('mouseenter', function() {
            this.style.backgroundColor = '#f5f5f5';
        });
        item.addEventListener('mouseleave', function() {
            this.style.backgroundColor = '';
        });
    });

    // 标签点击效果
    const tags = document.querySelectorAll('.tag-item');
    tags.forEach(tag => {
        tag.addEventListener('click', function(e) {
            e.preventDefault();
            const tagName = this.textContent.split(' ')[0];
            alert('正在搜索标签: ' + tagName);
            // 实际应该跳转到标签搜索页面
            // window.location.href = '/search?tag=' + encodeURIComponent(tagName);
        });
    });

    // 活跃用户点击效果
    const users = document.querySelectorAll('.active-user');
    users.forEach(user => {
        user.addEventListener('click', function() {
            const userName = this.querySelector('.user-name').textContent;
            alert('查看用户: ' + userName + ' 的个人主页');
            // 实际应该跳转到用户个人页面
            // window.location.href = '/user/' + encodeURIComponent(userName);
        });
    });

    // 文章点击效果
    const articleLinks = document.querySelectorAll('.article-info h3 a');
    articleLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            // 这里可以添加一些点击效果，比如添加点击动画
            this.style.color = '#e74c3c';
            setTimeout(() => {
                this.style.color = '';
            }, 200);
        });
    });

    // 统计卡片动画
    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            const number = this.querySelector('.number');
            if (number) {
                number.style.transform = 'scale(1.1)';
            }
        });
        
        card.addEventListener('mouseleave', function() {
            const number = this.querySelector('.number');
            if (number) {
                number.style.transform = 'scale(1)';
            }
        });
    });

    // 页面加载时的动画效果
    function animateOnLoad() {
        // 统计卡片逐个显示
        statCards.forEach((card, index) => {
            setTimeout(() => {
                card.style.opacity = '0';
                card.style.transform = 'translateY(20px)';
                card.style.display = 'block';
                
                setTimeout(() => {
                    card.style.transition = 'opacity 0.5s, transform 0.5s';
                    card.style.opacity = '1';
                    card.style.transform = 'translateY(0)';
                }, 50);
            }, index * 100);
        });

        // 排行榜部分动画
        const rankSections = document.querySelectorAll('.rank-section');
        rankSections.forEach((section, index) => {
            setTimeout(() => {
                section.style.opacity = '0';
                section.style.transform = 'translateY(30px)';
                section.style.display = 'block';
                
                setTimeout(() => {
                    section.style.transition = 'opacity 0.6s, transform 0.6s';
                    section.style.opacity = '1';
                    section.style.transform = 'translateY(0)';
                }, 100);
            }, (statCards.length * 100) + (index * 150));
        });
    }

    // 执行加载动画
    animateOnLoad();

    // 刷新按钮功能（如果需要）
    const refreshButton = document.getElementById('refresh-rank');
    if (refreshButton) {
        refreshButton.addEventListener('click', function() {
            this.innerHTML = '<span class="loading-text">刷新中...</span>';
            this.disabled = true;
            
            // 模拟刷新延迟
            setTimeout(() => {
                // 实际应该重新加载数据
                location.reload();
            }, 1500);
        });
    }
});