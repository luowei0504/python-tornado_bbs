import logging
from typing import Dict, List, Optional, Any, Tuple, Union
from datetime import datetime
from .models import UserStatus, PostStatus, CommentStatus
from .cache import cache_manager
from utils.logging import get_database_logger

# 创建日志记录器
logger = get_database_logger()

# 用户相关查询类
class UserQuery:
    def __init__(self, db):
        self.db = db

    # 获取所有用户
    async def get_all_users(self) -> List[Dict]:
        sql = """
        SELECT id, username, email, avatar, score, status, 
               last_login_time, created_at
        FROM users 
        WHERE deleted_at IS NULL
        """
        return await self.db.fetchall(sql)

    # 根据ID获取用户信息
    async def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """根据ID获取用户信息"""
        # 尝试从缓存获取
        cache_key = f"user:{user_id}"
        cached_user = await cache_manager.get(cache_key)
        if cached_user:
            return cached_user
            
        sql = """
        SELECT u.id, u.username, u.email, u.avatar, u.score, u.status,
               u.last_login_time, u.created_at, u.bio,
               (SELECT COUNT(*) FROM posts p WHERE p.user_id = u.id AND p.status = 0 AND p.deleted_at IS NULL) as post_count,
               (SELECT COUNT(*) FROM comments c WHERE c.user_id = u.id AND c.status = 0 AND c.deleted_at IS NULL) as comment_count,
               (SELECT COUNT(*) FROM follows f WHERE f.followed_user_id = u.id) as follower_count,
               (SELECT COUNT(*) FROM follows f WHERE f.user_id = u.id) as following_count
        FROM users u 
        WHERE u.id = %s AND u.deleted_at IS NULL
        """
        user = await self.db.fetchone(sql, (user_id,))
        
        # 缓存结果
        if user:
            await cache_manager.set(cache_key, user, expire=3600)
            
        return user

    # 根据用户名获取用户信息
    async def get_user_by_username(self, username: str) -> Optional[Dict]:
        """根据用户名获取用户信息"""
        # 尝试从缓存获取
        cache_key = f"user:username:{username}"
        cached_user = await cache_manager.get(cache_key)
        if cached_user:
            return cached_user
            
        sql = """
        SELECT u.id, u.username, u.password_hash, u.email, u.avatar, u.score, u.status, u.bio,
               (SELECT COUNT(*) FROM posts p WHERE p.user_id = u.id AND p.status = 0 AND p.deleted_at IS NULL) as post_count,
               (SELECT COUNT(*) FROM comments c WHERE c.user_id = u.id AND c.status = 0 AND c.deleted_at IS NULL) as comment_count,
               (SELECT COUNT(*) FROM follows f WHERE f.followed_user_id = u.id) as follower_count,
               (SELECT COUNT(*) FROM follows f WHERE f.user_id = u.id) as following_count
        FROM users u 
        WHERE u.username = %s AND u.deleted_at IS NULL
        """
        user = await self.db.fetchone(sql, (username,))
        
        # 缓存结果
        if user:
            await cache_manager.set(cache_key, user, expire=3600)
            
        return user

    # 根据邮箱获取用户信息
    async def get_user_by_email(self, email: str) -> Optional[Dict]:
        """根据邮箱获取用户信息"""
        sql = """
        SELECT u.id, u.username, u.password_hash, u.email, u.avatar, u.score, u.status, u.bio,
               (SELECT COUNT(*) FROM posts p WHERE p.user_id = u.id AND p.status = 0 AND p.deleted_at IS NULL) as post_count,
               (SELECT COUNT(*) FROM comments c WHERE c.user_id = u.id AND c.status = 0 AND c.deleted_at IS NULL) as comment_count,
               (SELECT COUNT(*) FROM follows f WHERE f.followed_user_id = u.id) as follower_count,
               (SELECT COUNT(*) FROM follows f WHERE f.user_id = u.id) as following_count
        FROM users u 
        WHERE u.email = %s AND u.deleted_at IS NULL
        """
        return await self.db.fetchone(sql, (email,))

    # 更新用户登录信息
    async def update_user_login_info(self, user_id: int, ip_address: str = None) -> bool:
        sql = """
        UPDATE users 
        SET last_login_time = NOW(), 
            updated_at = NOW()
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (user_id,))
            return affected > 0
        except Exception as e:
            logger.error(f"更新用户登录信息失败: {e}")
            return False

# 帖子相关查询类
class PostQuery:
    def __init__(self, db):
        self.db = db

    # 根据ID获取帖子
    async def get_post_by_id(self, post_id: int) -> Optional[Dict]:
        sql = """
        SELECT p.*, u.username, u.avatar, u.score as user_score
        FROM posts p
        JOIN users u ON p.user_id = u.id
        WHERE p.id = %s AND p.deleted_at IS NULL AND u.deleted_at IS NULL
        """
        return await self.db.fetchone(sql, (post_id,))

    # 获取所有帖子
    async def get_all_posts(self) -> List[Dict]:
        sql = """
        SELECT p.*, u.username, u.avatar
        FROM posts p
        JOIN users u ON p.user_id = u.id
        WHERE p.deleted_at IS NULL AND u.deleted_at IS NULL
        ORDER BY p.created_at DESC
        """
        return await self.db.fetchall(sql)

    # 获取帖子列表（分页）
    async def get_posts(self, page: int = 1, page_size: int = 20,
                        status: int = PostStatus.NORMAL.value,
                        is_passed: bool = True) -> Dict:
        offset = (page - 1) * page_size

        sql = """
        SELECT p.*, u.username, u.avatar,
               GROUP_CONCAT(t.name) as tag_names
        FROM posts p
        JOIN users u ON p.user_id = u.id
        LEFT JOIN post_tags pt ON p.id = pt.post_id
        LEFT JOIN tags t ON pt.tag_id = t.id
        WHERE p.status = %s 
          AND p.is_passed = %s
          AND p.deleted_at IS NULL
          AND u.deleted_at IS NULL
        GROUP BY p.id
        ORDER BY p.created_at DESC
        LIMIT %s OFFSET %s
        """

        posts = await self.db.fetchall(sql, (status, is_passed, page_size, offset))

        # 处理标签
        for post in posts:
            if post['tag_names']:
                post['tags'] = post['tag_names'].split(',')
            else:
                post['tags'] = []
            del post['tag_names']

        # 查询总数
        count_sql = """
        SELECT COUNT(*) as total
        FROM posts p
        JOIN users u ON p.user_id = u.id
        WHERE p.status = %s 
          AND p.is_passed = %s
          AND p.deleted_at IS NULL
          AND u.deleted_at IS NULL
        """
        total_result = await self.db.fetchone(count_sql, (status, is_passed))
        total = total_result['total'] if total_result else 0

        return {
            'posts': posts,
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }

    # 搜索帖子（分页）
    async def search_posts(self, keyword: str, page: int = 1, page_size: int = 20,
                           status: int = PostStatus.NORMAL.value,
                           is_passed: bool = True) -> Dict:
        offset = (page - 1) * page_size
        search_term = f"%{keyword}%"

        sql = """
        SELECT p.*, u.username, u.avatar,
               GROUP_CONCAT(t.name) as tag_names
        FROM posts p
        JOIN users u ON p.user_id = u.id
        LEFT JOIN post_tags pt ON p.id = pt.post_id
        LEFT JOIN tags t ON pt.tag_id = t.id
        WHERE p.status = %s 
          AND p.is_passed = %s
          AND p.deleted_at IS NULL
          AND u.deleted_at IS NULL
          AND (p.title LIKE %s OR p.content LIKE %s)
        GROUP BY p.id
        ORDER BY p.created_at DESC
        LIMIT %s OFFSET %s
        """

        posts = await self.db.fetchall(sql, (status, is_passed, search_term, search_term, page_size, offset))

        # 处理标签
        for post in posts:
            if post['tag_names']:
                post['tags'] = post['tag_names'].split(',')
            else:
                post['tags'] = []
            del post['tag_names']

        # 查询总数
        count_sql = """
        SELECT COUNT(*) as total
        FROM posts p
        JOIN users u ON p.user_id = u.id
        WHERE p.status = %s 
          AND p.is_passed = %s
          AND p.deleted_at IS NULL
          AND u.deleted_at IS NULL
          AND (p.title LIKE %s OR p.content LIKE %s)
        """
        total_result = await self.db.fetchone(count_sql, (status, is_passed, search_term, search_term))
        total = total_result['total'] if total_result else 0

        return {
            'posts': posts,
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size,
            'keyword': keyword
        }

    # 获取用户发布的帖子（分页）
    async def get_posts_by_user(self, user_id: int, page: int = 1,
                                page_size: int = 20) -> Dict:
        offset = (page - 1) * page_size

        sql = """
        SELECT p.*, u.username, u.avatar,
               GROUP_CONCAT(t.name) as tag_names
        FROM posts p
        JOIN users u ON p.user_id = u.id
        LEFT JOIN post_tags pt ON p.id = pt.post_id
        LEFT JOIN tags t ON pt.tag_id = t.id
        WHERE p.user_id = %s 
          AND p.status = %s
          AND p.deleted_at IS NULL
          AND u.deleted_at IS NULL
        GROUP BY p.id
        ORDER BY p.created_at DESC
        LIMIT %s OFFSET %s
        """

        posts = await self.db.fetchall(sql, (user_id, PostStatus.NORMAL.value, page_size, offset))

        for post in posts:
            if post['tag_names']:
                post['tags'] = post['tag_names'].split(',')
            else:
                post['tags'] = []
            del post['tag_names']

        count_sql = """
        SELECT COUNT(*) as total
        FROM posts p
        WHERE p.user_id = %s 
          AND p.status = %s
          AND p.deleted_at IS NULL
        """
        total_result = await self.db.fetchone(count_sql, (user_id, PostStatus.NORMAL.value))
        total = total_result['total'] if total_result else 0

        return {
            'posts': posts,
            'total': total,
            'page': page,
            'page_size': page_size
        }

    # 增加帖子浏览数
    async def increment_post_view_count(self, post_id: int) -> bool:
        sql = """
        UPDATE posts 
        SET view_count = view_count + 1,
            updated_at = NOW()
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (post_id,))
            return affected > 0
        except Exception as e:
            logger.error(f"增加帖子浏览数失败: {e}")
            return False

    # 获取帖子的标签
    async def get_post_tags(self, post_id: int) -> List[Dict]:
        sql = """
        SELECT t.id, t.name, t.description
        FROM tags t
        JOIN post_tags pt ON t.id = pt.tag_id
        WHERE pt.post_id = %s
        """
        return await self.db.fetchall(sql, (post_id,))

