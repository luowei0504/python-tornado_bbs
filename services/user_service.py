from typing import Dict, List, Any, Optional
import datetime
from database import db

# 用户服务类
class UserService:

    # 获取用户个人资料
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

    # 获取用户发布的帖子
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

    # 获取用户的评论
    @staticmethod
    async def get_user_comments(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 先获取用户ID
        user = await db.query.get_user_by_username(username)
        if not user:
            return []

        # 获取用户的评论
        comments = await db.query.get_comments_by_user(user["id"], limit)
        
        # 转换为需要的格式
        result = []
        for comment in comments:
            result.append({
                "id": comment["id"],
                "content": comment["content"],
                "created_at": comment["created_at"].strftime("%Y-%m-%d %H:%M:%S"),
                "post_id": comment["post_id"],
                "post_title": comment["post_title"]
            })

        return result

    # 收藏帖子
    @staticmethod
    async def get_user_favorites(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 先获取用户ID
        user = await db.query.get_user_by_username(username)
        if not user:
            return []

        # 获取用户收藏的帖子
        favorites = await db.query.get_favorites_by_user(user["id"], limit)

        # 转换为需要的格式
        result = []
        for favorite in favorites:
            result.append({
                "id": favorite["id"],
                "post_id": favorite["post_id"],
                "post_title": favorite["post_title"],
                "created_at": favorite["created_at"].strftime("%Y-%m-%d %H:%M:%S")
            })

        return result

    # 关注的用户
    @staticmethod
    async def get_user_following(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        user = await db.query.get_user_by_username(username)
        if not user:
            return []

        # 获取用户关注的用户
        following = await db.query.get_following_by_user(user["id"], limit)

        # 转换为需要的格式
        result = []
        for follow in following:
            result.append({
                "id": follow["id"],
                "username": follow["username"],
                "nickname": follow.get("nickname", follow["username"]),
                "created_at": follow["created_at"].strftime("%Y-%m-%d %H:%M:%S")
            })

        return result

    # 获取用户收藏的帖子、关注的用户、发布的帖子、用户的评论
    @staticmethod
    async def get_user_profile_data(username: str) -> Dict[str, Any]:
        user = await UserService.get_user_profile(username)
        # 收藏的帖子
        favorites = await UserService.get_user_favorites(username)
        # 关注的用户
        following = await UserService.get_user_following(username)
        # 发布的帖子
        my_posts = await UserService.get_user_posts(username)
        # 用户的评论
        my_comments = await UserService.get_user_comments(username)


        return {
            "user": user,
            "favorites": favorites,
            "following": following,
            "my_posts": my_posts,
            "my_comments": my_comments,
        }

    # 获取用户完整个人资料（包含等级、积分）
    @staticmethod
    async def get_user_by_id(user_id: int) -> Dict[str, Any]:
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
