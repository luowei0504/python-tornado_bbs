from typing import Dict, List, Any, Optional
import datetime
from database import db

# 用户服务类
class UserService:
    @staticmethod
    async def get_user_profile(username: str) -> Dict[str, Any]:
        # 从数据库获取用户信息
        user = await db.query.get_user_by_username(username)
        if not user:
            raise ValueError("用户不存在")

        # 计算用户等级 (简化逻辑：每100积分升1级)
        user_score = user.get("score", 0)
        level = user_score // 100
        if level < 1:
            level = 1

        return {
            "username": user["username"],
            "nickname": user.get("nickname", user["username"]),
            "level": level,
            "score": user_score,
            "vip_level": user.get("vip_level", 0),
            "bio": user.get("bio", ""),
            "post_count": user.get("post_count", 0),
            "comment_count": user.get("comment_count", 0),
            "follower_count": user.get("follower_count", 0),
            "avatar": user.get("avatar")
        }

    @staticmethod
    async def get_user_posts(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 先获取用户ID
        user = await db.query.get_user_by_username(username)
        if not user:
            return []

        # 获取用户发布的帖子
        user_posts = await db.query.get_posts_by_user(user["id"], page=1, page_size=limit)
        posts = user_posts.get("posts", [])

        # 转换为需要的格式
        result = []
        for post in posts:
            result.append({
                "id": post["id"],
                "title": post["title"],
                "created_at": post["created_at"].strftime("%Y-%m-%d %H:%M:%S"),
                "views": post["view_count"],
                "comments": post["comment_count"],
                "likes": post["like_count"]
            })

        return result

    @staticmethod
    async def get_user_comments(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 先获取用户ID
        user = await db.query.get_user_by_username(username)
        if not user:
            return []

        # 获取用户的评论（简化：这里我们需要扩展数据库查询方法）
        # 目前数据库查询中没有直接获取用户评论的方法，暂时返回空列表
        # TODO: 在DatabaseQuery中添加get_comments_by_user方法
        return []

    @staticmethod
    async def get_user_activities(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 活动记录功能需要额外的表设计，目前暂时返回空列表
        # TODO: 实现活动记录功能
        return []

    @staticmethod
    async def get_user_following(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 关注功能需要额外的表设计，目前暂时返回空列表
        # TODO: 实现关注功能
        return []
    
    @staticmethod
    async def get_user_favorites(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 收藏功能需要额外的表设计，目前暂时返回空列表
        # TODO: 实现收藏功能
        return []

    @staticmethod
    async def get_user_profile_data(username: str) -> Dict[str, Any]:
        """获取完整的用户资料数据"""
        user = await UserService.get_user_profile(username)
        my_posts = await UserService.get_user_posts(username)
        my_comments = await UserService.get_user_comments(username)
        activities = await UserService.get_user_activities(username)
        following = await UserService.get_user_following(username)

        return {
            "user": user,
            "my_posts": my_posts,
            "my_comments": my_comments,
            "activities": activities,
            "following": following
        }

    @staticmethod
    async def get_user_by_id(user_id: int) -> Dict[str, Any]:
        """通过用户ID获取用户信息"""
        user = await db.fetchone("SELECT * FROM users WHERE id = %s", user_id)
        if not user:
            return None
        
        # 计算用户等级 (简化逻辑：每100积分升1级)
        user_score = user.get("score", 0)
        level = user_score // 100
        if level < 1:
            level = 1
        
        return {
            "id": user["id"],
            "username": user["username"],
            "nickname": user.get("nickname", user["username"]),
            "level": level,
            "score": user_score,
            "vip_level": user.get("vip_level", 0),
            "bio": user.get("bio", ""),
            "post_count": user.get("post_count", 0),
            "comment_count": user.get("comment_count", 0),
            "follower_count": user.get("follower_count", 0),
            "avatar": user.get("avatar"),
            "created_at": user.get("created_at"),
            "last_login": user.get("last_login")
        }

# 创建用户服务实例
user_service = UserService()