# 标签相关查询类
class TagQuery:
    def __init__(self, db):
        self.db = db

    # 获取所有标签（按帖子数量排序）
    async def get_all_tags(self) -> List[Dict]:
        sql = """
        SELECT t.*, COUNT(pt.post_id) as post_count
        FROM tags t
        LEFT JOIN post_tags pt ON t.id = pt.tag_id
        GROUP BY t.id
        ORDER BY post_count DESC, t.name
        """
        return await self.db.fetchall(sql)

    # 根据名称获取标签
    async def get_tag_by_name(self, name: str) -> Optional[Dict]:
        sql = "SELECT * FROM tags WHERE name = %s"
        return await self.db.fetchone(sql, (name,))

    # 根据标签获取帖子（分页）
    async def get_posts_by_tag(self, tag_id: int, page: int = 1,
                               page_size: int = 20) -> Dict:
        offset = (page - 1) * page_size

        sql = """
        SELECT p.*, u.username, u.avatar
        FROM posts p
        JOIN users u ON p.user_id = u.id
        JOIN post_tags pt ON p.id = pt.post_id
        WHERE pt.tag_id = %s 
          AND p.status = %s
          AND p.is_passed = TRUE
          AND p.deleted_at IS NULL
          AND u.deleted_at IS NULL
        ORDER BY p.created_at DESC
        LIMIT %s OFFSET %s
        """

        posts = await self.db.fetchall(sql, (tag_id, PostStatus.NORMAL.value, page_size, offset))

        count_sql = """
        SELECT COUNT(*) as total
        FROM posts p
        JOIN post_tags pt ON p.id = pt.post_id
        WHERE pt.tag_id = %s 
          AND p.status = %s
          AND p.is_passed = TRUE
          AND p.deleted_at IS NULL
        """
        total_result = await self.db.fetchone(count_sql, (tag_id, PostStatus.NORMAL.value))
        total = total_result['total'] if total_result else 0

        return {
            'posts': posts,
            'total': total,
            'page': page,
            'page_size': page_size
        }

