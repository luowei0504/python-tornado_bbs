import tornado.web
from tornado.web import authenticated
from services.user_service import UserService

# 用户中心
class UserHandler(tornado.web.RequestHandler):
    @authenticated
    async def get(self):
        username = self.current_user.decode() if isinstance(self.current_user, bytes) else self.current_user
        
        # 调用服务层获取用户资料数据
        profile_data = await UserService.get_user_profile_data(username)

        self.render("user.html",
                    user=profile_data['user'],
                    my_posts=profile_data['my_posts'],
                    my_comments=profile_data['my_comments'],
                    activities=profile_data['activities'],
                    following=profile_data['following'])