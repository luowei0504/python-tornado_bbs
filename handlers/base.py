import tornado
from utils.logging import get_server_logger

# 获取服务器日志器
server_logger = get_server_logger()

class BaseHandler(tornado.web.RequestHandler):
    def initialize(self):
        # 初始化时记录连接信息
        server_logger.info(f"新连接：客户端IP {self.request.remote_ip}, 用户代理 {self.request.headers.get('User-Agent', '未知')}")
        
    def prepare(self):
        # 处理请求前记录请求信息
        self.request_start_time = tornado.ioloop.IOLoop.current().time()
        server_logger.info(f"请求开始：{self.request.method} {self.request.uri}, 客户端IP {self.request.remote_ip}")
        
    def on_finish(self):
        # 请求处理完成后记录响应信息
        request_time = tornado.ioloop.IOLoop.current().time() - self.request_start_time
        server_logger.info(f"请求结束：{self.request.method} {self.request.uri}, 状态码 {self.get_status()}, 处理时间 {request_time:.3f}秒")
        
    def on_connection_close(self):
        # 连接关闭时记录
        server_logger.info(f"连接断开：客户端IP {self.request.remote_ip}")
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
