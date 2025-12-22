// 积分规则页面交互效果
$(document).ready(function() {
    // 卡片悬停效果增强
    $('.score-rule-card').hover(
        function() {
            $(this).find('.rule-icon').css({
                transform: 'scale(1.1)',
                transition: 'transform 0.3s ease'
            });
        },
        function() {
            $(this).find('.rule-icon').css({
                transform: 'scale(1)',
                transition: 'transform 0.3s ease'
            });
        }
    );
    
    // 平滑滚动到页面顶部
    function scrollToTop() {
        $('html, body').animate({
            scrollTop: 0
        }, 800);
    }
    
    // 页面加载完成后的动画效果
    setTimeout(function() {
        $('.score-rule-card').each(function(index) {
            $(this).css('opacity', '1');
            $(this).css('transform', 'translateY(0)');
        });
    }, 100);
    
    // 规则卡片点击效果
    $('.score-rule-card').click(function() {
        $(this).addClass('active');
        setTimeout(() => {
            $(this).removeClass('active');
        }, 200);
    });
    
    // 添加CSS动画效果到active类
    const style = document.createElement('style');
    style.textContent = `
        .score-rule-card.active {
            animation: pulse 0.2s ease;
        }
        
        @keyframes pulse {
            0% {
                transform: scale(1);
            }
            50% {
                transform: scale(1.02);
            }
            100% {
                transform: scale(1);
            }
        }
    `;
    document.head.appendChild(style);
    
    // 页面滚动进度条
    window.addEventListener('scroll', function() {
        const winScroll = document.body.scrollTop || document.documentElement.scrollTop;
        const height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        const scrolled = (winScroll / height) * 100;
        
        // 可以在这里添加滚动进度条效果
    });
    
    // 点击按钮时的反馈效果
    $('.btn').click(function(e) {
        e.preventDefault();
        const href = $(this).attr('href');
        const button = $(this);
        
        // 添加点击效果
        button.addClass('btn-clicked');
        setTimeout(() => {
            button.removeClass('btn-clicked');
            // 页面跳转
            window.location.href = href;
        }, 200);
    });
    
    // 添加按钮点击效果的CSS
    const btnStyle = document.createElement('style');
    btnStyle.textContent = `
        .btn-clicked {
            transform: scale(0.98);
            transition: transform 0.2s ease;
        }
    `;
    document.head.appendChild(btnStyle);
});
