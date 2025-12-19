from handlers.index import IndexHandler
from handlers.auth import LoginHandler, RegisterHandler, CaptchaHandler, LogoutHandler
from handlers.user import UserHandler, PostDetailHandler, PostCreateHandler, PostEditHandler
from handlers.ranking import RankHandler
from handlers.tag import TagHandler
from handlers.about import ProfileHandler, ContactHandler
class URLPatterns:
    urlpatterns = [
        # 首页
        (r"/", IndexHandler, {}, "index"),
        # 关于我们
        (r"/about", ProfileHandler, {}, "about"),
        # 联系我们
        (r"/contact", ContactHandler, {}, "contact"),
        # 个人页面
        (r"/profile", ProfileHandler, {}, "profile"),
        # 登录
        (r"/login", LoginHandler, {}, "login"),
        # 注册
        (r"/register", RegisterHandler, {}, "register"),
        # 生成验证码图片API
        (r"/api/captcha", CaptchaHandler, {}, "captcha"),
        # 退出登录
        (r"/logout", LogoutHandler, {}, "logout"),

        # 排行榜
        (r"/ranking", RankHandler, {}, "ranking"),
        # 用户页面
        (r"/user", UserHandler),
        # 帖子列表
        # (r"/posts", PostListHandler),
        # 文章详情页
        (r"/post", PostDetailHandler, {}, "blog.view_article"),
        (r"/post/(\d+)", PostDetailHandler),
        # 创建帖子
        (r"/post/create", PostCreateHandler),
        # 编辑帖子
        (r"/post/edit/(\d+)", PostEditHandler),
        # 标签页面
        (r"/tags/(\d+)", TagHandler)
    ]
