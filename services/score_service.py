from typing import Dict, List, Any, Optional, Union
import logging
from database import db
from database.cache import cache_manager
from datetime import datetime, timedelta
from services.base_service import ServiceBase

# 创建日志记录器
logger = logging.getLogger(__name__)

# 积分规则常量
SCORE_RULES = {
    "POST_ORIGINAL": 10,      # 原创文章
    "POST_TRANSLATION": 10,   # 翻译文章
    "POST_REPRINT": 2,        # 转载文章
    "POST_COMMENTED": 1,      # 文章被评论（每人每篇限一次）
    "COMMENT_PUBLISH": 1,     # 发表评论
    "POST_DELETE": -5,        # 删除帖子扣减积分
}

# 积分来源类型
SCORE_SOURCE_TYPES = {
    "POST": "post",
    "COMMENT": "comment",
    "SYSTEM": "system"
}

class ScoreService(ServiceBase):
    """
    积分服务类，负责处理所有积分相关的业务逻辑
    """
    
    @staticmethod
    async def add_score(user_id: int, score: int, source_type: str, source_id: Optional[int] = None) -> bool:
        """
        给用户添加积分
        :param user_id: 用户ID
        :param score: 积分值
        :param source_type: 积分来源类型
        :param source_id: 来源记录ID（可选）
        :return: 是否添加成功
        """
        try:
            # 确保数据库查询服务已初始化
            await ScoreService._ensure_db_connected()
            
            # 添加积分记录
            success = await db.query.score.add_score_record(user_id, score, source_type, source_id)
            
            if success:
                # 获取用户最新积分
                user = await db.query.get_user_by_id(user_id)
                if user:
                    # 更新Redis中的用户排名
                    await ScoreService.update_user_ranking(user_id, user.get("score", 0))
            
            return success
        except Exception as e:
            logger.error(f"给用户{user_id}添加积分失败: {e}")
            return False
    
    @staticmethod
    async def get_user_score(user_id: int) -> Optional[Dict]:
        """
        获取用户积分信息
        :param user_id: 用户ID
        :return: 用户积分信息
        """
        try:
            if db.query is None:
                await db.connect()
            
            return await db.query.score.get_user_score(user_id)
        except Exception as e:
            logger.error(f"获取用户{user_id}积分失败: {e}")
            return None
    
    @staticmethod
    async def get_user_score_records(user_id: int, page: int = 1, page_size: int = 20) -> Dict:
        """
        获取用户积分记录
        :param user_id: 用户ID
        :param page: 页码
        :param page_size: 每页记录数
        :return: 积分记录列表及分页信息
        """
        try:
            if db.query is None:
                await db.connect()
            
            return await db.query.score.get_score_records(user_id, page, page_size)
        except Exception as e:
            logger.error(f"获取用户{user_id}积分记录失败: {e}")
            return {"records": [], "total": 0, "page": page, "page_size": page_size}
    
    @staticmethod
    async def award_post_score(user_id: int, post_id: int, post_type: str) -> bool:
        """
        奖励发布文章积分
        :param user_id: 用户ID
        :param post_id: 文章ID
        :param post_type: 文章类型（original/translation/reprint）
        :return: 是否奖励成功
        """
        # 确定积分值
        if post_type == "original":
            score = SCORE_RULES["POST_ORIGINAL"]
        elif post_type == "translation":
            score = SCORE_RULES["POST_TRANSLATION"]
        elif post_type == "reprint":
            score = SCORE_RULES["POST_REPRINT"]
        else:
            logger.error(f"无效的文章类型: {post_type}")
            return False
        
        # 添加积分
        source_type = f"{SCORE_SOURCE_TYPES['POST']}_{post_type.upper()}"
        return await ScoreService.add_score(user_id, score, source_type, post_id)
    
    @staticmethod
    async def check_comment_score_limit(user_id: int, post_id: int) -> bool:
        """
        检查评论积分限制（同一用户对同一篇文章的多次评论仅计一次积分）
        :param user_id: 用户ID
        :param post_id: 文章ID
        :return: 是否可以获得积分
        """
        try:
            if db.query is None:
                await db.connect()
            
            # 检查24小时内是否已经获得过该文章的评论积分
            sql = """
            SELECT COUNT(*) as count
            FROM scores
            WHERE user_id = %s AND source_type = %s AND source_id = %s
            AND created_at >= NOW() - INTERVAL 24 HOUR
            """
            
            result = await db.fetchone(sql, (user_id, f"{SCORE_SOURCE_TYPES['COMMENT']}_PUBLISH", post_id))
            
            return result.get("count", 0) == 0
        except Exception as e:
            logger.error(f"检查评论积分限制失败: {e}")
            return False
    
    @staticmethod
    async def check_post_commented_score_limit(post_id: int, comment_user_id: int) -> bool:
        """
        检查文章被评论积分限制（同一用户对同一篇文章的多次评论仅计一次积分）
        :param post_id: 文章ID
        :param comment_user_id: 评论用户ID
        :return: 是否可以获得积分
        """
        try:
            if db.query is None:
                await db.connect()
            
            # 获取文章作者
            post = await db.query.get_post_by_id(post_id)
            if not post:
                return False
            
            post_author_id = post.get("user_id")
            
            # 检查24小时内是否已经获得过该用户对该文章的评论积分
            sql = """
            SELECT COUNT(*) as count
            FROM scores
            WHERE user_id = %s AND source_type = %s AND source_id = %s
            AND created_at >= NOW() - INTERVAL 24 HOUR
            """
            
            result = await db.fetchone(sql, (post_author_id, f"{SCORE_SOURCE_TYPES['POST']}_COMMENTED", post_id))
            
            return result.get("count", 0) == 0
        except Exception as e:
            logger.error(f"检查文章被评论积分限制失败: {e}")
            return False
    
    @staticmethod
    async def award_comment_score(user_id: int, comment_id: int, post_id: int) -> bool:
        """
        奖励发表评论积分
        :param user_id: 用户ID
        :param comment_id: 评论ID
        :param post_id: 文章ID
        :return: 是否奖励成功
        """
        try:
            # 检查是否可以获得积分
            can_get_score = await ScoreService.check_comment_score_limit(user_id, post_id)
            if not can_get_score:
                return False
            
            # 添加积分
            source_type = f"{SCORE_SOURCE_TYPES['COMMENT']}_PUBLISH"
            return await ScoreService.add_score(user_id, SCORE_RULES["COMMENT_PUBLISH"], source_type, comment_id)
        except Exception as e:
            logger.error(f"奖励评论积分失败: {e}")
            return False
    
    @staticmethod
    async def award_post_commented_score(post_id: int, comment_user_id: int) -> bool:
        """
        奖励文章被评论积分
        :param post_id: 文章ID
        :param comment_user_id: 评论用户ID
        :return: 是否奖励成功
        """
        try:
            # 获取文章作者
            post = await db.query.get_post_by_id(post_id)
            if not post:
                return False
            
            post_author_id = post.get("user_id")
            
            # 自己给自己评论不计分
            if post_author_id == comment_user_id:
                return False
            
            # 检查是否可以获得积分
            can_get_score = await ScoreService.check_post_commented_score_limit(post_id, comment_user_id)
            if not can_get_score:
                return False
            
            # 添加积分
            source_type = f"{SCORE_SOURCE_TYPES['POST']}_COMMENTED"
            return await ScoreService.add_score(post_author_id, SCORE_RULES["POST_COMMENTED"], source_type, post_id)
        except Exception as e:
            logger.error(f"奖励文章被评论积分失败: {e}")
            return False
    @staticmethod
    async def update_user_ranking(user_id: int, score: int) -> bool:
        """
        更新用户在Redis有序集合中的排名
        :param user_id: 用户ID
        :param score: 用户积分
        :return: 是否更新成功
        """
        try:
            # 获取Redis连接
            await cache_manager.init_pool()
            
            # 检查Redis是否启用
            if not cache_manager._enabled or not cache_manager._redis:
                logger.warning("⚠️ Redis未启用，无法更新用户排名")
                return False
            
            # 使用Redis有序集合存储用户排名
            # key: user_rankings, member: user_id, score: 积分值
            await cache_manager.zadd("user_rankings", score, str(user_id))
            
            logger.info(f"✅ 用户{user_id}的排名已更新到Redis，积分为{score}")
            return True
        except Exception as e:
            logger.error(f"❌ 更新用户排名到Redis失败: {e}")
            return False
    
    # 获取用户积分排行榜
    @staticmethod
    async def get_user_rankings(limit: int = 100, search_username: str = None) -> List[Dict]:
        try:
            if search_username:
                # 搜索特定用户仍使用数据库查询
                if db.query is None:
                    await db.connect()
                
                sql = """
                SELECT u.id, u.username, u.avatar, u.score,
                       RANK() OVER (ORDER BY u.score DESC) as ranking
                FROM users u
                WHERE u.deleted_at IS NULL AND u.username LIKE %s
                ORDER BY u.score DESC
                LIMIT %s
                """
                users = await db.fetchall(sql, (f"%{search_username}%", limit))
                return users
            # 先尝试从Redis获取排行榜
            await cache_manager.init_pool()
            if cache_manager._enabled and cache_manager._redis:
                # 获取排行榜前N名用户ID
                ranked_user_ids = await cache_manager.zrevrange("user_rankings", 0, limit - 1, withscores=True)
                if ranked_user_ids:
                    users = []
                    for rank, (user_id_str, score) in enumerate(ranked_user_ids, 1):
                        user_id = int(user_id_str)
                        
                        # 获取用户详细信息
                        user = await db.query.get_user_by_id(user_id)
                        if user:
                            users.append({
                                "id": user["id"],
                                "username": user["username"],
                                "avatar": user["avatar"],
                                "score": int(score),
                                "ranking": rank
                            })
                    
                    logger.info(f"✅ 从Redis获取用户排行榜成功，返回{len(users)}条记录")
                    return users
            # Redis获取失败或未启用，使用数据库查询
            if db.query is None:
                await db.connect()
            
            users = await db.query.get_user_ranking(limit)
            logger.info(f"✅ 从数据库获取用户排行榜成功，返回{len(users)}条记录")
            
            # 将查询结果同步到Redis
            if cache_manager._enabled and cache_manager._redis:
                # 先清空现有排行榜
                await cache_manager.delete("user_rankings")
                
                # 批量添加用户到排行榜
                for user in users:
                    await cache_manager.zadd("user_rankings", user["score"], str(user["id"]))
            
            return users
        except Exception as e:
            logger.error(f"获取用户排行榜失败: {e}")
            return []
    # 获取用户排名位置
    @staticmethod
    async def get_user_ranking_position(user_id: Union[int, str]) -> Optional[Dict]:
        try:
            # 确保user_id是整数类型
            if isinstance(user_id, str):
                user_id = int(user_id)
            
            # 先获取用户信息
            if db.query is None:
                await db.connect()
            
            user = await db.query.get_user_by_id(user_id)
            if not user:
                return None
            
            # 先尝试从Redis获取排名
            await cache_manager.init_pool()
            
            if cache_manager._enabled and cache_manager._redis:
                # 获取用户排名（zrevrank返回0-based排名，所以加1）
                ranking = await cache_manager.zrevrank("user_rankings", str(user_id))
                
                if ranking is not None:
                    result = {
                        "user_id": user_id,
                        "username": user.get("username"),
                        "avatar": user.get("avatar"),
                        "score": user.get("score", 0),
                        "ranking": ranking + 1  # 转换为1-based排名
                    }
                    logger.info(f"✅ 从Redis获取用户{user_id}排名成功: {result}")
                    return result
            
            # Redis获取失败或未启用，使用数据库查询
            sql = """
            SELECT COUNT(*) + 1 as ranking
            FROM users
            WHERE score > %s AND deleted_at IS NULL
            """
            
            result = await db.fetchone(sql, (user.get("score", 0),))
            
            ranking_info = {
                "user_id": user_id,
                "username": user.get("username"),
                "avatar": user.get("avatar"),
                "score": user.get("score", 0),
                "ranking": result.get("ranking", 0)
            }
            
            logger.info(f"✅ 从数据库获取用户{user_id}排名成功: {ranking_info}")
            return ranking_info
        except Exception as e:
            logger.error(f"获取用户排名失败: {e}")
            return None
    # 批量更新排行榜数据
    @staticmethod
    async def batch_update_rankings():
        try:
            if db.query is None:
                await db.connect()
            
            # 从数据库获取所有用户的积分信息
            sql = """
            SELECT u.id, u.score
            FROM users u
            WHERE u.deleted_at IS NULL
            """
            users = await db.fetchall(sql)
            
            # 将所有用户积分更新到Redis有序集合
            if users:
                await cache_manager.init_pool()
                
                if cache_manager._enabled and cache_manager._redis:
                    # 先清空现有排行榜
                    await cache_manager.delete("user_rankings")
                    
                    # 批量添加用户到排行榜
                    for user in users:
                        await cache_manager.zadd("user_rankings", user["score"], str(user["id"]))
                    
                    logger.info(f"✅ 批量更新排行榜到Redis成功，共{len(users)}个用户")
            
            logger.info(f"✅ 批量更新排行榜完成")
            return True
        except Exception as e:
            logger.error(f"批量更新排行榜失败: {e}")
            return False