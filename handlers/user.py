from handlers.base import BaseHandler
from tornado.web import authenticated
from services.post_service import PostService


# 个人中心 - 帖子页面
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
                    activities=profile_data['activities'],
                    following=profile_data['following'],
                    active_tab='posts')

# 个人中心 - 评论页面
class UserCommentsHandler(BaseHandler):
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

        self.render("user/user_comments.html",
                    user=profile_data['user'],
                    my_comments=profile_data['my_comments'],
                    activities=profile_data['activities'],
                    following=profile_data['following'],
                    active_tab='comments')

# 个人中心 - 收藏页面
class UserFavoritesHandler(BaseHandler):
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

        self.render("user/user_favorites.html",
                    user=profile_data['user'],
                    activities=profile_data['activities'],
                    following=profile_data['following'],
                    active_tab='favorites')

# 个人中心 - 关注页面
class UserFollowingHandler(BaseHandler):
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

        self.render("user/user_following.html",
                    user=profile_data['user'],
                    following=profile_data['following'],
                    activities=profile_data['activities'],
                    active_tab='following')

# 个人中心 - 粉丝页面
class UserFollowersHandler(BaseHandler):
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

        self.render("user/user_followers.html",
                    user=profile_data['user'],
                    activities=profile_data['activities'],
                    following=profile_data['following'],
                    active_tab='followers')

# 账号注销
class AccountDeleteHandler(BaseHandler):
    async def get(self):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return

        try:
            user_id = int(user_id)
        except ValueError:
            self.redirect("/index")
            return

        # 执行账号注销操作
        from services.user_service import UserService
        success = await UserService.delete_account(user_id)
        if success:
            # 清除用户登录状态
            self.clear_cookie("user_id")
            # 重定向到登录页面
            self.redirect("/login")
        else:
            self.set_status(500)
            self.render("500.html")

# 个人资料编辑
class UserProfileHandler(BaseHandler):
    @authenticated
    async def get(self):
        # 从current_user获取user_id（注意：BaseHandler返回的是bytes类型的user_id）
        user_id = self.current_user
        if isinstance(user_id, bytes):
            user_id = user_id.decode()
        user_id = int(user_id)
        
        # 获取用户信息
        from services.user_service import UserService
        user_info = await UserService.get_user_by_id(user_id)
        if not user_info:
            self.redirect('/login')
            return
        
        # 获取用户活动记录
        username = user_info['username']
        profile_data = await UserService.get_user_profile_data(username)
        
        self.render("user/user_profile.html",
                    user=user_info,
                    activities=profile_data['activities'],
                    error_msg="")
    
    @authenticated
    async def post(self):
        # 从current_user获取user_id（注意：BaseHandler返回的是bytes类型的user_id）
        user_id = self.current_user
        if isinstance(user_id, bytes):
            user_id = user_id.decode()
        user_id = int(user_id)
        
        # 获取表单数据
        username = self.get_argument("username", "")
        email = self.get_argument("email", "")
        bio = self.get_argument("bio", "")
        avatar = self.get_argument("avatar", "")
        
        # 验证数据
        error_msg = ""
        if not username:
            error_msg = "用户名不能为空"
        elif len(username) < 2 or len(username) > 20:
            error_msg = "用户名长度必须在2-20个字符之间"
        
        if error_msg:
            # 重新渲染表单，显示错误信息
            from services.user_service import UserService
            user_info = await UserService.get_user_by_id(user_id)
            
            # 获取用户活动记录
            username = user_info['username']
            profile_data = await UserService.get_user_profile_data(username)
            
            self.render("user/user_profile.html",
                        user=user_info,
                        activities=profile_data['activities'],
                        error_msg=error_msg)
            return
        
        # 更新用户信息
        from services.user_service import UserService
        updated_data = {
            "username": username,
            "bio": bio,
            "avatar": avatar
        }
        
        success = await UserService.update_user_profile(user_id, updated_data)
        if success:
            # 更新成功，重定向到个人中心
            self.redirect('/user')
        else:
            # 更新失败
            error_msg = "更新个人资料失败，请稍后重试"
            user_info = await UserService.get_user_by_id(user_id)
            self.render("user/user_profile.html",
                        user=user_info,
                        error_msg=error_msg)