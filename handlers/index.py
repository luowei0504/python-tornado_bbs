from handlers.base import BaseHandler
from services.post_service import PostService

# 首页
class IndexHandler(BaseHandler):
    async def get(self):
        # 根据URL参数获取页码参数，默认值为1
        page = self.get_argument('page', 1)
        try:
            page = int(page)
        except ValueError:
            page = 1

        # 获取搜索关键词
        keyword = self.get_argument('q', '').strip()

        if keyword:
            # 搜索帖子
            posts_result = await PostService.search_posts_with_pagination(keyword=keyword, page=page, page_size=10)
            articles = posts_result['posts']
            pagination = posts_result['pagination']
            search_keyword = posts_result['keyword']
        else:
            # 正常获取帖子列表
            posts_result = await PostService.get_posts_with_pagination(page=page, page_size=10)
            articles = posts_result['posts']
            pagination = posts_result['pagination']
            search_keyword = ''

        # 从业务层获取热门帖子
        hot_posts = await PostService.get_hot_posts(days=7, limit=5)

        # 从业务层获取统计信息
        stats = await PostService.get_site_statistics()

        # 从业务层获取热门标签
        hot_tags = await PostService.get_hot_tags(limit=10)

        # 提供模板所需的变量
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
        
        self.render("index/index.html",
                    # 当前用户的详细信息
                    current_user_info=current_user_info,
                    # 当前用户ID
                    current_user=current_user,
                    # 文章列表
                    articles=articles,
                    # 搜索关键词
                    search_keyword=search_keyword,
                    # 热门帖子
                    hot_posts=hot_posts,
                    # 热门标签
                    hot_tags=hot_tags,
                    # 最新帖子
                    recent_posts=articles,
                    # 统计信息
                    stats=stats,
                    # 在线用户
                    online_users=online_users,
                    # 分页信息
                    pagination=pagination,
                    # 标签信息（首页为None）
                    tag_info=None)