# 评论相关查询类
class CommentQuery:
    def __init__(self, db):
        self.db = db

    # 获取帖子的评论（分页）
    async def get_comments_by_post(self, post_id: int, page: int = 1, 
                                   page_size: int = 50) -> Dict:
        offset = (page - 1) * page_size

        # 获取顶级评论
        sql = """
        SELECT c.*, u.username, u.avatar
        FROM comments c
        JOIN users u ON c.user_id = u.id
        WHERE c.post_id = %s 
          AND c.parent_id IS NULL
          AND c.status = %s
          AND c.deleted_at IS NULL
          AND u.deleted_at IS NULL
        ORDER BY c.created_at ASC
        LIMIT %s OFFSET %s
        """

        comments = await self.db.fetchall(sql, (post_id, CommentStatus.NORMAL.value, page_size, offset))

        if comments:
            # 获取所有顶级评论的ID
            comment_ids = [comment['id'] for comment in comments]
            
            # 一次性获取所有子评论
            # 动态生成占位符
            placeholders = ','.join(['%s'] * len(comment_ids))
            child_sql = f"""
            SELECT c.*, u.username, u.avatar
            FROM comments c
            JOIN users u ON c.user_id = u.id
            WHERE c.parent_id IN ({placeholders})
              AND c.status = %s
              AND c.deleted_at IS NULL
              AND u.deleted_at IS NULL
            ORDER BY c.parent_id, c.created_at ASC
            """
            
            child_comments = await self.db.fetchall(child_sql, comment_ids + [CommentStatus.NORMAL.value])
            
            # 将子评论组织到对应的父评论中
            child_comments_map = {}
            for child in child_comments:
                parent_id = child['parent_id']
                if parent_id not in child_comments_map:
                    child_comments_map[parent_id] = []
                child_comments_map[parent_id].append(child)
            
            # 为每个父评论设置子评论
            for comment in comments:
                comment['replies'] = child_comments_map.get(comment['id'], [])
        else:
            # 如果没有顶级评论，直接设置空列表
            for comment in comments:
                comment['replies'] = []

        count_sql = """
        SELECT COUNT(*) as total
        FROM comments c
        JOIN users u ON c.user_id = u.id
        WHERE c.post_id = %s 
          AND c.parent_id IS NULL
          AND c.status = %s
          AND c.deleted_at IS NULL
          AND u.deleted_at IS NULL
        """
        total_result = await self.db.fetchone(count_sql, (post_id, CommentStatus.NORMAL.value))
        total = total_result['total'] if total_result else 0

        return {
            'comments': comments,
            'total': total,
            'page': page,
            'page_size': page_size
        }

    # 根据ID获取评论
    async def get_comment_by_id(self, comment_id: int) -> Optional[Dict]:
        sql = """
        SELECT c.*, u.username, u.avatar, p.title as post_title
        FROM comments c
        JOIN users u ON c.user_id = u.id
        JOIN posts p ON c.post_id = p.id
        WHERE c.id = %s AND c.deleted_at IS NULL AND u.deleted_at IS NULL
        """
        return await self.db.fetchone(sql, (comment_id,))

    # 获取用户的评论列表（分页）
    async def get_comments_by_user(self, user_id: int, page: int = 1,
                                   page_size: int = 10) -> Dict:
        offset = (page - 1) * page_size

        sql = """
        SELECT c.*, u.username, u.avatar, p.title as post_title, p.id as post_id, p.status as post_status
        FROM comments c
        JOIN users u ON c.user_id = u.id
        JOIN posts p ON c.post_id = p.id
        WHERE c.user_id = %s
          AND c.status = %s
          AND c.deleted_at IS NULL
          AND u.deleted_at IS NULL
        ORDER BY c.created_at DESC
        LIMIT %s OFFSET %s
        """
        comments = await self.db.fetchall(sql, (user_id, CommentStatus.NORMAL.value, page_size, offset))
        
        # 获取总数
        count_sql = """
        SELECT COUNT(*) as total
        FROM comments c
        JOIN users u ON c.user_id = u.id
        JOIN posts p ON c.post_id = p.id
        WHERE c.user_id = %s
          AND c.status = %s
          AND c.deleted_at IS NULL
          AND u.deleted_at IS NULL
          AND p.deleted_at IS NULL
        """
        total_result = await self.db.fetchone(count_sql, (user_id, CommentStatus.NORMAL.value))
        total = total_result['total'] if total_result else 0
        
        return {
            'comments': comments,
            'total': total,
            'page': page,
            'page_size': page_size
        }

    # 增加评论点赞数
    async def increment_comment_like_count(self, comment_id: int) -> bool:
        sql = """
        UPDATE comments 
        SET like_count = like_count + 1,
            updated_at = NOW()
        WHERE id = %s
        """
        try:
            affected = await self.db.execute(sql, (comment_id,))
            return affected > 0
        except Exception as e:
            logger.error(f"增加评论点赞数失败: {e}")
            return False
    
    # 创建评论
    async def create_comment(self, user_id: int, post_id: int, content: str, parent_id: int = None) -> int:
        sql = """
        INSERT INTO comments (user_id, post_id, parent_id, content, status)
        VALUES (%s, %s, %s, %s, %s)
        """
        try:
            comment_id = await self.db.execute_in_transaction(
                sql, (user_id, post_id, parent_id, content, CommentStatus.NORMAL.value)
            )
            return comment_id
        except Exception as e:
            logger.error(f"创建评论失败: {e}")
            raise e

