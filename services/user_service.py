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
                "post_title": comment["post_title"],
                "post_status": comment["post_status"]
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
            # 计算用户等级 (简化逻辑：每100积分升1级)
            user_score = followed_user.get("score", 0)
            level = user_score // 100
            if level < 1:
                level = 1

            result.append({
                "id": followed_user["id"],
                "username": followed_user["username"],
                "level": level,
                "avatar": followed_user.get("avatar"),
                "followed_at": followed_user["followed_at"].strftime("%Y-%m-%d %H:%M:%S")
            })

        return result

    # 获取用户的粉丝列表
    @staticmethod
    async def get_user_followers(username: str, limit: int = 10) -> List[Dict[str, Any]]:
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
            # 计算用户等级 (简化逻辑：每100积分升1级)
            user_score = follower.get("score", 0)
            level = user_score // 100
            if level < 1:
                level = 1

            result.append({
                "id": follower["id"],
                "username": follower["username"],
                "level": level,
                "avatar": follower.get("avatar"),
                "followed_at": follower["followed_at"].strftime("%Y-%m-%d %H:%M:%S")
            })

        return result

    # 检查用户是否关注了另一个用户
    @staticmethod
    async def is_following(user_id: int, followed_user_id: int) -> bool:
        return await db.query.is_following(user_id, followed_user_id)

    # 添加关注
    @staticmethod
    async def add_follow(user_id: int, followed_user_id: int) -> bool:
        # 不能关注自己
        if user_id == followed_user_id:
            return False

        # 检查目标用户是否存在
        target_user = await db.query.user.get_user_by_id(followed_user_id)
        if not target_user:
            return False

        # 添加关注
        success = await db.query.add_follow(user_id, followed_user_id)
        
        # 如果关注成功，更新用户的关注数和被关注用户的粉丝数
        if success:
            try:
                # 更新当前用户的关注数
                await db.execute(
                    "UPDATE users SET following_count = following_count + 1 WHERE id = %s",
                    (user_id,)
                )
                
                # 更新被关注用户的粉丝数
                await db.execute(
                    "UPDATE users SET follower_count = follower_count + 1 WHERE id = %s",
                    (followed_user_id,)
                )
            except Exception as e:
                import logging
                logging.error(f"更新关注计数失败: {e}")
        
        return success

    # 取消关注
    @staticmethod
    async def remove_follow(user_id: int, followed_user_id: int) -> bool:
        # 取消关注
        success = await db.query.remove_follow(user_id, followed_user_id)
        
        # 如果取消关注成功，更新用户的关注数和被关注用户的粉丝数
        if success:
            try:
                # 更新当前用户的关注数
                await db.execute(
                    "UPDATE users SET following_count = GREATEST(following_count - 1, 0) WHERE id = %s",
                    (user_id,)
                )
                
                # 更新被关注用户的粉丝数
                await db.execute(
                    "UPDATE users SET follower_count = GREATEST(follower_count - 1, 0) WHERE id = %s",
                    (followed_user_id,)
                )
            except Exception as e:
                import logging
                logging.error(f"更新关注计数失败: {e}")
        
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
        user = await db.query.get_user_by_id(user_id)
        if not user:
            return None
        
        # 检查用户是否已注销
        from database.models import UserStatus
        if user['status'] == UserStatus.DELETED.value:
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
            return await db.deletion.soft_delete_user(user_id)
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
            
            if 'email' in updated_data:
                set_clauses.append("email = %s")
                values.append(updated_data['email'])
            
            # 暂时注释掉bio字段更新，因为数据库表中还没有这个字段
            # if 'bio' in updated_data:
            #     set_clauses.append("bio = %s")
            #     values.append(updated_data['bio'])
            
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
            await db.execute(sql, tuple(values))
            
            return True
        except Exception as e:
            import logging
            logging.error(f"更新用户资料失败: {e}")
            return False

# 创建用户服务实例
user_service = UserService()