import logging
import random
import aiomysql
from typing import Dict, List, Optional

from utils.password import hash_password
from database.models import UserStatus

logger = logging.getLogger(__name__)

class TestDataGenerator:
    def __init__(self, db):
        self.db = db
    
    # 生成随机用户名
    def _generate_username(self, index: int) -> str:
        return f"user_{index:03d}"
    
    # 生成随机邮箱
    def _generate_email(self, username: str) -> str:
        domains = ["example.com", "test.com", "demo.com", "sample.com"]
        return f"{username}@{random.choice(domains)}"
    
    # 生成随机头像路径
    def _generate_avatar(self, index: int) -> str:
        avatar_num = random.randint(1, 10)
        return f"/static/avatars/avatar_{avatar_num}.png"
    
    # 生成随机密码哈希
    def _generate_password_hash(self) -> str:
        return hash_password("password123")  # 统一密码方便测试
    
    # 生成随机帖子标题
    def _generate_post_title(self, user_id: int, post_index: int) -> str:
        title_prefixes = [
            "关于", "讨论", "分享", "求助", "疑问", "经验", "教程", "笔记", "心得", "思考"
        ]
        topics = [
            "Python编程", "Tornado框架", "Web开发", "数据库设计", "前端开发", "后端优化",
            "算法学习", "项目实践", "技术选型", "性能调优", "安全防护", "部署上线"
        ]
        
        prefix = random.choice(title_prefixes)
        topic = random.choice(topics)
        return f"{prefix}{topic} ({user_id}-{post_index})"
    
    # 生成随机帖子内容
    def _generate_post_content(self, title: str) -> str:
        content_templates = [
            "这是一篇关于{topic}的帖子，主要讨论了相关的技术细节和实践经验。\n\n在实际应用中，我们遇到了一些问题，通过不断尝试和学习，最终找到了解决方案。\n\n希望这篇文章能够对大家有所帮助！",
            "最近在研究{topic}，发现了一些有趣的现象和值得探讨的问题。\n\n首先，{topic}的核心概念是...\n\n其次，在使用过程中需要注意...\n\n最后，总结一下我的心得体会...",
            "分享一下我在{topic}方面的学习笔记：\n\n1. 基本概念和原理\n2. 常用技巧和方法\n3. 实际应用案例\n4. 遇到的问题和解决方案\n\n欢迎大家交流讨论！",
            "关于{topic}，我有一些疑问想请教大家：\n\n1. 在...情况下，应该如何处理？\n2. 有没有更好的实现方式？\n3. 如何优化性能？\n\n期待大家的回复和建议！"
        ]
        
        template = random.choice(content_templates)
        return template.format(topic=title)
    
    # 生成随机帖子数量（每个用户1-5篇）
    def _generate_post_count(self) -> int:
        return random.randint(1, 5)
    
    # 创建测试用户
    async def create_test_users(self, count: int = 100) -> List[int]:
        """创建指定数量的测试用户"""
        user_ids = []
        
        for i in range(1, count + 1):
            username = self._generate_username(i)
            email = self._generate_email(username)
            password_hash = self._generate_password_hash()
            avatar = self._generate_avatar(i)
            
            try:
                user_sql = """
                INSERT INTO users (username, password_hash, email, status, avatar, score)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP
                """
                user_id = await self.db.execute_in_transaction(
                    user_sql, 
                    (username, password_hash, email, UserStatus.NORMAL.value, avatar, random.randint(10, 100))
                )
                user_ids.append(user_id)
                
                if i % 10 == 0:
                    logger.info(f"✅ 创建了 {i} 个测试用户")
            except Exception as e:
                logger.error(f"❌ 创建测试用户 {username} 失败: {e}")
        
        logger.info(f"✅ 完成创建 {len(user_ids)} 个测试用户")
        return user_ids
    
    # 获取所有可用标签
    async def _get_all_tags(self) -> List[int]:
        """获取所有可用标签的ID列表"""
        try:
            sql = "SELECT id FROM tags"
            tags = await self.db.fetchall(sql)
            return [tag['id'] for tag in tags]
        except Exception as e:
            logger.error(f"❌ 获取标签列表失败: {e}")
            return []
    
    # 为帖子添加标签
    async def _add_tags_to_post(self, post_id: int, tag_ids: List[int]) -> None:
        """为指定帖子添加标签"""
        if not tag_ids:
            return
            
        try:
            tag_sql = """
            INSERT INTO post_tags (post_id, tag_id)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE post_id = post_id
            """
            
            for tag_id in tag_ids:
                await self.db.execute(tag_sql, (post_id, tag_id))
        except Exception as e:
            logger.error(f"❌ 为帖子 {post_id} 添加标签失败: {e}")
    
    # 为用户创建帖子
    async def create_posts_for_users(self, user_ids: List[int]) -> int:
        """为指定用户创建随机数量的帖子"""
        total_posts = 0
        
        # 获取所有可用标签
        all_tags = await self._get_all_tags()
        if not all_tags:
            logger.warning("⚠️  没有可用的标签，帖子将不添加标签")
        
        for user_id in user_ids:
            post_count = self._generate_post_count()
            
            for post_index in range(1, post_count + 1):
                title = self._generate_post_title(user_id, post_index)
                content = self._generate_post_content(title)
                
                try:
                    # 将帖子创建和标签关联放在同一事务中
                    async with self.db.transaction() as conn:
                        # 创建帖子
                        post_sql = """
                        INSERT INTO posts (user_id, title, content, is_passed)
                        VALUES (%s, %s, %s, TRUE)
                        """
                        async with conn.cursor(aiomysql.DictCursor) as cursor:
                            await cursor.execute(post_sql, (user_id, title, content))
                            post_id = cursor.lastrowid
                        
                        # 为帖子添加标签
                        if all_tags:
                            # 随机选择1-3个标签
                            num_tags = random.randint(1, min(3, len(all_tags)))
                            selected_tags = random.sample(all_tags, num_tags)
                            
                            tag_sql = """
                            INSERT INTO post_tags (post_id, tag_id)
                            VALUES (%s, %s)
                            ON DUPLICATE KEY UPDATE post_id = post_id
                            """
                            
                            for tag_id in selected_tags:
                                async with conn.cursor() as cursor:
                                    await cursor.execute(tag_sql, (post_id, tag_id))
                    
                    total_posts += 1
                    
                except Exception as e:
                    logger.error(f"❌ 为用户 {user_id} 创建帖子失败: {e}")
            
            if user_id % 20 == 0:
                logger.info(f"✅ 已为 {user_id} 个用户创建帖子，共创建 {total_posts} 篇帖子")
        
        logger.info(f"✅ 完成创建 {total_posts} 篇测试帖子")
        return total_posts
    
    # 生成完整的测试数据
    async def generate_test_data(self, user_count: int = 100) -> Dict:
        """生成完整的测试数据，包括用户和帖子"""
        logger.info(f"📦 开始生成测试数据，计划创建 {user_count} 个用户...")
        
        # 创建测试用户
        user_ids = await self.create_test_users(user_count)
        
        # 为用户创建帖子
        post_count = await self.create_posts_for_users(user_ids)
        
        logger.info(f"🎉 测试数据生成完成！")
        logger.info(f"📊 统计：创建了 {len(user_ids)} 个用户，{post_count} 篇帖子")
        
        return {
            "user_count": len(user_ids),
            "post_count": post_count
        }
