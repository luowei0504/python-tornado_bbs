from typing import Dict, List, Any, Optional, Union
import logging
from database import db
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
    async def get_user_rankings(limit: int = 100, search_username: str = None) -> List[Dict]:
        """
        获取用户积分排行榜
        :param limit: 返回数量限制
        :param search_username: 搜索用户名（可选）
        :return: 排行榜数据
        """
        try:
            if db.query is None:
                await db.connect()
            
            if search_username:
                # 搜索特定用户
                sql = """
                SELECT u.id, u.username, u.avatar, u.score,
                       RANK() OVER (ORDER BY u.score DESC) as ranking
                FROM users u
                WHERE u.deleted_at IS NULL AND u.username LIKE %s
                ORDER BY u.score DESC
                LIMIT %s
                """
                users = await db.fetchall(sql, (f"%{search_username}%", limit))
            else:
                # 获取积分排行榜
                users = await db.query.get_user_ranking(limit)
            
            return users
        except Exception as e:
            logger.error(f"获取用户排行榜失败: {e}")
            return []
    
    @staticmethod
    async def get_user_ranking_position(user_id: Union[int, str]) -> Optional[Dict]:
        """
        获取用户在排行榜中的位置
        :param user_id: 用户ID（支持int或str类型）
        :return: 用户排名信息
        """
        try:
            if db.query is None:
                await db.connect()
            
            # 确保user_id是整数类型
            if isinstance(user_id, str):
                user_id = int(user_id)
            
            # 先获取用户信息
            user = await db.query.get_user_by_id(user_id)
            if not user:
                return None
            
            # 获取排名
            sql = """
            SELECT COUNT(*) + 1 as ranking
            FROM users
            WHERE score > %s AND deleted_at IS NULL
            """
            
            result = await db.fetchone(sql, (user.get("score", 0),))
            
            return {
                "user_id": user_id,
                "username": user.get("username"),
                "avatar": user.get("avatar"),
                "score": user.get("score", 0),
                "ranking": result.get("ranking", 0)
            }
        except Exception as e:
            logger.error(f"获取用户排名失败: {e}")
            return None
    
    @staticmethod
    async def batch_update_rankings():
        """
        批量更新排行榜数据（可用于定时任务）
        :return: 是否更新成功
        """
        try:
            if db.query is None:
                await db.connect()
            
            # 这里可以添加缓存逻辑，将排行榜数据缓存到Redis等
            # 目前仅执行查询以确保数据可用
            await ScoreService.get_user_rankings(limit=100)
            return True
        except Exception as e:
            logger.error(f"批量更新排行榜失败: {e}")
            return False