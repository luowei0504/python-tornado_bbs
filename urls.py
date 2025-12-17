from handlers.index import IndexHandler, ProfileHandler, ContactHandler
from handlers.auth import LoginHandler, RegisterHandler
from handlers.user import UserHandler
from handlers.ranking import RankHandler

class URLPatterns:
    urlpatterns = [
        # 首页
        (r"/", IndexHandler, {}, "index"),
        # 关于我们
        (r"/about", ProfileHandler),
        # 联系我们
        (r"/contact", ContactHandler),
        # 个人页面
        (r"/profile", ProfileHandler),
        # 登录
        (r"/login", LoginHandler, {}, "login"),
        # 注册
        (r"/register", RegisterHandler, {}, "register"),
        # 排行榜
        (r"/ranking", RankHandler, {}, "ranking"),
        # 用户页面
        (r"/user", UserHandler),
        # 帖子列表
        # (r"/posts", PostListHandler),
    ]
