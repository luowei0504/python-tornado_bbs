import tornado


class BaseHandler(tornado.web.RequestHandler):
    #handler 中获取当前用户ID（整数类型转换为字符串类型）
    def get_current_user(self):
        user_id = self.get_secure_cookie("user_id")
        if user_id:
            return user_id.decode('utf-8')
        return None
    #handler 中获取当前用户ID(整数类型)
    def get_current_user_id(self):
        # 获取整数类型的当前用户ID
        user_id = self.current_user
        if isinstance(user_id, bytes):
            user_id = user_id.decode()
        if user_id:
            try:
                return int(user_id)
            except (ValueError, TypeError):
                return None
        return None
    #handler 中获取当前用户详细信息（异步）
    async def get_current_user_info(self):
        # 获取当前登录用户的详细信息
        user_id = self.get_current_user_id()
        if not user_id:
            return None
        
        from services.user_service import UserService
        return await UserService.get_user_by_id(user_id)
    #handler 中检查用户是否登录（同步）
    def check_login(self):
        # 检查用户是否登录，如果未登录则重定向到登录页面
        if not self.current_user:
            self.redirect('/login')
            return False
        return True