# 积分相关查询类
class ScoreQuery:
    def __init__(self, db):
        self.db = db

    # 获取用户积分（从users表）
    async def get_user_score(self, user_id: int) -> Optional[Dict]:
        sql = "SELECT id, username, score FROM users WHERE id = %s AND deleted_at IS NULL"
        return await self.db.fetchone(sql, (user_id,))

    # 获取用户积分记录（分页）
    async def get_score_records(self, user_id: int, page: int = 1,
                                page_size: int = 20) -> Dict:
        offset = (page - 1) * page_size

        sql = """
        SELECT s.*
        FROM scores s
        WHERE s.user_id = %s
        ORDER BY s.created_at DESC
        LIMIT %s OFFSET %s
        """

        records = await self.db.fetchall(sql, (user_id, page_size, offset))

        count_sql = "SELECT COUNT(*) as total FROM scores WHERE user_id = %s"
        total_result = await self.db.fetchone(count_sql, (user_id,))
        total = total_result['total'] if total_result else 0

        return {
            'records': records,
            'total': total,
            'page': page,
            'page_size': page_size
        }

    # 添加积分记录
    async def add_score_record(self, user_id: int, value: int,
                               source_type: str, source_id: int = None) -> bool:
        sql = """
        INSERT INTO scores (user_id, value, source_type, source_id)
        VALUES (%s, %s, %s, %s)
        """
        try:
            affected = await self.db.execute(sql, (user_id, value, source_type, source_id))

            # 同时更新users表中的积分
            if affected > 0:
                update_sql = """
                UPDATE users 
                SET score = score + %s,
                    updated_at = NOW()
                WHERE id = %s
                """
                await self.db.execute(update_sql, (value, user_id))

            return affected > 0
        except Exception as e:
            logger.error(f"添加积分记录失败: {e}")
            return False

# 收藏相关查询类
class FavoriteQuery:
    def __init__(self, db):
        self.db = db

    # 检查用户是否收藏了帖子
    async def is_post_favorited(self, user_id: int, post_id: int) -> bool:
        sql = """
        SELECT COUNT(*) as count
        FROM favorites
        WHERE user_id = %s AND post_id = %s
        """
        result = await self.db.fetchone(sql, (user_id, post_id))
        return result['count'] > 0 if result else False

    # 添加收藏
    async def add_favorite(self, user_id: int, post_id: int) -> bool:
        sql = """
        INSERT INTO favorites (user_id, post_id)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE created_at = CURRENT_TIMESTAMP
        """
        try:
            affected = await self.db.execute(sql, (user_id, post_id))

            # 更新帖子的收藏数
            if affected > 0:
                update_sql = """
                UPDATE posts 
                SET collect_count = collect_count + 1,
                    updated_at = NOW()
                WHERE id = %s
                """
                await self.db.execute(update_sql, (post_id,))

            return affected > 0
        except Exception as e:
            logger.error(f"添加收藏失败: {e}")
            return False

    # 移除收藏
    async def remove_favorite(self, user_id: int, post_id: int) -> bool:
        sql = "DELETE FROM favorites WHERE user_id = %s AND post_id = %s"
        try:
            affected = await self.db.execute(sql, (user_id, post_id))

            # 更新帖子的收藏数
            if affected > 0:
                update_sql = """
                UPDATE posts 
                SET collect_count = GREATEST(collect_count - 1, 0),
                    updated_at = NOW()
                WHERE id = %s
                """
                await self.db.execute(update_sql, (post_id,))

            return affected > 0
        except Exception as e:
            logger.error(f"移除收藏失败: {e}")
            return False

    # 获取用户收藏的帖子（分页）
    async def get_user_favorites(self, user_id: int, page: int = 1,
                                 page_size: int = 20) -> Dict:
        offset = (page - 1) * page_size

        sql = """
        SELECT p.*, p.id as post_id, u.username, u.avatar, f.created_at as favorited_at
        FROM favorites f
        JOIN posts p ON f.post_id = p.id
        JOIN users u ON p.user_id = u.id
        WHERE f.user_id = %s 
          AND p.deleted_at IS NULL
          AND p.is_passed = TRUE
          AND u.deleted_at IS NULL
        ORDER BY f.created_at DESC
        LIMIT %s OFFSET %s
        """

        favorites = await self.db.fetchall(sql, (user_id, page_size, offset))

        count_sql = """
        SELECT COUNT(*) as total
        FROM favorites f
        JOIN posts p ON f.post_id = p.id
        WHERE f.user_id = %s AND p.deleted_at IS NULL AND p.is_passed = TRUE
        """
        total_result = await self.db.fetchone(count_sql, (user_id,))
        total = total_result['total'] if total_result else 0

        return {
            'favorites': favorites,
            'total': total,
            'page': page,
            'page_size': page_size
        }

