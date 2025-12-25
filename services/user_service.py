from typing import Dict, List, Any, Optional
import datetime
from database import db
from .base_service import ServiceBase

# 用户服务类
class UserService(ServiceBase):

    # 获取用户个人资料
    @staticmethod
    async def get_user_profile(username: str) -> Dict[str, Any]:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        # 从数据库获取用户信息
        user = await db.query.get_user_by_username(username)
        if not user:
            raise ValueError("用户不存在")

        # 计算用户等级
        user_score = user.get("score", 0)
        level = UserService._calculate_level(user_score)

        return {
            "id": user["id"],  # 添加用户ID字段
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
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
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
            formatted_post = UserService._format_datetime_fields(post, datetime_fields=["created_at"])
            result.append({
                "id": formatted_post["id"],
                "title": formatted_post["title"],
                "created_at": formatted_post["created_at"],
                "views": formatted_post["view_count"],
                "comments": formatted_post["comment_count"],
                "likes": formatted_post["like_count"]
            })

        return result

    # 获取用户的评论
    @staticmethod
    async def get_user_comments(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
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
            formatted_comment = UserService._format_datetime_fields(comment, datetime_fields=["created_at"])
            result.append({
                "id": formatted_comment["id"],
                "content": formatted_comment["content"],
                "created_at": formatted_comment["created_at"],
                "post_id": formatted_comment["post_id"],
                "post_title": formatted_comment["post_title"],
                "post_status": formatted_comment["post_status"]
            })

        return result

    # 收藏帖子
    @staticmethod
    async def get_user_favorites(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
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
            formatted_favorite = UserService._format_datetime_fields(favorite, datetime_fields=["favorited_at"])
            result.append({
                "id": formatted_favorite["id"],
                "post_id": formatted_favorite["post_id"],
                "post_title": formatted_favorite["title"],
                "created_at": formatted_favorite["favorited_at"]
            })

        return result

    # 关注的用户
    @staticmethod
    async def get_user_following(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        # 先获取用户ID
        user = await db.query.get_user_by_username(username)
        if not user:
            return []

        # 获取用户关注的用户列表
        following_result = await db.query.get_user_following(user["id"], page=1, page_size=limit)
        following = following_result.get("following", [])

        # 转换为需要的格式
        result = []
        for followed_user in following:
            # 计算用户等级
            user_score = followed_user.get("score", 0)
            level = UserService._calculate_level(user_score)
            # 格式化时间
            formatted_followed_user = UserService._format_datetime_fields(followed_user, datetime_fields=["followed_at"])

            result.append({
                "id": formatted_followed_user["id"],
                "username": formatted_followed_user["username"],
                "level": level,
                "avatar": formatted_followed_user.get("avatar"),
                "followed_at": formatted_followed_user["followed_at"]
            })

        return result

    # 获取用户的粉丝列表
    @staticmethod
    async def get_user_followers(username: str, limit: int = 10) -> List[Dict[str, Any]]:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        # 先获取用户ID
        user = await db.query.get_user_by_username(username)
        if not user:
            return []

        # 获取用户的粉丝列表
        followers_result = await db.query.get_user_followers(user["id"], page=1, page_size=limit)
        followers = followers_result.get("followers", [])

        # 转换为需要的格式
        result = []
        for follower in followers:
            # 计算用户等级
            user_score = follower.get("score", 0)
            level = UserService._calculate_level(user_score)
            # 格式化时间
            formatted_follower = UserService._format_datetime_fields(follower, datetime_fields=["followed_at"])

            result.append({
                "id": formatted_follower["id"],
                "username": formatted_follower["username"],
                "level": level,
                "avatar": formatted_follower.get("avatar"),
                "followed_at": formatted_follower["followed_at"]
            })

        return result

    # 检查用户是否关注了另一个用户
    @staticmethod
    async def is_following(user_id: int, followed_user_id: int) -> bool:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        return await db.query.is_following(user_id, followed_user_id)

    # 添加关注
    @staticmethod
    async def add_follow(user_id: int, followed_user_id: int) -> bool:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        # 不能关注自己
        if user_id == followed_user_id:
            return False

        # 检查目标用户是否存在
        target_user = await UserService._execute_with_logging(
            lambda *args, **kwargs: db.query.user.get_user_by_id(followed_user_id),
            "获取目标用户信息"
        )
        if not target_user:
            return False

        # 添加关注
        success = await UserService._execute_with_logging(
            lambda *args, **kwargs: db.query.add_follow(user_id, followed_user_id),
            "添加关注关系"
        )
        
        # 如果关注成功，清除相关用户的信息缓存（下次查询会重新计算关注数）
        if success:
            # 清除相关用户的信息缓存
            from database.cache import cache_manager
            
            # 直接查询数据库获取用户名，避免使用缓存
            user = await db.fetchone("SELECT username FROM users WHERE id = %s", (user_id,))
            user_username = user.get('username') if user else None
            
            followed_user = await db.fetchone("SELECT username FROM users WHERE id = %s", (followed_user_id,))
            followed_username = followed_user.get('username') if followed_user else None
            
            # 清除所有相关缓存
            await cache_manager.delete(f"user:{user_id}")
            await cache_manager.delete(f"user:{followed_user_id}")
            
            if user_username:
                await cache_manager.delete(f"user:username:{user_username}")
            if followed_username:
                await cache_manager.delete(f"user:username:{followed_username}")
        
        return success

    # 取消关注
    @staticmethod
    async def remove_follow(user_id: int, followed_user_id: int) -> bool:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        # 取消关注
        success = await UserService._execute_with_logging(
            lambda *args, **kwargs: db.query.follow.remove_follow(user_id, followed_user_id),
            "取消关注关系"
        )
        
        # 如果取消关注成功，清除相关用户的信息缓存（下次查询会重新计算关注数）
        if success:
            # 清除相关用户的信息缓存
            from database.cache import cache_manager
            
            # 直接查询数据库获取用户名，避免使用缓存
            user = await db.fetchone("SELECT username FROM users WHERE id = %s", (user_id,))
            user_username = user.get('username') if user else None
            
            followed_user = await db.fetchone("SELECT username FROM users WHERE id = %s", (followed_user_id,))
            followed_username = followed_user.get('username') if followed_user else None
            
            # 清除所有相关缓存
            await cache_manager.delete(f"user:{user_id}")
            await cache_manager.delete(f"user:{followed_user_id}")
            
            if user_username:
                await cache_manager.delete(f"user:username:{user_username}")
            if followed_username:
                await cache_manager.delete(f"user:username:{followed_username}")
        
        return success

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
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        user = await db.query.get_user_by_id(user_id)
        if not user:
            return None
        
        # 检查用户是否已注销
        from database.models import UserStatus
        if user['status'] == UserStatus.DELETED.value:
            return None
        
        # 计算用户等级 (简化逻辑：每100积分升1级)
        user_score = user.get("score", 0)
        level = UserService._calculate_level(user_score)
        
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
    
    # 根据用户名获取用户信息
    @staticmethod
    async def get_user_by_username(username: str) -> Optional[Dict]:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        return await db.query.get_user_by_username(username)
    
    # 账号注销（软删除）
    @staticmethod
    async def delete_account(user_id: int) -> bool:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        return await UserService._execute_with_logging(
            lambda *args, **kwargs: db.deletion.soft_delete_user(user_id),
            "账号注销操作",
            default_return=False
        )
    
    # 更新用户个人资料
    @staticmethod
    async def update_user_profile(user_id: int, updated_data: Dict[str, Any]) -> bool:
        # 确保数据库查询服务已初始化
        await UserService._ensure_db_connected()
        
        async def update_profile():
            # 在更新数据库之前获取旧的用户信息
            from database.cache import cache_manager
            old_user = await db.query.get_user_by_id(user_id)
            
            # 构建更新SQL
            set_clauses = []
            values = []
            
            # 添加更新字段
            if 'username' in updated_data:
                set_clauses.append("username = %s")
                values.append(updated_data['username'])
            
            if 'email' in updated_data:
                set_clauses.append("email = %s")
                values.append(updated_data['email'])
            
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
            row_count = await db.execute(sql, tuple(values))
            
            # 如果更新成功，清除用户缓存
            if row_count > 0:
                # 清除用户ID缓存
                await cache_manager.delete(f"user:{user_id}")
                # 如果更新了用户名，清除新旧用户名缓存
                if 'username' in updated_data:
                    # 清除新用户名缓存（如果存在）
                    await cache_manager.delete(f"user:username:{updated_data['username']}")
                    # 清除旧用户名缓存
                    if old_user and old_user['username'] != updated_data.get('username'):
                        await cache_manager.delete(f"user:username:{old_user['username']}")
            
            return row_count > 0
        
        return await UserService._execute_with_logging(
            update_profile,
            "更新用户资料",
            default_return=False
        )

# 创建用户服务实例
user_service = UserService()