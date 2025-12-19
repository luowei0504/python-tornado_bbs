from handlers.base import BaseHandler
from tornado.web import authenticated
from services.post_service import PostService


# 个人中心
class UserHandler(BaseHandler):
    @authenticated
    async def get(self):
        # 从current_user获取user_id（注意：BaseHandler返回的是bytes类型的user_id）
        user_id = self.current_user
        if isinstance(user_id, bytes):
            user_id = user_id.decode()
        user_id = int(user_id)
        
        # 先通过user_id获取用户信息
        from services.user_service import UserService
        user_info = await UserService.get_user_by_id(user_id)
        if not user_info:
            self.redirect('/login')
            return
        
        username = user_info['username']
        
        # 调用服务层获取用户资料数据
        profile_data = await UserService.get_user_profile_data(username)

        self.render("user/user.html",
                    user=profile_data['user'],
                    my_posts=profile_data['my_posts'],
                    my_comments=profile_data['my_comments'],
                    activities=profile_data['activities'],
                    following=profile_data['following'])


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
        article = await PostService.get_post_by_id(post_id)
        if not article:
            self.set_status(404)
            self.render("404.html")
            return

        # 临时设置current_user为文章作者ID（用于测试编辑按钮显示）
        self.set_secure_cookie("user_id", str(article['user_id']))
        
        # 渲染文章详情页
        self.render("user/post_detail.html", article=article)


# 创建帖子
class PostCreateHandler(BaseHandler):
    async def get(self):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return

        # 获取所有标签
        tags = await PostService.get_hot_tags(limit=20)
        
        # 渲染创建帖子页面
        self.render("user/post_create.html", tags=tags, errors=[], title='', content='')

    async def post(self):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return

        # 获取表单数据
        title = self.get_argument('title', '')
        content = self.get_argument('content', '')
        tags = self.get_arguments('tags')

        # 验证数据
        errors = []
        if not title:
            errors.append("标题不能为空")
        if len(title) < 5 or len(title) > 100:
            errors.append("标题长度必须在5-100个字符之间")
        if not content:
            errors.append("内容不能为空")

        if errors:
            # 获取所有标签
            tags = await PostService.get_hot_tags(limit=20)
            self.render("user/post_create.html", tags=tags, errors=errors, title=title, content=content)
            return

        # 处理标签
        tag_ids = []
        for tag in tags:
            try:
                tag_ids.append(int(tag))
            except ValueError:
                pass

        # 创建帖子
        post = await PostService.create_post(user_id, title, content, tag_ids)
        if post:
            self.redirect(f"/post/{post['id']}")
        else:
            # 创建失败
            tags = await PostService.get_hot_tags(limit=20)
            errors.append("创建帖子失败，请重试")
            self.render("user/post_create.html", tags=tags, errors=errors, title=title, content=content)


# 编辑帖子
class PostEditHandler(BaseHandler):
    async def get(self, post_id):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return

        try:
            post_id = int(post_id)
        except ValueError:
            self.redirect("/index")
            return

        # 获取帖子信息
        post = await PostService.get_post_for_edit(post_id)
        if not post:
            self.set_status(404)
            self.render("404.html")
            return

        # 检查权限
        if int(post['user_id']) != int(user_id):
            self.set_status(403)
            self.render("403.html")
            return

        # 获取所有标签
        tags = await PostService.get_hot_tags(limit=20)

        # 渲染编辑帖子页面
        self.render("user/post_edit.html", post=post, tags=tags, errors=[], title=post['title'], content=post['content'])

    async def post(self, post_id):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return

        try:
            post_id = int(post_id)
        except ValueError:
            self.redirect("/index")
            return

        # 获取表单数据
        title = self.get_argument('title', '')
        content = self.get_argument('content', '')
        tags = self.get_arguments('tags')

        # 验证数据
        errors = []
        if not title:
            errors.append("标题不能为空")
        if len(title) < 5 or len(title) > 100:
            errors.append("标题长度必须在5-100个字符之间")
        if not content:
            errors.append("内容不能为空")

        if errors:
            # 获取帖子信息
            post = await PostService.get_post_for_edit(post_id)
            # 获取所有标签
            tags = await PostService.get_hot_tags(limit=20)
            self.render("user/post_edit.html", post=post, tags=tags, errors=errors, title=title, content=content)
            return

        # 处理标签
        tag_ids = []
        for tag in tags:
            try:
                tag_ids.append(int(tag))
            except ValueError:
                pass

        # 更新帖子
        post = await PostService.update_post(post_id, title, content, tag_ids)
        if post:
            self.redirect(f"/post/{post['id']}")
        else:
            # 更新失败
            post = await PostService.get_post_for_edit(post_id)
            tags = await PostService.get_hot_tags(limit=20)
            errors.append("更新帖子失败，请重试")
            self.render("user/post_edit.html", post=post, tags=tags, errors=errors, title=title, content=content)