# 关注相关查询类
class FollowQuery:
    def __init__(self, db):
        self.db = db

    # 检查用户是否关注了另一个用户
    async def is_following(self, user_id: int, followed_user_id: int) -> bool:
        sql = """
        SELECT COUNT(*) as count
        FROM follows
        WHERE user_id = %s AND followed_user_id = %s
        """
        result = await self.db.fetchone(sql, (user_id, followed_user_id))
        return result['count'] > 0 if result else False

    # 添加关注
    async def add_follow(self, user_id: int, followed_user_id: int) -> bool:
        sql = """
        INSERT INTO follows (user_id, followed_user_id)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE created_at = CURRENT_TIMESTAMP
        """
        try:
            affected = await self.db.execute(sql, (user_id, followed_user_id))
            return affected > 0
        except Exception as e:
            logger.error(f"添加关注失败: {e}")
            return False

    # 取消关注
    async def remove_follow(self, user_id: int, followed_user_id: int) -> bool:
        sql = "DELETE FROM follows WHERE user_id = %s AND followed_user_id = %s"
        try:
            affected = await self.db.execute(sql, (user_id, followed_user_id))
            return affected > 0
        except Exception as e:
            logger.error(f"取消关注失败: {e}")
            return False

    # 获取用户关注的用户列表
    async def get_user_following(self, user_id: int, page: int = 1, page_size: int = 20) -> Dict:
        offset = (page - 1) * page_size

        sql = """
        SELECT u.id, u.username, u.avatar, u.score, u.status as user_status,
               f.created_at as followed_at
        FROM follows f
        JOIN users u ON f.followed_user_id = u.id
        WHERE f.user_id = %s AND u.deleted_at IS NULL
        ORDER BY f.created_at DESC
        LIMIT %s OFFSET %s
        """

        following = await self.db.fetchall(sql, (user_id, page_size, offset))

        count_sql = """
        SELECT COUNT(*) as total
        FROM follows f
        WHERE f.user_id = %s
        """
        total_result = await self.db.fetchone(count_sql, (user_id,))
        total = total_result['total'] if total_result else 0

        return {
            'following': following,
            'total': total,
            'page': page,
            'page_size': page_size
        }

    # 获取用户的粉丝列表
    async def get_user_followers(self, user_id: int, page: int = 1, page_size: int = 20) -> Dict:
        offset = (page - 1) * page_size

        sql = """
        SELECT u.id, u.username, u.avatar, u.score, u.status as user_status,
               f.created_at as followed_at
        FROM follows f
        JOIN users u ON f.user_id = u.id
        WHERE f.followed_user_id = %s AND u.deleted_at IS NULL
        ORDER BY f.created_at DESC
        LIMIT %s OFFSET %s
        """

        followers = await self.db.fetchall(sql, (user_id, page_size, offset))

        count_sql = """
        SELECT COUNT(*) as total
        FROM follows f
        WHERE f.followed_user_id = %s
        """
        total_result = await self.db.fetchone(count_sql, (user_id,))
        total = total_result['total'] if total_result else 0

        return {
            'followers': followers,
            'total': total,
            'page': page,
            'page_size': page_size
        }

