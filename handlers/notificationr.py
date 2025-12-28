import tornado
import json
from datetime import datetime
from handlers.base import BaseHandler
from services.notification_service import NotificationService
import logging

# 创建日志记录器
logger = logging.getLogger(__name__)

# 通知处理器
class NotificationHandler(BaseHandler):
    # 获取最新通知（长轮询）
    async def get(self):
        # 检查用户是否登录
        if not self.current_user:
            self.set_status(401)
            self.write(json.dumps({"error": "用户未登录"}))
            return
        # 获取当前用户ID
        user_id = self.get_current_user_id()
        # 获取最后检查时间
        last_check_time_str = self.get_argument("last_check_time", None)
        if last_check_time_str:
            try:
                last_check_time = datetime.strptime(last_check_time_str, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                last_check_time = datetime.now()
        else:
            last_check_time = datetime.now()
        # 设置响应头
        self.set_header("Content-Type", "application/json")
        # 长轮询的等待时间（秒）
        timeout = 30
        # 轮询间隔（秒）
        poll_interval = 5
        # 开始长轮询
        try:
            # 等待新通知
            for i in range(0, timeout, poll_interval):
                # 获取最新通知
                notifications = await NotificationService.get_latest_notifications(user_id, last_check_time)
                
                if notifications:
                    # 有新通知，立即返回
                    self.write(json.dumps({"notifications": notifications, "last_check_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}))
                    return
                # 没有新通知，等待指定间隔后再次检查
                await tornado.gen.sleep(poll_interval)
            # 超时，返回空列表
            self.write(json.dumps({"notifications": [], "last_check_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}))
        except Exception as e:
            logger.error(f"长轮询获取通知失败: {e}")
            self.set_status(500)
            self.write(json.dumps({"error": "获取通知失败"}))

# 通知API处理器
class NotificationAPIHandler(BaseHandler):
    # 获取未读通知
    async def get(self):
        # 检查用户是否登录
        if not self.current_user:
            self.set_status(401)
            self.write(json.dumps({"error": "用户未登录"}))
            return
        # 获取当前用户ID
        user_id = self.get_current_user_id()
        # 获取未读通知
        try:
            notifications = await NotificationService.get_unread_notifications(user_id)
            self.write(json.dumps({"notifications": notifications}))
        except Exception as e:
            logger.error(f"获取未读通知失败: {e}")
            self.set_status(500)
            self.write(json.dumps({"error": "获取通知失败"}))
    # 标记通知为已读（单个或全部）
    async def put(self, notification_id=None):
        # 检查用户是否登录
        if not self.current_user:
            self.set_status(401)
            self.write(json.dumps({"error": "用户未登录"}))
            return
        # 获取当前用户ID
        user_id = self.get_current_user_id()
        # 获取请求路径
        path = self.request.path
        try:
            if path.endswith("/read_all"):
                # 标记所有通知为已读
                success = await NotificationService.mark_all_notifications_as_read(user_id)
                if success:
                    self.write(json.dumps({"success": True}))
                else:
                    self.write(json.dumps({"success": False, "error": "标记失败"}))
            elif notification_id:
                # 标记单个通知为已读
                success = await NotificationService.mark_notification_as_read(int(notification_id), user_id)
                if success:
                    self.write(json.dumps({"success": True}))
                else:
                    self.set_status(404)
                    self.write(json.dumps({"error": "通知不存在或已读"}))
            else:
                self.set_status(400)
                self.write(json.dumps({"error": "无效的请求"}))
        except Exception as e:
            logger.error(f"标记通知为已读失败: {e}")
            self.set_status(500)
            self.write(json.dumps({"error": "标记通知失败"}))