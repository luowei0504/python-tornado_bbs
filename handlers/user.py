import tornado.web
from tornado.web import authenticated


class UserHandler(tornado.web.RequestHandler):
    @authenticated
    def get(self):
        # 模拟用户数据
        user = {
            "username": self.current_user.decode() if isinstance(self.current_user, bytes) else self.current_user,
            "nickname": "Tornado学习者",
            "level": 5,
            "vip_level": 1,
            "bio": "热爱编程，喜欢学习新技术",
            "post_count": 23,
            "comment_count": 156,
            "follower_count": 42,
            "avatar": None
        }

        # 模拟帖子数据
        my_posts = [
            {
                "title": "我的第一篇Tornado学习笔记",
                "created_at": "2024-01-15",
                "views": 123,
                "comments": 12
            }
        ]

        # 模拟评论数据
        my_comments = [
            {
                "post_title": "Python异步编程指南",
                "content": "这篇文章对我帮助很大！",
                "created_at": "2024-01-14",
                "likes": 5
            }
        ]

        # 模拟动态数据
        activities = [
            {
                "icon": "heart",
                "title": "点赞了文章",
                "time": "2小时前",
                "description": "点赞了《Tornado框架深度解析》"
            }
        ]

        # 模拟关注数据
        following = []

        self.render("user.html",
                    user=user,
                    my_posts=my_posts,
                    my_comments=my_comments,
                    activities=activities,
                    following=following)