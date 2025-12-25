from database import db
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from services.base_service import ServiceBase
logger = logging.getLogger(__name__)
class NotificationService(ServiceBase):
    # 创建通知
    @staticmethod
    async def create_notification(user_id: int, sender_id: int, notification_type: str, content: str, related_id: int = None, related_type: str = None) -> Optional[int]:
        try:
            await NotificationService._ensure_db_connected()
            # 创建通知
            notification_id = await db.query.notification.create_notification(
                user_id, sender_id, notification_type, content, related_id, related_type
            )
            return notification_id
        except Exception as e:
            logger.error(f"创建通知失败: {e}")
            return None
    # 获取用户的未读通知
    @staticmethod
    async def get_unread_notifications(user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        try:
            await NotificationService._ensure_db_connected()
            
            # 获取未读通知
            notifications = await db.query.notification.get_unread_notifications(user_id, limit)
            
            return notifications
        except Exception as e:
            logger.error(f"获取未读通知失败: {e}")
            return []
    # 获取用户的所有通知（分页）
    @staticmethod
    async def get_notifications(user_id: int, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        try:
            await NotificationService._ensure_db_connected()
            
            # 获取通知
            notifications_data = await db.query.notification.get_notifications(user_id, page, page_size)
            
            return notifications_data
        except Exception as e:
            logger.error(f"获取通知失败: {e}")
            return {
                'notifications': [],
                'total': 0,
                'page': page,
                'page_size': page_size
            }
    # 标记通知为已读
    @staticmethod
    async def mark_notification_as_read(notification_id: int, user_id: int) -> bool:
        try:
            await NotificationService._ensure_db_connected()
            
            result = await db.query.notification.mark_notification_as_read(notification_id, user_id)
            
            return result
        except Exception as e:
            logger.error(f"标记通知为已读失�? {e}")
            return False
    # 标记所有通知为已读
    @staticmethod
    async def mark_all_notifications_as_read(user_id: int) -> bool:
        try:
            await NotificationService._ensure_db_connected()
            
            # 标记所有为已读
            result = await db.query.notification.mark_all_notifications_as_read(user_id)
            
            return result
        except Exception as e:
            logger.error(f"标记所有通知为已读失�? {e}")
            return False
    # 获取用户的未读通知数量
    @staticmethod
    async def get_unread_notification_count(user_id: int) -> int:
        try:
            await NotificationService._ensure_db_connected()
            
            # 获取未读通知数量
            count = await db.query.notification.get_unread_notification_count(user_id)
            
            return count
        except Exception as e:
            logger.error(f"获取未读通知数量失败: {e}")
            return 0
    # 获取用户的最新通知（用于轮询）
    @staticmethod
    async def get_latest_notifications(user_id: int, last_check_time: datetime) -> List[Dict[str, Any]]:
        try:
            await NotificationService._ensure_db_connected()
            
            # 获取最新通知
            notifications = await db.query.notification.get_latest_notifications(user_id, last_check_time)
            
            return notifications
        except Exception as e:
            logger.error(f"获取最新通知失败: {e}")
            return []
