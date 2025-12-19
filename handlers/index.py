from handlers.base import BaseHandler
from services.post_service import post_service

# 首页
class IndexHandler(BaseHandler):
    async def get(self):
        # 获取页码参数
        page = self.get_argument('page', 1)
        try:
            page = int(page)
        except ValueError:
            page = 1

        # 从服务层获取帖子列表和分页数据
        posts_result = await post_service.get_posts_with_pagination(page=page, page_size=10)
        articles = posts_result['posts']
        pagination = posts_result['pagination']

        # 从服务层获取热门帖子
        hot_posts = await post_service.get_hot_posts(days=7, limit=5)

        # 从服务层获取统计信息
        stats = await post_service.get_site_statistics()

        # 从服务层获取热门标签
        hot_tags = await post_service.get_hot_tags(limit=10)

        # 提供模板所需的变量
        welcome_msg = "欢迎来到MC论坛"
        current_user = self.get_current_user()  # 从BaseHandler获取当前用户
        online_users = []  # 暂时不实现在线用户功能
        
        # 获取当前用户信息
        current_user_info = None
        if current_user:
            try:
                # 从服务层获取完整的用户信息
                user_id = int(current_user)
                from services.user_service import user_service
                current_user_info = await user_service.get_user_by_id(user_id)
            except (ValueError, Exception) as e:
                current_user_info = None
        
        self.render("index.html",
                    hot_posts=hot_posts,
                    recent_posts=articles,
                    stats=stats,
                    online_users=online_users,
                    hot_tags=hot_tags,
                    welcome_msg=welcome_msg,
                    articles=articles,
                    current_user=current_user,
                    current_user_info=current_user_info,
                    pagination=pagination)

# 关于我们
class ProfileHandler(BaseHandler):
    def get(self):
        stats = {
            "total_users": 5678,
            "total_posts": 12345,
            "total_comments": 78901,
            "online_users": 156
        }
        self.render("about.html", stats=stats)

# 联系我们
class ContactHandler(BaseHandler):
    def get(self):
        self.render("contact.html")

# 文章详情页
class PostDetailHandler(BaseHandler):
    async def get(self, post_id=None):
        # 支持两种URL格式：/post?id=123 和 /post/123
        if not post_id:
            post_id = self.get_argument('id', None)
            
        if not post_id:
            self.redirect(self.reverse_url('index'))
            return
            
        try:
            post_id = int(post_id)
        except ValueError:
            self.redirect(self.reverse_url('index'))
            return
            
        # 从服务层获取文章详情
        article = await post_service.get_post_by_id(post_id)
        if not article:
            self.set_status(404)
            self.render("404.html")
            return
            
        # 渲染文章详情页
        self.render("post_detail.html", article=article)