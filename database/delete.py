import logging
from .models import DatabaseSchemaGenerator
logger = logging.getLogger(__name__)

class DatabaseDelete:
    def __init__(self, db):
        self.db = db

    # 删除所有表
    async def drop_all_tables(self):
        logger.warning("⚠️  正在删除所有表...")
        all_drop_sql = DatabaseSchemaGenerator.generate_drop_all_tables_sql()

        for sql in all_drop_sql:
            try:
                await self.db.execute(sql)
                table_name = sql.split('`')[1]
                logger.info(f"🗑️  删除表: {table_name}")
            except Exception as e:
                logger.error(f"❌ 删除表失败: {e}")

    # 重置所有表（删除后创建）
    async def reset_tables(self):
        from .create import DatabaseCreate
        await self.drop_all_tables()
        await DatabaseCreate(self.db).create_all_tables()
        logger.info("🔄 数据库表已重置")

    # 删除单表
    async def drop_table(self, table_name: str) -> bool:
        sql = f"DROP TABLE IF EXISTS `{table_name}`;"
        try:
            await self.db.execute(sql)
            logger.info(f"🗑️ 删除表成功: {table_name}")
            return True
        except Exception as e:
            logger.error(f"❌ 删除表失败: {e}")
            return False

    # 硬删除用户
    async def hard_delete_user(self, user_id: int) -> bool:
        sql = "DELETE FROM users WHERE id = %s"
        try:
            affected = await self.db.execute(sql, (user_id,))
            logger.info(f"✅ 硬删除用户成功: {user_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 硬删除用户失败: {e}")
            return False

    # 硬删除帖子
    async def hard_delete_post(self, post_id: int) -> bool:
        sql = "DELETE FROM posts WHERE id = %s"
        try:
            affected = await self.db.execute(sql, (post_id,))
            logger.info(f"✅ 硬删除帖子成功: {post_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 硬删除帖子失败: {e}")
            return False

    # 删除帖子的所有标签
    async def delete_post_tags(self, post_id: int) -> bool:
        sql = "DELETE FROM post_tags WHERE post_id = %s"
        try:
            await self.db.execute(sql, (post_id,))
            return True
        except Exception as e:
            logger.error(f"❌ 删除帖子标签失败: {e}")
            return False

    # 硬删除标签
    async def hard_delete_tag(self, tag_id: int) -> bool:
        sql = "DELETE FROM tags WHERE id = %s"
        try:
            affected = await self.db.execute(sql, (tag_id,))
            logger.info(f"✅ 硬删除标签成功: {tag_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 硬删除标签失败: {e}")
            return False

    # 删除标签与帖子的关联
    async def delete_tag_post_association(self, tag_id: int) -> bool:
        sql = "DELETE FROM post_tags WHERE tag_id = %s"
        try:
            await self.db.execute(sql, (tag_id,))
            return True
        except Exception as e:
            logger.error(f"❌ 删除标签帖子关联失败: {e}")
            return False

    # 硬删除评论
    async def hard_delete_comment(self, comment_id: int) -> bool:
        sql = "DELETE FROM comments WHERE id = %s"
        try:
            affected = await self.db.execute(sql, (comment_id,))
            logger.info(f"✅ 硬删除评论成功: {comment_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 硬删除评论失败: {e}")
            return False

    # 删除帖子的所有评论
    async def delete_post_comments(self, post_id: int) -> bool:
        sql = "DELETE FROM comments WHERE post_id = %s"
        try:
            await self.db.execute(sql, (post_id,))
            return True
        except Exception as e:
            logger.error(f"❌ 删除帖子评论失败: {e}")
            return False

    # 硬删除积分记录
    async def hard_delete_score_records(self, user_id: int) -> bool:
        sql = "DELETE FROM scores WHERE user_id = %s"
        try:
            affected = await self.db.execute(sql, (user_id,))
            logger.info(f"✅ 硬删除用户积分记录成功: {user_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 硬删除用户积分记录失败: {e}")
            return False


    # 硬删除收藏
    async def hard_delete_favorite(self, user_id: int, post_id: int) -> bool:
        sql = "DELETE FROM favorites WHERE user_id = %s AND post_id = %s"
        try:
            affected = await self.db.execute(sql, (user_id, post_id))
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 硬删除收藏失败: {e}")
            return False

    # 硬删除用户的所有收藏
    async def hard_delete_user_favorites(self, user_id: int) -> bool:
        sql = "DELETE FROM favorites WHERE user_id = %s"
        try:
            affected = await self.db.execute(sql, (user_id,))
            logger.info(f"✅ 硬删除用户所有收藏成功: {user_id}")
            return affected > 0
        except Exception as e:
            logger.error(f"❌ 硬删除用户所有收藏失败: {e}")
            return False
