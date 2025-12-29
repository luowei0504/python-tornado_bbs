import logging
from typing import Dict, List, Optional, Any, Tuple
from .models import UserStatus, PostStatus, CommentStatus
from .cache import cache_manager
from utils.logging import get_database_logger

logger = get_database_logger()

class DatabaseUpdate:
    def __init__(self, db):
        self.db = db

    # 重置所有表
    async def reset_all_tables(self) -> bool:
        from .delete import DatabaseDelete
        await DatabaseDelete(self.db).drop_all_tables()
        from .create import DatabaseCreate
        await DatabaseCreate(self.db).create_all_tables()
        
        # 清除迁移记录，以便重新应用所有迁移
        import os
        from .migration import SimpleMigrationManager
        migration_manager = SimpleMigrationManager(self.db)
        if os.path.exists(migration_manager.applied_migrations_file):
            os.remove(migration_manager.applied_migrations_file)
            logger.info("📋 迁移记录已清除")
        
        # 重新应用所有迁移
        from .migration import migrate_database
        await migrate_database(self.db)
        logger.info("✅ 所有迁移已重新应用")
        
        logger.info("🔄 数据库表已重置并应用最新迁移")
        return True


# ============================================================================
# 用户相关更新操作
# ============================================================================
    
    # 更新用户信息
    async def update_user_info(self, user_id: int, **kwargs) -> bool:
        if not kwargs:
            return False
            
        fields = []
        values = []
        
        for key, value in kwargs.items():
            fields.append(f"`{key}` = %s")
            values.append(value)
        
        values.append(user_id)
        
        sql = f"""
        UPDATE users 
        SET {', '.join(fields)}, updated_at = NOW() 
        WHERE id = %s
        """
        
        try:
            affected = await self.db.execute(sql, tuple(values))
            if affected > 0:
                # 清除用户缓存
                await cache_manager.delete(f"user:{user_id}")
                # 如果更新了用户名，也清除用户名缓存
                if 'username' in kwargs:
                    await cache_manager.delete(f"user:username:{kwargs['username']}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新用户信息失败: {e}")
            return False

    # 更新用户密码
    async def update_user_password(self, user_id: int, password_hash: str) -> bool:
        sql = """
        UPDATE users 
        SET password_hash = %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (password_hash, user_id))
            if affected > 0:
                await cache_manager.delete(f"user:{user_id}")
                logger.info(f"✅ 更新用户密码成功: {user_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新用户密码失败: {e}")
            return False

    # 更新用户状态
    async def update_user_status(self, user_id: int, status: UserStatus) -> bool:
        sql = """
        UPDATE users 
        SET status = %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (status.value, user_id))
            if affected > 0:
                await cache_manager.delete(f"user:{user_id}")
                logger.info(f"✅ 更新用户状态成功: {user_id} -> {status.name}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新用户状态失败: {e}")
            return False

    # 更新用户头像
    async def update_user_avatar(self, user_id: int, avatar_url: str) -> bool:
        sql = """
        UPDATE users 
        SET avatar = %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (avatar_url, user_id))
            if affected > 0:
                await cache_manager.delete(f"user:{user_id}")
                logger.info(f"✅ 更新用户头像成功: {user_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新用户头像失败: {e}")
            return False

    # 更新用户积分
    async def update_user_score(self, user_id: int, score: int) -> bool:
        sql = """
        UPDATE users 
        SET score = %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (score, user_id))
            if affected > 0:
                await cache_manager.delete(f"user:{user_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新用户积分失败: {e}")
            return False
    # 增加用户积分
    async def increment_user_score(self, user_id: int, increment: int) -> bool:
        sql = """
        UPDATE users 
        SET score = score + %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (increment, user_id))
            if affected > 0:
                await cache_manager.delete(f"user:{user_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 增加用户积分失败: {e}")
            return False

# ============================================================================
# 帖子相关更新操作
# ============================================================================
    
    # 更新帖子信息
    async def update_post(self, post_id: int, **kwargs) -> bool:
        if not kwargs:
            return False
            
        fields = []
        values = []
        
        for key, value in kwargs.items():
            fields.append(f"`{key}` = %s")
            values.append(value)
        
        values.append(post_id)
        
        sql = f"""
        UPDATE posts 
        SET {', '.join(fields)}, updated_at = NOW() 
        WHERE id = %s
        """
        
        try:
            affected = await self.db.execute(sql, tuple(values))
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新帖子失败: {e}")
            return False

    # 更新帖子状态
    async def update_post_status(self, post_id: int, status: PostStatus) -> bool:
        sql = """
        UPDATE posts 
        SET status = %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (status.value, post_id))
            logger.info(f"✅ 更新帖子状态成功: {post_id} -> {status.name}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新帖子状态失败: {e}")
            return False

    # 增加帖子浏览数
    async def increment_post_view_count(self, post_id: int) -> bool:
        sql = """
        UPDATE posts 
        SET view_count = view_count + 1, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (post_id,))
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 增加帖子浏览数失败: {e}")
            return False

    # 增加帖子点赞数
    async def increment_post_like_count(self, post_id: int, increment: int = 1) -> bool:
        sql = """
        UPDATE posts 
        SET like_count = like_count + %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (increment, post_id))
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 增加帖子点赞数失败: {e}")
            return False

    # 增加帖子评论数
    async def increment_post_comment_count(self, post_id: int, increment: int = 1) -> bool:
        sql = """
        UPDATE posts 
        SET comment_count = comment_count + %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (increment, post_id))
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 增加帖子评论数失败: {e}")
            return False

# ============================================================================
# 标签相关更新操作
# ============================================================================
    
    # 更新标签信息
    async def update_tag(self, tag_id: int, **kwargs) -> bool:
        if not kwargs:
            return False
            
        fields = []
        values = []
        
        for key, value in kwargs.items():
            fields.append(f"`{key}` = %s")
            values.append(value)
        
        values.append(tag_id)
        
        sql = f"""
        UPDATE tags 
        SET {', '.join(fields)}, updated_at = NOW() 
        WHERE id = %s
        """
        
        try:
            affected = await self.db.execute(sql, tuple(values))
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新标签失败: {e}")
            return False

# ============================================================================
# 评论相关更新操作
# ============================================================================
    
    # 更新评论信息
    async def update_comment(self, comment_id: int, **kwargs) -> bool:
        if not kwargs:
            return False
            
        fields = []
        values = []
        
        for key, value in kwargs.items():
            fields.append(f"`{key}` = %s")
            values.append(value)
        
        values.append(comment_id)
        
        sql = f"""
        UPDATE comments 
        SET {', '.join(fields)}, updated_at = NOW() 
        WHERE id = %s
        """
        
        try:
            affected = await self.db.execute(sql, tuple(values))
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新评论失败: {e}")
            return False

    # 更新评论状态
    async def update_comment_status(self, comment_id: int, status: CommentStatus) -> bool:
        sql = """
        UPDATE comments 
        SET status = %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (status.value, comment_id))
            logger.info(f"✅ 更新评论状态成功: {comment_id} -> {status.name}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新评论状态失败: {e}")
            return False

    # 增加评论点赞数
    async def increment_comment_like_count(self, comment_id: int, increment: int = 1) -> bool:
        sql = """
        UPDATE comments 
        SET like_count = like_count + %s, updated_at = NOW() 
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (increment, comment_id))
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 增加评论点赞数失败: {e}")
            return False

 # ============================================================================
 # 积分相关更新操作
 # ============================================================================
    
    # 更新积分记录
    async def update_score_record(self, record_id: int, **kwargs) -> bool:
        if not kwargs:
            return False
            
        fields = []
        values = []
        
        for key, value in kwargs.items():
            fields.append(f"`{key}` = %s")
            values.append(value)
        
        values.append(record_id)
        
        sql = f"""
        UPDATE scores 
        SET {', '.join(fields)}, updated_at = NOW() 
        WHERE id = %s
        """
        
        try:
            affected = await self.db.execute(sql, tuple(values))
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 更新积分记录失败: {e}")
            return False