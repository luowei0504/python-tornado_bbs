import tornado


class BaseHandler(tornado.web.RequestHandler):
    def get_current_user(self):
        # 从 cookie 或 session 中获取当前用户
        return self.get_secure_cookie("user_id")

    def initialize(self, **kwargs):
        print(f"BaseHandler.initialize 被调用，参数: {kwargs}")
        # 调用父类的initialize，虽然父类（RequestHandler）的initialize不接受任何参数，但我们不能传递kwargs
        super().initialize()