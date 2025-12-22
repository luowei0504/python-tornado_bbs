// 排行榜页面交互效果

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    // 为排名项添加悬停动画效果
    const rankingItems = document.querySelectorAll('.ranking-item');
    rankingItems.forEach((item, index) => {
        // 添加延迟动画
        item.style.animationDelay = `${index * 0.05}s`;
        item.classList.add('fade-in');
        
        // 添加悬停效果
        item.addEventListener('mouseenter', function() {
            this.style.transform = 'translateX(10px)';
            this.style.transition = 'transform 0.2s ease';
        });
        
        item.addEventListener('mouseleave', function() {
            this.style.transform = 'translateX(0)';
        });
    });
    
    // 当前用户排名卡片动画
    const userRankingCard = document.querySelector('.current-user-ranking');
    if (userRankingCard) {
        userRankingCard.classList.add('slide-up');
    }
    
    // 搜索框交互
    const searchInput = document.querySelector('.ranking-search input');
    if (searchInput) {
        searchInput.addEventListener('focus', function() {
            this.parentElement.style.transform = 'scale(1.02)';
            this.parentElement.style.transition = 'transform 0.2s ease';
        });
        
        searchInput.addEventListener('blur', function() {
            this.parentElement.style.transform = 'scale(1)';
        });
    }
    
    // 积分规则折叠/展开功能
    const ruleSections = document.querySelectorAll('.rule-section');
    ruleSections.forEach(section => {
        const header = section.querySelector('h4');
        if (header) {
            header.style.cursor = 'pointer';
            
            // 点击标题展开/折叠内容
            header.addEventListener('click', function() {
                const ul = section.querySelector('ul');
                if (ul) {
                    ul.style.display = ul.style.display === 'none' ? 'block' : 'none';
                }
            });
        }
    });
    
    // 添加回到顶部按钮
    const backToTopButton = document.createElement('button');
    backToTopButton.className = 'back-to-top';
    backToTopButton.innerHTML = '↑';
    backToTopButton.style.cssText = `
        position: fixed;
        bottom: 30px;
        right: 30px;
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background-color: #667eea;
        color: white;
        border: none;
        font-size: 1.5rem;
        cursor: pointer;
        opacity: 0;
        visibility: hidden;
        transition: all 0.3s ease;
        z-index: 999;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
    `;
    
    document.body.appendChild(backToTopButton);
    
    // 滚动时显示/隐藏回到顶部按钮
    window.addEventListener('scroll', function() {
        if (window.pageYOffset > 300) {
            backToTopButton.style.opacity = '1';
            backToTopButton.style.visibility = 'visible';
        } else {
            backToTopButton.style.opacity = '0';
            backToTopButton.style.visibility = 'hidden';
        }
    });
    
    // 点击回到顶部
    backToTopButton.addEventListener('click', function() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
});

// 添加CSS动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes slideUp {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .ranking-item {
        animation: fadeIn 0.5s ease forwards;
    }
    
    .current-user-ranking {
        animation: slideUp 0.6s ease forwards;
    }
    
    .fade-in {
        opacity: 0;
    }
    
    .slide-up {
        opacity: 0;
    }
`;

document.head.appendChild(style);