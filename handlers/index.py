from handlers.base import BaseHandler


class IndexHandler(BaseHandler):
    def get(self):
        # 模拟数据 - 实际应从数据库获取
        hot_posts = [
            {
                "title": "Python异步编程的最佳实践",
                "category": "技术讨论",
                "author": "Python大神",
                "time": "2小时前",
                "views": 1234,
                "comments": 56,
                "likes": 89
            },
            {
                "title": "Tornado框架深度解析",
                "category": "技术讨论",
                "author": "Web开发者",
                "time": "5小时前",
                "views": 987,
                "comments": 34,
                "likes": 67
            }
        ]

        recent_posts = [
            {
                "title": "今天天气真好",
                "category": "生活分享",
                "author": "阳光少年",
                "time": "10分钟前",
                "avatar": None,
                "views": 12,
                "comments": 3
            }
        ]

        stats = {
            "total_posts": 12345,
            "total_users": 5678,
            "total_comments": 78901
        }

        online_users = ["张三", "李四", "王五", "赵六", "孙七"]

        hot_tags = [
            {"name": "Python", "count": 123},
            {"name": "Tornado", "count": 89},
            {"name": "Web开发", "count": 156}
        ]

        # 提供模板所需的变量
        welcome_msg = "欢迎来到MC论坛"
        articles = []  # 空文章列表
        current_user = None  # 当前用户
        pagination = {
            "pages": 1,
            "page": 1,
            "has_prev": False,
            "prev_num": None,
            "has_next": False,
            "next_num": None,
            "iter_pages": [],
            "total": 0
        }
        
        self.render("index.html",
                    hot_posts=hot_posts,
                    recent_posts=recent_posts,
                    stats=stats,
                    online_users=online_users,
                    hot_tags=hot_tags,
                    welcome_msg=welcome_msg,
                    articles=articles,
                    current_user=current_user,
                    pagination=pagination)


class ProfileHandler(BaseHandler):
    def get(self):
        stats = {
            "total_users": 5678,
            "total_posts": 12345,
            "total_comments": 78901,
            "online_users": 156
        }
        self.render("profile.html", stats=stats)