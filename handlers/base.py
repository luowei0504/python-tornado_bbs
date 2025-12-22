import tornado


class BaseHandler(tornado.web.RequestHandler):
    def get_current_user(self):
        # 从cookie中获取当前用户ID
        user_id = self.get_secure_cookie("user_id")
        # 如果存在，将字节转换为字符串
        if user_id:
            return user_id.decode('utf-8')
        return None
