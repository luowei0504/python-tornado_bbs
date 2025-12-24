from handlers.index import IndexHandler
from handlers.auth import LoginHandler, RegisterHandler, CaptchaHandler, LogoutHandler
from handlers.user import UserHandler, UserCommentsHandler, UserFavoritesHandler, UserFollowingHandler, UserFollowersHandler, AccountDeleteHandler, UserProfileHandler, CommentEditHandler, CommentDeleteHandler, FollowHandler, UserProfileAPIHandler
from handlers.post import PostDetailHandler, PostCreateHandler, PostEditHandler, PostDeleteHandler, PostLikeHandler, PostCommentHandler, CommentDeleteHandler as PostCommentDeleteHandler, CommentLikeHandler, PostFavoriteHandler
from handlers.ranking import RankHandler,ScoreRulesHandler
from handlers.tag import TagHandler
from handlers.about import ProfileHandler, ContactHandler
from handlers.notification_handler import NotificationHandler, NotificationAPIHandler
class URLPatterns:
    urlpatterns = [
        # 首页
        (r"/", IndexHandler, {}, "index"),

        # 关于我们
        (r"/about", ProfileHandler, {}, "about"),
        # 联系我们
        (r"/contact", ContactHandler, {}, "contact"),

        # 排行榜
        (r"/ranking", RankHandler, {}, "ranking"),
        # 积分规则
        (r"/score/rules", ScoreRulesHandler, {}, "score_rules"),

       
        # 登录
        (r"/login", LoginHandler, {}, "login"),
        # 注册
        (r"/register", RegisterHandler, {}, "register"),
        # 生成验证码图片API
        (r"/api/captcha", CaptchaHandler, {}, "captcha"),
        # 退出登录
        (r"/logout", LogoutHandler, {}, "logout"),

        # 用户页面 - 帖子
        (r"/user", UserHandler),
        # 用户页面 - 评论
        (r"/user/comments", UserCommentsHandler),
        # 用户页面 - 收藏
        (r"/user/favorites", UserFavoritesHandler),
        # 用户页面 - 关注
        (r"/user/following", UserFollowingHandler),
        # 用户页面 - 粉丝
        (r"/user/followers", UserFollowersHandler),
        # 个人资料
        (r"/user/profile", UserProfileHandler),
        # 账号注销
        (r"/account/delete", AccountDeleteHandler),
        # 编辑评论
        (r"/user/comment/edit/(\d+)", CommentEditHandler),
        # 删除评论
        (r"/user/comment/delete/(\d+)", CommentDeleteHandler),



        # 文章详情页
        (r"/post", PostDetailHandler, {}, "blog.view_article"),
        (r"/post/(\d+)", PostDetailHandler),
        # 创建帖子
        (r"/post/create", PostCreateHandler, {}, "post_create"),
        # 编辑帖子
        (r"/post/edit/(\d+)", PostEditHandler),
        # 删除帖子
        (r"/post/delete/(\d+)", PostDeleteHandler),
        # 帖子点赞
        (r"/api/post/like", PostLikeHandler),
        # 帖子收藏
        (r"/api/post/favorite", PostFavoriteHandler),
        # 帖子评论
        (r"/api/post/comment", PostCommentHandler),
        # 评论点赞
        (r"/api/comment/like", CommentLikeHandler),
        # 删除评论 (API方式和页面方式)
        (r"/api/comment/delete/(\d+)", PostCommentDeleteHandler),
        (r"/comment/delete/(\d+)", PostCommentDeleteHandler),
        # 关注/取消关注
        (r"/api/user/follow", FollowHandler),
        (r"/api/user/unfollow", FollowHandler),
        # 获取用户资料API
        (r"/api/user/(\d+)/profile", UserProfileAPIHandler),
        # 通知长轮询API
        (r"/api/notifications", NotificationHandler),
        # 通知API
        (r"/api/notifications/unread", NotificationAPIHandler),
        (r"/api/notifications/(\d+)/read", NotificationAPIHandler),
        (r"/api/notifications/read_all", NotificationAPIHandler),
        # 标签页面
        (r"/tags/(\d+)", TagHandler)
    ]