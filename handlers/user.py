from handlers.base import BaseHandler
from tornado.web import authenticated
from services.user_service import UserService

# 用户中心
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

        self.render("user.html",
                    user=profile_data['user'],
                    my_posts=profile_data['my_posts'],
                    my_comments=profile_data['my_comments'],
                    activities=profile_data['activities'],
                    following=profile_data['following'])