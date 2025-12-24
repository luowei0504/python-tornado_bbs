import tornado


class BaseHandler(tornado.web.RequestHandler):
    def get_current_user(self):
        # 从cookie中获取当前用户ID
        user_id = self.get_secure_cookie("user_id")
        # 如果存在，将字节转换为字符串
        if user_id:
            return user_id.decode('utf-8')
        return None
    
    def get_current_user_id(self):
        # 获取整数类型的当前用户ID
        # /c:/data/Tornado_bbs/handlers/base.py#L14-24
        user_id = self.current_user
        if isinstance(user_id, bytes):
            user_id = user_id.decode()
        if user_id:
            try:
                return int(user_id)
            except (ValueError, TypeError):
                return None
        return None
    
    async def get_current_user_info(self):
        # 获取当前登录用户的详细信息
        # /c:/data/Tornado_bbs/handlers/base.py#L26-36
        user_id = self.get_current_user_id()
        if not user_id:
            return None
        
        from services.user_service import UserService
        return await UserService.get_user_by_id(user_id)
    
    def check_login(self):
        # 检查用户是否登录，如果未登录则重定向到登录页面
        # /c:/data/Tornado_bbs/handlers/base.py#L38-42
        if not self.current_user:
            self.redirect('/login')
            return False
        return True
