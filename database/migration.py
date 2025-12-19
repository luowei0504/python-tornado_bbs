import logging
from typing import Dict, List, Optional, Any, Tuple, Union
from .models import DatabaseSchemaGenerator, UserStatus
from utils.password import hash_password

# 创建日志记录器
logger = logging.getLogger('tornado_bbs.database.migration')

# 数据库迁移类
class DatabaseMigration:
    def __init__(self, db):
        self.db = db

    # 创建所有数据库表
    async def create_tables(self) -> Tuple[int, int]:
        logger.info("📦 开始创建数据库表...")
        success_count = 0
        error_count = 0

        all_sql = DatabaseSchemaGenerator.generate_all_tables_sql()

        for sql in all_sql:
            try:
                await self.db.execute(sql)
                # 提取表名
                table_line = sql.split('\n')[1] if '\n' in sql else sql
                if 'IF NOT EXISTS' in table_line:
                    table_name = table_line.split('`')[1]
                else:
                    table_name = table_line.split()[2].strip('`')
                success_count += 1
                logger.info(f"✅ 表创建成功: {table_name}")
            except Exception as e:
                error_count += 1
                logger.error(f"❌ 表创建失败: {e}")

        logger.info(f"表创建完成: 成功 {success_count}个, 失败 {error_count}个")
        return success_count, error_count

    #删除所有表
    async def drop_tables(self):
        logger.warning("⚠️  正在删除所有表...")
        all_drop_sql = DatabaseSchemaGenerator.generate_drop_all_tables_sql()

        for sql in all_drop_sql:
            try:
                await self.db.execute(sql)
                table_name = sql.split('`')[1]
                logger.info(f"🗑️  删除表: {table_name}")
            except Exception as e:
                logger.error(f"❌ 删除表失败: {e}")

    #重置所有表
    async def reset_tables(self):
        await self.drop_tables()
        await self.create_tables()
        logger.info("🔄 数据库表已重置")

    # 数据初始化
    async def init_default_data(self) -> bool:
        logger.info("开始初始化默认数据...")

        try:
            # 检查是否已有用户数据，如果有则跳过初始化
            user_count = await self.db.fetchone("SELECT COUNT(*) as count FROM users")
            if user_count and user_count['count'] > 0:
                logger.info("✅ 已有用户数据，跳过默认数据初始化")
                return True
                
            # 创建管理员用户
            password_hash = hash_password("admin123")

            admin_sql = """
            INSERT INTO users (username, password_hash, email, status, avatar, score)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP
            """
            await self.db.execute(admin_sql, ("admin", password_hash, "2790160255n@qq.com",
                                           UserStatus.NORMAL.value, "/static/avatars/admin.png", 100))

            # 创建测试用户
            test_password = hash_password("test123")
            test_user_sql = """
            INSERT INTO users (username, password_hash, email, status, avatar, score)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP
            """
            await self.db.execute(test_user_sql, ("test", test_password, "test@example.com",
                                           UserStatus.NORMAL.value, "/static/avatars/test.png", 50))

            logger.info("✅ 用户数据初始化完成")

            # 初始化常用标签
            common_tags = [
                ("Python", "Python编程语言"),
                ("Tornado", "Tornado Web框架"),
                ("Web开发", "Web开发相关话题"),
                ("数据库", "数据库技术"),
                ("前端开发", "前端开发相关话题"),
                ("后端开发", "后端开发相关话题"),
                ("编程经验", "编程经验分享"),
                ("算法", "算法与数据结构"),
                ("Linux", "Linux系统使用"),
                ("Docker", "Docker容器技术"),
            ]

            for name, description in common_tags:
                tag_sql = """
                INSERT INTO tags (name, description)
                VALUES (%s, %s)
                ON DUPLICATE KEY UPDATE description = VALUES(description)
                """
                await self.db.execute(tag_sql, (name, description))

            logger.info(f"✅ 初始化 {len(common_tags)} 个常用标签")

            # 获取用户ID
            admin_id_result = await self.db.fetchone("SELECT id FROM users WHERE username = 'admin'")
            test_id_result = await self.db.fetchone("SELECT id FROM users WHERE username = 'test'")

            if admin_id_result and test_id_result:
                admin_id = admin_id_result['id']
                test_id = test_id_result['id']

                # 初始化示例帖子
                example_posts = [
                    {
                        'user_id': admin_id,
                        'title': '欢迎来到Tornado BBS社区',
                        'content': '这是一个基于Tornado框架开发的高性能社区问答系统。支持用户注册、发帖、评论、标签分类、积分排名等功能。欢迎大家在这里交流学习！',
                        'tags': ['Tornado', 'Web开发', 'Python']
                    },
                    {
                        'user_id': test_id,
                        'title': 'Python异步编程实践指南',
                        'content': '分享Python异步编程的基础知识和实践经验，包括asyncio、async/await的使用技巧。',
                        'tags': ['Python', '编程经验']
                    },
                    {
                        'user_id': admin_id,
                        'title': '数据库设计最佳实践',
                        'content': '讨论关系型数据库设计的基本原则和最佳实践，包括范式、索引、事务等。',
                        'tags': ['数据库', '后端开发']
                    }
                ]

                for post in example_posts:
                    # 插入帖子
                    post_sql = """
                    INSERT INTO posts (user_id, title, content, is_passed)
                    VALUES (%s, %s, %s, TRUE)
                    """
                    post_id = await self.db.execute_in_transaction(post_sql,
                                                               (post['user_id'], post['title'], post['content']))

                    # 关联标签
                    for tag_name in post['tags']:
                        tag_result = await self.db.fetchone("SELECT id FROM tags WHERE name = %s", (tag_name,))
                        if tag_result:
                            tag_sql = """
                            INSERT INTO post_tags (post_id, tag_id)
                            VALUES (%s, %s)
                            ON DUPLICATE KEY UPDATE post_id = post_id
                            """
                            await self.db.execute(tag_sql, (post_id, tag_result['id']))

            logger.info("✅ 示例帖子初始化完成")

            return True

        except Exception as e:
            logger.error(f"❌ 初始化数据失败: {e}")
            return False