# 点赞相关查询类
class LikeQuery:
    def __init__(self, db):
        self.db = db

    # 检查用户是否点赞了帖子
    async def is_post_liked(self, user_id: int, post_id: int) -> bool:
        sql = """
        SELECT COUNT(*) as count
        FROM likes
        WHERE user_id = %s AND post_id = %s
        """
        result = await self.db.fetchone(sql, (user_id, post_id))
        return result['count'] > 0 if result else False

    # 添加帖子点赞
    async def add_post_like(self, user_id: int, post_id: int) -> bool:
        sql = """
        INSERT INTO likes (user_id, post_id)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE created_at = CURRENT_TIMESTAMP
        """
        try:
            affected = await self.db.execute(sql, (user_id, post_id))

            # 更新帖子的点赞数
            if affected > 0:
                update_sql = """
                UPDATE posts 
                SET like_count = like_count + 1,
                    updated_at = NOW()
                WHERE id = %s
                """
                await self.db.execute(update_sql, (post_id,))

            return affected > 0
        except Exception as e:
            logger.error(f"添加帖子点赞失败: {e}")
            return False

    # 移除帖子点赞
    async def remove_post_like(self, user_id: int, post_id: int) -> bool:
        sql = "DELETE FROM likes WHERE user_id = %s AND post_id = %s"
        try:
            affected = await self.db.execute(sql, (user_id, post_id))

            # 更新帖子的点赞数
            if affected > 0:
                update_sql = """
                UPDATE posts 
                SET like_count = GREATEST(like_count - 1, 0),
                    updated_at = NOW()
                WHERE id = %s
                """
                await self.db.execute(update_sql, (post_id,))

            return affected > 0
        except Exception as e:
            logger.error(f"移除帖子点赞失败: {e}")
            return False

    # 检查用户是否点赞了评论
    async def is_comment_liked(self, user_id: int, comment_id: int) -> bool:
        sql = """
        SELECT COUNT(*) as count
        FROM likes
        WHERE user_id = %s AND comment_id = %s
        """
        result = await self.db.fetchone(sql, (user_id, comment_id))
        return result['count'] > 0 if result else False

    # 添加评论点赞
    async def add_comment_like(self, user_id: int, comment_id: int) -> bool:
        sql = """
        INSERT INTO likes (user_id, comment_id)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE created_at = CURRENT_TIMESTAMP
        """
        try:
            affected = await self.db.execute(sql, (user_id, comment_id))

            # 更新评论的点赞数
            if affected > 0:
                update_sql = """
                UPDATE comments 
                SET like_count = like_count + 1,
                    updated_at = NOW()
                WHERE id = %s
                """
                await self.db.execute(update_sql, (comment_id,))

            return affected > 0
        except Exception as e:
            logger.error(f"添加评论点赞失败: {e}")
            return False

    # 移除评论点赞
    async def remove_comment_like(self, user_id: int, comment_id: int) -> bool:
        sql = "DELETE FROM likes WHERE user_id = %s AND comment_id = %s"
        try:
            affected = await self.db.execute(sql, (user_id, comment_id))

            # 更新评论的点赞数
            if affected > 0:
                update_sql = """
                UPDATE comments 
                SET like_count = GREATEST(like_count - 1, 0),
                    updated_at = NOW()
                WHERE id = %s
                """
                await self.db.execute(update_sql, (comment_id,))

            return affected > 0
        except Exception as e:
            logger.error(f"移除评论点赞失败: {e}")
            return False

