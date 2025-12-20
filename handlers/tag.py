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

        self.render(
            "index.html",
            articles=articles,
            pagination=pagination,
            tag_info=tag_info,
            welcome_msg=welcome_msg,
            current_user=current_user
        )

