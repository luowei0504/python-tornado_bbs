from handlers.base import BaseHandler
from services.post_service import PostService

# 标签详情页
class TagHandler(BaseHandler):
    async def get(self, tag_id=None):
        if not tag_id:
            # 如果没有tag_id，重定向到首页
            self.redirect(self.reverse_url('index'))
            return

        try:
            tag_id = int(tag_id)
        except ValueError:
            # 如果tag_id不是有效的整数，重定向到首页
            self.redirect(self.reverse_url('index'))
            return

        # 获取页码参数
        page = self.get_argument('page', 1)
        try:
            page = int(page)
        except ValueError:
            page = 1

        # 从服务层获取标签相关的帖子
        posts_result = await PostService.get_posts_by_tag(tag_id, page=page, page_size=10)
        articles = posts_result['posts']
        pagination = posts_result['pagination']

        # 获取标签信息
        tag_info = await PostService.get_tag_by_id(tag_id)
        if not tag_info:
            # 如果标签不存在，重定向到首页
            self.redirect(self.reverse_url('index'))
            return

        # 提供模板所需的变量
        current_user = self.get_current_user()
        welcome_msg = f"标签: {tag_info['name']}"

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

        # 从业务层获取热门帖子
        hot_posts = await PostService.get_hot_posts(days=7, limit=5)

        # 从业务层获取统计信息
        stats = await PostService.get_site_statistics()

        # 从业务层获取热门标签
        hot_tags = await PostService.get_hot_tags(limit=10)

        self.render(
            "index/index.html",
            articles=articles,
            pagination=pagination,
            tag_info=tag_info,
            hot_posts=hot_posts,
            stats=stats,
            hot_tags=hot_tags,
            recent_posts=articles,
            search_keyword='',
            online_users=[],
            current_user=current_user,
            current_user_info=current_user_info
        )