# 通知相关查询类
class NotificationQuery:
    def __init__(self, db):
        self.db = db

    # 创建通知
    async def create_notification(self, user_id: int, sender_id: int, notification_type: str, content: str, related_id: int = None, related_type: str = None) -> int:
        sql = """
        INSERT INTO notifications (user_id, sender_id, type, content, related_id, related_type)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        try:
            notification_id = await self.db.execute(sql, (user_id, sender_id, notification_type, content, related_id, related_type))
            return notification_id
        except Exception as e:
            logger.error(f"创建通知失败: {e}")
            raise e

    # 获取用户的未读通知
    async def get_unread_notifications(self, user_id: int, limit: int = 10) -> List[Dict]:
        sql = """
        SELECT n.*, u.username as sender_name, u.avatar as sender_avatar
        FROM notifications n
        JOIN users u ON n.sender_id = u.id
        WHERE n.user_id = %s AND n.is_read = 0
        ORDER BY n.created_at DESC
        LIMIT %s
        """
        return await self.db.fetchall(sql, (user_id, limit))

    # 获取用户的所有通知
    async def get_notifications(self, user_id: int, page: int = 1, page_size: int = 20) -> Dict:
        offset = (page - 1) * page_size
        sql = """
        SELECT n.*, u.username as sender_name, u.avatar as sender_avatar
        FROM notifications n
        JOIN users u ON n.sender_id = u.id
        WHERE n.user_id = %s
        ORDER BY n.created_at DESC
        LIMIT %s OFFSET %s
        """
        notifications = await self.db.fetchall(sql, (user_id, page_size, offset))

        count_sql = "SELECT COUNT(*) as total FROM notifications WHERE user_id = %s"
        total_result = await self.db.fetchone(count_sql, (user_id,))
        total = total_result['total'] if total_result else 0

        return {
            'notifications': notifications,
            'total': total,
            'page': page,
            'page_size': page_size
        }

    # 将通知标记为已读
    async def mark_notification_as_read(self, notification_id: int, user_id: int) -> bool:
        sql = """
        UPDATE notifications
        SET is_read = 1, updated_at = NOW()
        WHERE id = %s AND user_id = %s
        """
        try:
            affected = await self.db.execute(sql, (notification_id, user_id))
            return affected > 0
        except Exception as e:
            logger.error(f"标记通知为已读失败: {e}")
            return False

    # 将用户的所有通知标记为已读
    async def mark_all_notifications_as_read(self, user_id: int) -> bool:
        sql = """
        UPDATE notifications
        SET is_read = 1, updated_at = NOW()
        WHERE user_id = %s
        """
        try:
            affected = await self.db.execute(sql, (user_id,))
            return affected > 0
        except Exception as e:
            logger.error(f"标记所有通知为已读失败: {e}")
            return False

    # 获取用户的未读通知数量
    async def get_unread_notification_count(self, user_id: int) -> int:
        sql = "SELECT COUNT(*) as count FROM notifications WHERE user_id = %s AND is_read = 0"
        result = await self.db.fetchone(sql, (user_id,))
        return result['count'] if result else 0

    # 获取用户的最新通知（用于长轮询）
    async def get_latest_notifications(self, user_id: int, last_check_time: datetime) -> List[Dict]:
        sql = """
        SELECT n.*, u.username as sender_name, u.avatar as sender_avatar, 
               CASE 
                   WHEN n.related_type = 'comment' THEN 
                       (SELECT post_id FROM comments WHERE id = n.related_id) 
                   ELSE NULL 
               END as post_id
        FROM notifications n
        JOIN users u ON n.sender_id = u.id
        WHERE n.user_id = %s AND n.created_at > %s
        ORDER BY n.created_at DESC
        """
        return await self.db.fetchall(sql, (user_id, last_check_time))

# 统计相关查询类
class StatisticsQuery:
    def __init__(self, db):
        self.db = db

    # 获取用户积分排行榜
    async def get_user_ranking(self, limit: int = 100) -> List[Dict]:
        sql = """ 
        SELECT u.id, u.username, u.avatar, u.score, u.status as user_status,
               u.last_login_time,
               (SELECT COUNT(*) FROM posts p WHERE p.user_id = u.id AND p.deleted_at IS NULL) as article_count,
               (SELECT SUM(p.view_count) FROM posts p WHERE p.user_id = u.id AND p.deleted_at IS NULL) as total_views,
               (SELECT SUM(p.like_count) FROM posts p WHERE p.user_id = u.id AND p.deleted_at IS NULL) as total_likes,
               (SELECT SUM(p.comment_count) FROM posts p WHERE p.user_id = u.id AND p.deleted_at IS NULL) as total_comments,
               RANK() OVER (ORDER BY u.score DESC) as ranking
        FROM users u
        WHERE u.deleted_at IS NULL
        ORDER BY u.score DESC
        LIMIT %s
        """
        return await self.db.fetchall(sql, (limit,))

    # 获取热门帖子（指定天数内）
    async def get_hot_posts(self, days: int = 7, limit: int = 10) -> List[Dict]:
        sql = """ 
        SELECT p.*, u.username, u.avatar,
               (p.comment_count * 3 + p.like_count * 2 + p.view_count * 1) as hot_score
        FROM posts p
        JOIN users u ON p.user_id = u.id
        WHERE p.created_at >= DATE_SUB(NOW(), INTERVAL %s DAY)
          AND p.deleted_at IS NULL
          AND p.is_passed = TRUE
          AND u.deleted_at IS NULL
        ORDER BY hot_score DESC, p.created_at DESC
        LIMIT %s
        """
        return await self.db.fetchall(sql, (days, limit))

    # 获取系统统计信息
    async def get_statistics(self) -> Dict:
        try:
            stats = {}

            # 用户统计
            user_stats = await self.db.fetchone(""" 
                SELECT 
                    COUNT(*) as total_users,
                    SUM(CASE WHEN status = 0 THEN 1 ELSE 0 END) as active_users,
                    SUM(CASE WHEN status = 1 THEN 1 ELSE 0 END) as disabled_users,
                    SUM(CASE WHEN status = 2 THEN 1 ELSE 0 END) as deleted_users
                FROM users
            """)
            stats['users'] = user_stats

            # 帖子统计
            post_stats = await self.db.fetchone(""" 
                SELECT 
                    COUNT(*) as total_posts,
                    SUM(CASE WHEN is_passed = TRUE THEN 1 ELSE 0 END) as passed_posts,
                    SUM(view_count) as total_views,
                    SUM(like_count) as total_likes,
                    SUM(comment_count) as total_comments
                FROM posts
                WHERE deleted_at IS NULL
            """)
            stats['posts'] = post_stats

            # 评论统计
            comment_stats = await self.db.fetchone(""" 
                SELECT COUNT(*) as total_comments
                FROM comments
                WHERE deleted_at IS NULL
            """)
            stats['comments'] = comment_stats

            # 标签统计
            tag_stats = await self.db.fetchone(""" 
                SELECT COUNT(*) as total_tags
                FROM tags
            """)
            stats['tags'] = tag_stats

            return stats

        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
            return {}



# 数据库查询类
class DatabaseQuery:
    def __init__(self, db):
        self.user = UserQuery(db)
        self.post = PostQuery(db)
        self.tag = TagQuery(db)
        self.comment = CommentQuery(db)
        self.score = ScoreQuery(db)
        self.favorite = FavoriteQuery(db)
        self.like = LikeQuery(db)
        self.follow = FollowQuery(db)
        self.statistics = StatisticsQuery(db)
        self.notification = NotificationQuery(db)

    # 检查帖子是否收藏
    async def is_post_favorited(self, user_id: int, post_id: int) -> bool:
        return await self.favorite.is_post_favorited(user_id, post_id)
    # 添加收藏
    async def add_favorite(self, user_id: int, post_id: int) -> bool:
        return await self.favorite.add_favorite(user_id, post_id)
    # 删除收藏
    async def remove_favorite(self, user_id: int, post_id: int) -> bool:
        return await self.favorite.remove_favorite(user_id, post_id)
    # 获取用户收藏的帖子
    async def get_user_favorites(self, user_id: int, page: int = 1,
                                 page_size: int = 20) -> Dict:
        return await self.favorite.get_user_favorites(user_id, page, page_size)

    # 获取用户排名
    async def get_user_ranking(self, limit: int = 100) -> List[Dict]:
        return await self.statistics.get_user_ranking(limit)
    # 获取热门帖子（指定天数内）
    async def get_hot_posts(self, days: int = 7, limit: int = 10) -> List[Dict]:
        return await self.statistics.get_hot_posts(days, limit)
    # 获取系统统计信息
    async def get_statistics(self) -> Dict:
        return await self.statistics.get_statistics()

    # 用户相关方法
    async def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        return await self.user.get_user_by_id(user_id)
    # 根据用户名获取用户信息
    async def get_user_by_username(self, username: str) -> Optional[Dict]:
        return await self.user.get_user_by_username(username)

    # 帖子相关方法
    async def get_posts(self, page: int = 1, page_size: int = 20) -> Dict:
        return await self.post.get_posts(page=page, page_size=page_size)
    # 获取帖子详情（包括评论）
    async def get_post_by_id(self, post_id: int) -> Optional[Dict]:
        return await self.post.get_post_by_id(post_id)
    # 获取用户发布的帖子
    async def get_posts_by_user(self, user_id: int, page: int = 1, page_size: int = 20) -> Dict:
        return await self.post.get_posts_by_user(user_id, page=page, page_size=page_size)
    # 获取标签下的帖子
    async def get_posts_by_tag(self, tag_id: int, page: int = 1, page_size: int = 20) -> Dict:
        return await self.tag.get_posts_by_tag(tag_id, page=page, page_size=page_size)
    
    # 搜索帖子
    async def search_posts(self, keyword: str, page: int = 1, page_size: int = 20) -> Dict:
        return await self.post.search_posts(keyword=keyword, page=page, page_size=page_size)

    # 标签相关方法
    async def get_all_tags(self) -> List[Dict]:
        return await self.tag.get_all_tags()

    # 评论相关方法
    async def get_comments_by_user(self, user_id: int, page: int = 1, page_size: int = 20) -> Dict:
        return await self.comment.get_comments_by_user(user_id, page=page, page_size=page_size)
    
    # 通知相关方法
    async def create_notification(self, user_id: int, sender_id: int, notification_type: str, content: str, related_id: int = None, related_type: str = None) -> int:
        return await self.notification.create_notification(user_id, sender_id, notification_type, content, related_id, related_type)
    
    async def get_unread_notifications(self, user_id: int, limit: int = 10) -> List[Dict]:
        return await self.notification.get_unread_notifications(user_id, limit)
    
    async def get_notifications(self, user_id: int, page: int = 1, page_size: int = 20) -> Dict:
        return await self.notification.get_notifications(user_id, page, page_size)
    # 标记通知为已读
    async def mark_notification_as_read(self, notification_id: int, user_id: int) -> bool:
        return await self.notification.mark_notification_as_read(notification_id, user_id)
    # 标记所有通知为已读
    async def mark_all_notifications_as_read(self, user_id: int) -> bool:
        return await self.notification.mark_all_notifications_as_read(user_id)
    # 获取未读通知数量
    async def get_unread_notification_count(self, user_id: int) -> int:
        return await self.notification.get_unread_notification_count(user_id)
    # 获取最新通知
    async def get_latest_notifications(self, user_id: int, last_check_time: datetime) -> List[Dict]:
        return await self.notification.get_latest_notifications(user_id, last_check_time)
    
    # 增加帖子浏览量
    async def increment_post_view_count(self, post_id: int) -> bool:
        return await self.post.increment_post_view_count(post_id)
    
    # 点赞相关方法
    async def is_post_liked(self, user_id: int, post_id: int) -> bool:
        return await self.like.is_post_liked(user_id, post_id)
    # 点赞帖子
    async def add_post_like(self, user_id: int, post_id: int) -> bool:
        return await self.like.add_post_like(user_id, post_id)
    # 取消点赞
    async def remove_post_like(self, user_id: int, post_id: int) -> bool:
        return await self.like.remove_post_like(user_id, post_id)
    
    # 关注相关方法
    async def is_following(self, user_id: int, followed_user_id: int) -> bool:
        return await self.follow.is_following(user_id, followed_user_id)
    # 关注用户
    async def add_follow(self, user_id: int, followed_user_id: int) -> bool:
        return await self.follow.add_follow(user_id, followed_user_id)
    # 取消关注
    async def remove_follow(self, user_id: int, followed_user_id: int) -> bool:
        return await self.follow.remove_follow(user_id, followed_user_id)
    # 获取用户关注的用户
    async def get_user_following(self, user_id: int, page: int = 1, page_size: int = 20) -> Dict:
        return await self.follow.get_user_following(user_id, page, page_size)
    # 获取用户粉丝
    async def get_user_followers(self, user_id: int, page: int = 1, page_size: int = 20) -> Dict:
        return await self.follow.get_user_followers(user_id, page, page_size)
    
    # 评论相关方法
    async def get_comments_by_post(self, post_id: int, page: int = 1, page_size: int = 50) -> Dict:
        return await self.comment.get_comments_by_post(post_id, page=page, page_size=page_size)
    
    async def get_comment_by_id(self, comment_id: int) -> Optional[Dict]:
        return await self.comment.get_comment_by_id(comment_id)
    
    async def create_comment(self, user_id: int, post_id: int, content: str, parent_id: int = None) -> int:
        return await self.comment.create_comment(user_id, post_id, content, parent_id)