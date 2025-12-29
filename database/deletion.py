import logging
from typing import Dict, List, Optional, Any, Tuple, Union
from .models import UserStatus, PostStatus, CommentStatus
from utils.logging import get_database_logger

# 创建日志记录器
logger = get_database_logger()

#软删除
class DatabaseSoftDelete:
    def __init__(self, db):
        self.db = db

    #软删除用户
    async def soft_delete_user(self, user_id: int) -> bool:
        try:
            # 开始事务
            await self.db.execute("START TRANSACTION")
            
            # 软删除用户
            user_sql = """
            UPDATE users 
            SET status = %s, 
                deleted_at = NOW(),
                updated_at = NOW()
            WHERE id = %s AND deleted_at IS NULL
            """
            user_affected = await self.db.execute(user_sql, (UserStatus.DELETED.value, user_id))
            
            # 软删除用户所有帖子
            post_sql = """
            UPDATE posts 
            SET status = %s, 
                deleted_at = NOW(),
                updated_at = NOW()
            WHERE user_id = %s AND deleted_at IS NULL
            """
            await self.db.execute(post_sql, (PostStatus.DELETED.value, user_id))
            
            # 提交事务
            await self.db.execute("COMMIT")
            
            return user_affected > 0
        except Exception as e:
            # 回滚事务
            await self.db.execute("ROLLBACK")
            logger.error(f"软删除用户失败: {e}")
            return False

    #软删除帖子
    async def soft_delete_post(self, post_id: int) -> bool:
        sql = """
        UPDATE posts 
        SET status = %s,
            deleted_at = NOW(),
            updated_at = NOW()
        WHERE id = %s AND deleted_at IS NULL
        """
        try:
            affected = await self.db.execute(sql, (PostStatus.DELETED.value, post_id))
            return affected > 0
        except Exception as e:
            logger.error(f"软删除帖子失败: {e}")
            return False

    #软删除评论
    async def soft_delete_comment(self, comment_id: int) -> bool:
        sql = """
        UPDATE comments 
        SET status = %s,
            deleted_at = NOW(),
            updated_at = NOW()
        WHERE id = %s AND deleted_at IS NULL
        """
        try:
            affected = await self.db.execute(sql, (CommentStatus.DELETED.value, comment_id))
            return affected > 0
        except Exception as e:
            logger.error(f"软删除评论失败: {e}")
            return False

    #恢复用户
    async def restore_user(self, user_id: int) -> bool:
        sql = """
        UPDATE users 
        SET status = %s,
            deleted_at = NULL,
            updated_at = NOW()
        WHERE id = %s AND deleted_at IS NOT NULL
        """
        try:
            affected = await self.db.execute(sql, (UserStatus.NORMAL.value, user_id))
            return affected > 0
        except Exception as e:
            logger.error(f"恢复用户失败: {e}")
            return False

    #恢复帖子
    async def restore_post(self, post_id: int) -> bool:
        sql = """
        UPDATE posts 
        SET status = %s,
            deleted_at = NULL,
            updated_at = NOW()
        WHERE id = %s AND deleted_at IS NOT NULL
        """
        try:
            affected = await self.db.execute(sql, (PostStatus.NORMAL.value, post_id))
            return affected > 0
        except Exception as e:
            logger.error(f"恢复帖子失败: {e}")
            return False

    #恢复评论
    async def restore_comment(self, comment_id: int) -> bool:
        sql = """
        UPDATE comments 
        SET status = %s,
            deleted_at = NULL,
            updated_at = NOW()
        WHERE id = %s AND deleted_at IS NOT NULL
        """
        try:
            affected = await self.db.execute(sql, (CommentStatus.NORMAL.value, comment_id))
            return affected > 0
        except Exception as e:
            logger.error(f"恢复评论失败: {e}")
            return False
