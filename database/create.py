import logging
from typing import Dict, List, Optional, Any, Tuple

from utils.password import hash_password
from utils.logging import get_database_logger
from .models import DatabaseSchemaGenerator, UserStatus

logger = get_database_logger()

class DatabaseCreate:
    def __init__(self, db):
        self.db = db
    # 创建所有表
    async def create_all_tables(self) -> Tuple[int, int]:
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

    # 创建单表
    async def create_table(self, table_name: str) -> bool:
        from .models import TableManager
        table_classes = TableManager.get_all_table_classes()

        for table_class in table_classes:
            if table_class.get_table_name() == table_name:
                try:
                    sql = table_class.generate_create_sql()
                    await self.db.execute(sql)
                    logger.info(f"✅ 表创建成功: {table_name}")
                    return True
                except Exception as e:
                    logger.error(f"❌ 表创建失败: {e}")
                    return False

        logger.error(f"❌ 未找到表: {table_name}")
        return False

    # 创建用户
    async def create_user(self, username: str, password_hash: str, email: str, avatar: str = '') -> Optional[int]:
        sql = """
        INSERT INTO users (username, password_hash, email, avatar)
        VALUES (%s, %s, %s, %s)
        """
        try:
            result = await self.db.execute_in_transaction(sql, (username, password_hash, email, avatar))
            logger.info(f"✅ 用户创建成功: {username}")
            return result
        except Exception as e:
            logger.error(f"❌ 用户创建失败: {e}")
            return None

    # 创建帖子
    async def create_post(self, user_id: int, title: str, content: str) -> Optional[int]:
        sql = """
        INSERT INTO posts (user_id, title, content)
        VALUES (%s, %s, %s)
        """
        try:
            result = await self.db.execute_in_transaction(sql, (user_id, title, content))
            logger.info(f"✅ 帖子创建成功: {title}")
            return result
        except Exception as e:
            logger.error(f"❌ 帖子创建失败: {e}")
            return None

    # 创建标签
    async def create_tag(self, name: str, description: str = '') -> Optional[int]:
        sql = """
        INSERT INTO tags (name, description)
        VALUES (%s, %s)
        """
        try:
            result = await self.db.execute_in_transaction(sql, (name, description))
            logger.info(f"✅ 标签创建成功: {name}")
            return result
        except Exception as e:
            logger.error(f"❌ 标签创建失败: {e}")
            return None

    # 关联帖子和标签
    async def create_post_tag(self, post_id: int, tag_id: int) -> bool:
        sql = """
        INSERT INTO post_tags (post_id, tag_id)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE post_id = post_id
        """
        try:
            await self.db.execute(sql, (post_id, tag_id))
            return True
        except Exception as e:
            logger.error(f"❌ 帖子标签关联失败: {e}")
            return False

    # 创建评论
    async def create_comment(self, user_id: int, post_id: int, content: str, parent_id: Optional[int] = None) -> Optional[int]:
        sql = """
        INSERT INTO comments (user_id, post_id, content, parent_id)
        VALUES (%s, %s, %s, %s)
        """
        try:
            result = await self.db.execute_in_transaction(sql, (user_id, post_id, content, parent_id))
            logger.info(f"✅ 评论创建成功")
            return result
        except Exception as e:
            logger.error(f"❌ 评论创建失败: {e}")
            return None

    # 创建积分记录
    async def create_score_record(self, user_id: int, value: int, source_type: str, source_id: Optional[int] = None) -> bool:
        sql = """
        INSERT INTO scores (user_id, value, source_type, source_id)
        VALUES (%s, %s, %s, %s)
        """
        try:
            await self.db.execute(sql, (user_id, value, source_type, source_id))
            return True
        except Exception as e:
            logger.error(f"❌ 积分记录创建失败: {e}")
            return False

    # 创建收藏
    async def create_favorite(self, user_id: int, post_id: int) -> bool:
        sql = """
        INSERT INTO favorites (user_id, post_id)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE created_at = CURRENT_TIMESTAMP
        """
        try:
            await self.db.execute(sql, (user_id, post_id))
            return True
        except Exception as e:
            logger.error(f"❌ 收藏创建失败: {e}")
            return False

    # 数据初始化
    async def init_default_data(self, generate_test_data: bool = False) -> bool:
        logger.info("开始初始化默认数据...")

        try:
            # 检查是否已有用户数据
            user_count = await self.db.fetchone("SELECT COUNT(*) as count FROM users")
            has_users = user_count and user_count['count'] > 0

            if not has_users:
                # 创建管理员用户
                password_hash = hash_password("admin123")

                admin_sql = """
                INSERT INTO users (username, password_hash, email, status, avatar, score)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP
                """
                await self.db.execute(admin_sql, ("admin", password_hash, "2790160255@qq.com",
                                                  UserStatus.NORMAL.value, "/static/avatars/admin.png", 0))

                # 创建测试用户
                test_password = hash_password("test123")
                test_user_sql = """
                INSERT INTO users (username, password_hash, email, status, avatar, score)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP
                """
                await self.db.execute(test_user_sql, ("test1", test_password, "test@example.com",
                                                      UserStatus.NORMAL.value, "/static/avatars/test.png", 0))

                logger.info("✅ 基础用户数据初始化完成")
            else:
                logger.info("✅ 已有用户数据，跳过基础用户创建")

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

            if not has_users:
                # 只有在没有用户数据时才创建示例帖子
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

            # 生成测试数据（100个用户及帖子）- 仅在需要时执行
            if generate_test_data:
                from database.test.data_generator import TestDataGenerator
                test_data_generator = TestDataGenerator(self.db)
                await test_data_generator.generate_test_data(1000)

            return True

        except Exception as e:
            logger.error(f"❌ 初始化数据失败: {e}")
            return False