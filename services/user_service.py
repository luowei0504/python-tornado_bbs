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
            "email": user.get("email"),  # 添加email字段
            "nickname": user.get("nickname", user["username"]),
            "level": level,
            "score": user_score,
            "vip_level": user.get("vip_level", 0),
            "bio": user.get("bio", ""),
            "post_count": user.get("post_count", 0),
            "comment_count": user.get("comment_count", 0),
            "follower_count": user.get("follower_count", 0),
            "following_count": user.get("following_count", 0),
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
        comments_result = await db.query.get_comments_by_user(user["id"], page=1, page_size=limit)
        comments = comments_result.get("comments", [])
        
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
        favorites_result = await db.query.get_user_favorites(user["id"], page=1, page_size=limit)
        favorites = favorites_result.get("favorites", [])

        # 转换为需要的格式
        result = []
        for favorite in favorites:
            result.append({
                "id": favorite["id"],
                "post_id": favorite["post_id"],
                "post_title": favorite["title"],
                "created_at": favorite["favorited_at"].strftime("%Y-%m-%d %H:%M:%S")
            })

        return result

    # 关注的用户
    @staticmethod
    async def get_user_following(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 模拟数据：关注的用户
        return [
            {
                "username": "user1",
                "level": 3,
                "avatar": None
            },
            {
                "username": "user2",
                "level": 5,
                "avatar": None
            },
            {
                "username": "user3",
                "level": 2,
                "avatar": None
            }
        ]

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


        # 添加模拟活动数据
        activities = [
            {
                "content": "发布了文章《Python学习笔记》",
                "time": "2小时前"
            },
            {
                "content": "评论了文章《Tornado框架详解》",
                "time": "5小时前"
            },
            {
                "content": "收藏了文章《异步编程指南》",
                "time": "1天前"
            },
            {
                "content": "获得了'积极参与者'成就",
                "time": "3天前"
            }
        ]

        return {
            "user": user,
            "favorites": favorites,
            "following": following,
            "my_posts": my_posts,
            "my_comments": my_comments,
            "activities": activities,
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
            "email": user.get("email"),  # 添加email字段
            "nickname": user.get("nickname", user["username"]),
            "level": level,
            "score": user_score,
            "vip_level": user.get("vip_level", 0),
            "bio": user.get("bio", ""),
            "post_count": user.get("post_count", 0),
            "comment_count": user.get("comment_count", 0),
            "follower_count": user.get("follower_count", 0),
            "following_count": user.get("following_count", 0),
            "avatar": user.get("avatar"),
            "created_at": user.get("created_at"),
            "last_login": user.get("last_login")
        }
    
    # 账号注销（软删除）
    @staticmethod
    async def delete_account(user_id: int) -> bool:

        from database import db
        try:
            return await db.soft_delete_user(user_id)
        except Exception as e:
            import logging
            logging.error(f"账号注销失败: {e}")
            return False
    
    # 更新用户个人资料
    @staticmethod
    async def update_user_profile(user_id: int, updated_data: Dict[str, Any]) -> bool:
        try:
            # 构建更新SQL
            set_clauses = []
            values = []
            
            # 添加更新字段
            if 'username' in updated_data:
                set_clauses.append("username = %s")
                values.append(updated_data['username'])
            
            if 'bio' in updated_data:
                set_clauses.append("bio = %s")
                values.append(updated_data['bio'])
            
            if 'avatar' in updated_data:
                set_clauses.append("avatar = %s")
                values.append(updated_data['avatar'])
            
            # 添加更新时间
            set_clauses.append("updated_at = %s")
            values.append(datetime.datetime.now())
            
            # 添加用户ID条件
            values.append(user_id)
            
            # 执行更新
            sql = f"UPDATE users SET {', '.join(set_clauses)} WHERE id = %s"
            await db.execute(sql, *values)
            
            return True
        except Exception as e:
            import logging
            logging.error(f"更新用户资料失败: {e}")
            return False

# 创建用户服务实例
user_service = UserService()