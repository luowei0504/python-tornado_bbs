from database import db
import logging
from typing import Dict, List, Any, Optional
from services import score_service
from services.base_service import ServiceBase
from services.notification_service import NotificationService

# 创建日志记录器
logger = logging.getLogger(__name__)

# 帖子服务类
class PostService(ServiceBase):

    # 首页帖子列表
    @staticmethod
    async def get_posts_with_pagination(page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        # 从数据库获取帖子列表
        posts_data = await db.query.get_posts(page=page, page_size=page_size)
        articles = posts_data['posts']
        total_posts = posts_data['total']
        total_pages = posts_data['total_pages']
        
        # 格式化帖子数据
        formatted_articles = PostService._format_posts(articles)
        
        # 生成分页数据
        pagination = PostService._generate_pagination(page, total_pages, total_posts)
        
        return {
            'posts': formatted_articles,
            'pagination': pagination
        }

    # 搜索帖子列表（分页）
    @staticmethod
    async def search_posts_with_pagination(keyword: str, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        # 从数据库获取搜索结果
        posts_data = await db.query.search_posts(keyword=keyword, page=page, page_size=page_size)
        articles = posts_data['posts']
        total_posts = posts_data['total']
        total_pages = posts_data['total_pages']
        
        # 格式化帖子数据
        formatted_articles = PostService._format_posts(articles)
        
        # 生成分页数据
        pagination = PostService._generate_pagination(page, total_pages, total_posts)
        
        return {
            'posts': formatted_articles,
            'pagination': pagination,
            'keyword': keyword
        }

    # 首页热门帖子列表
    @staticmethod
    async def get_hot_posts(days: int = 7, limit: int = 5) -> List[Dict]:
        """获取热门帖子"""

        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        hot_posts = await db.query.get_hot_posts(days=days, limit=limit)
        return PostService._format_posts(hot_posts)

    # 帖子总数统计信息
    @staticmethod
    async def get_site_statistics() -> Dict[str, int]:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        stats_data = await db.query.get_statistics()
        return {
            # 帖子总数
            "total_posts": stats_data.get('posts', {}).get('total_posts', 0),

        }

    # 热门标签列表
    @staticmethod
    async def get_hot_tags(limit: int = 10) -> List[Dict]:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        tags = await db.query.get_all_tags()
        return tags[:limit]  # 取前10个热门标签

    # 根据标签获取帖子列表
    @staticmethod
    async def get_posts_by_tag(tag_id: int, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        # 从数据库获取帖子列表
        posts_data = await db.query.get_posts_by_tag(tag_id=tag_id, page=page, page_size=page_size)
        articles = posts_data['posts']
        total_posts = posts_data['total']
        total_pages = (total_posts + page_size - 1) // page_size
        
        # 格式化帖子数据
        formatted_articles = PostService._format_posts(articles)
        
        # 生成分页数据
        pagination = PostService._generate_pagination(page, total_pages, total_posts)
        
        return {
            'posts': formatted_articles,
            'pagination': pagination
        }

    # 根据标签ID获取标签信息
    @staticmethod
    async def get_tag_by_id(tag_id: int) -> Optional[Dict]:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        # 从数据库获取所有标签
        tags = await db.query.get_all_tags()
        # 查找指定ID的标签
        for tag in tags:
            if tag['id'] == tag_id:
                return tag
        return None

    # 根据帖子ID获取单个帖子
    @staticmethod
    async def get_post_by_id(post_id: int) -> Optional[Dict]:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        post = await db.query.get_post_by_id(post_id)
        if post:
            return PostService._format_posts([post])[0]  # 使用现有的格式化方法
        return None
    
    # 增加帖子浏览量
    @staticmethod
    async def increment_post_view_count(post_id: int) -> bool:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        return await db.query.increment_post_view_count(post_id)
    
    # 检查用户是否已点赞帖子
    @staticmethod
    async def is_post_liked(user_id: int, post_id: int) -> bool:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        return await db.query.is_post_liked(user_id, post_id)
    
    # 切换帖子点赞状态（点赞/取消点赞）
    @staticmethod
    async def toggle_post_like(user_id: int, post_id: int) -> Dict:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        try:
            # 检查当前点赞状态
            is_liked = await db.query.is_post_liked(user_id, post_id)
            
            if is_liked:
                # 已点赞，取消点赞
                success = await db.query.remove_post_like(user_id, post_id)
                if success:
                    # 获取更新后的帖子信息
                    post = await PostService.get_post_by_id(post_id)
                    return {
                        "success": True,
                        "liked": False,
                        "like_count": post.get("like_count", 0)
                    }
                return {"success": False, "message": "取消点赞失败"}
            else:
                # 未点赞，添加点赞
                success = await db.query.add_post_like(user_id, post_id)
                if success:
                    # 获取更新后的帖子信息
                    post = await PostService.get_post_by_id(post_id)
                    return {
                        "success": True,
                        "liked": True,
                        "like_count": post.get("like_count", 0)
                    }
                return {"success": False, "message": "点赞失败"}
        except Exception as e:
            logger.error(f"切换帖子点赞状态失败: {e}")
            return {"success": False, "message": "服务器错误"}

    # 切换评论点赞状态（点赞/取消点赞）
    @staticmethod
    async def toggle_comment_like(user_id: int, comment_id: int) -> Dict:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        try:
            # 检查当前点赞状态
            is_liked = await db.query.is_comment_liked(user_id, comment_id)
            
            if is_liked:
                # 已点赞，取消点赞
                success = await db.query.remove_comment_like(user_id, comment_id)
                if success:
                    # 获取更新后的评论信息
                    comment = await db.query.get_comment_by_id(comment_id)
                    return {
                        "success": True,
                        "liked": False,
                        "like_count": comment.get("like_count", 0)
                    }
                return {"success": False, "message": "取消点赞失败"}
            else:
                # 未点赞，添加点赞
                success = await db.query.add_comment_like(user_id, comment_id)
                if success:
                    # 获取更新后的评论信息
                    comment = await db.query.get_comment_by_id(comment_id)
                    return {
                        "success": True,
                        "liked": True,
                        "like_count": comment.get("like_count", 0)
                    }
                return {"success": False, "message": "点赞失败"}
        except Exception as e:
            logger.error(f"切换评论点赞状态失败: {e}")
            return {"success": False, "message": "服务器错误"}

    # 格式化帖子数据(给本类使用)
    @staticmethod
    def _format_posts(posts: List[Dict]) -> List[Dict]:
        formatted_posts = []
        for post in posts:
            article = post.copy()
            
            # 添加summary字段
            if 'content' in article:
                article['summary'] = article['content'][:150] + '...' if len(article['content']) > 150 else article['content']
            else:
                article['summary'] = ''
            
            # 重命名username为author_name（模板需要）
            if 'username' in article:
                article['author_name'] = article['username']
            
            # 将datetime对象转换为字符串（避免模板转义错误）
            article = PostService._format_datetime_fields(article)
            
            formatted_posts.append(article)
        
        return formatted_posts

    # 生成分页数据(给本类使用)
    @staticmethod
    def _generate_pagination(page: int, total_pages: int, total_posts: int) -> Dict[str, Any]:
        has_prev = page > 1
        has_next = page < total_pages
        prev_num = page - 1 if has_prev else None
        next_num = page + 1 if has_next else None
        
        # 生成页码列表
        iter_pages = []
        if total_pages <= 1:
            iter_pages = []
        elif total_pages <= 5:
            iter_pages = list(range(1, total_pages + 1))
        else:
            # 显示当前页附近的页码
            start = max(1, page - 2)
            end = min(total_pages, page + 2)
            iter_pages = list(range(start, end + 1))
            
            # 添加省略号
            if start > 1:
                iter_pages = [1, '...'] + iter_pages
            if end < total_pages:
                iter_pages = iter_pages + ['...', total_pages]
        
        return {
            "pages": total_pages,
            "page": page,
            "has_prev": has_prev,
            "prev_num": prev_num,
            "has_next": has_next,
            "next_num": next_num,
            "iter_pages": iter_pages,
            "total": total_posts
        }

    # 创建帖子
    @staticmethod
    async def create_post(user_id: int, title: str, content: str, tags: List[int] = None, post_type: str = "original") -> Optional[Dict]:
        try:
            # 插入帖子基本信息
            from database.models import PostStatus
            post_sql = """
            INSERT INTO posts (user_id, title, content, status, is_passed)
            VALUES (%s, %s, %s, %s, %s)
            """
            post_id = await db.execute_in_transaction(
                post_sql, (user_id, title, content, PostStatus.NORMAL.value, True)
            )

            # 处理标签
            if tags and post_id:
                for tag_id in tags:
                    tag_sql = """
                    INSERT INTO post_tags (post_id, tag_id)
                    VALUES (%s, %s)
                    """
                    await db.execute(tag_sql, (post_id, tag_id))
            
            # 给予积分奖励
            await score_service.ScoreService.award_post_score(user_id, post_id, post_type)

            # 清除用户信息缓存，确保用户信息中的post_count及时更新
            from database.cache import cache_manager
            
            # 直接查询数据库获取用户名，避免使用缓存
            user = await db.fetchone("SELECT username FROM users WHERE id = %s", (user_id,))
            username = user.get('username') if user else None
            
            # 清除所有相关缓存
            await cache_manager.delete(f"user:{user_id}")
            if username:
                await cache_manager.delete(f"user:username:{username}")
            
            # 不立即重新获取用户信息，让测试可以检测到缓存被清除
            
            # 返回创建的帖子信息
            return await PostService.get_post_by_id(post_id)
        except Exception as e:
            logger.error(f"创建帖子失败: {e}")
            return None

    # 更新帖子
    @staticmethod
    async def update_post(post_id: int, title: str, content: str, tags: List[int] = None) -> Optional[Dict]:
        try:
            # 更新帖子基本信息
            update_sql = """
            UPDATE posts
            SET title = %s, content = %s, updated_at = NOW()
            WHERE id = %s
            """
            affected = await db.execute(update_sql, (title, content, post_id))

            if affected == 0:
                return None

            # 更新标签
            if tags is not None:
                # 删除旧标签关联
                await db.execute("DELETE FROM post_tags WHERE post_id = %s", (post_id,))
                # 添加新标签关联
                for tag_id in tags:
                    tag_sql = """
                    INSERT INTO post_tags (post_id, tag_id)
                    VALUES (%s, %s)
                    """
                    await db.execute(tag_sql, (post_id, tag_id))

            # 返回更新后的帖子信息
            return await PostService.get_post_by_id(post_id)
        except Exception as e:
            logger.error(f"更新帖子失败: {e}")
            return None

    # 根据ID获取帖子（用于编辑）
    @staticmethod
    async def get_post_for_edit(post_id: int) -> Optional[Dict]:
        post = await PostService.get_post_by_id(post_id)
        if not post:
            return None

        # 获取帖子的标签ID列表
        tags_sql = """
        SELECT tag_id
        FROM post_tags
        WHERE post_id = %s
        """
        tags = await db.fetchall(tags_sql, (post_id,))
        post['tag_ids'] = [tag['tag_id'] for tag in tags]

        return post

    # 删除帖子（软删除）
    @staticmethod
    async def delete_post(post_id: int, user_id: int) -> bool:
        try:
            # 检查权限
            check_sql = """
            SELECT id FROM posts WHERE id = %s AND user_id = %s
            """
            post = await db.fetchone(check_sql, (post_id, user_id))
            if not post:
                return False

            # 软删除帖子
            delete_sql = """
            UPDATE posts
            SET deleted_at = NOW(), status = 0
            WHERE id = %s AND user_id = %s
            """
            affected = await db.execute(delete_sql, (post_id, user_id))
            
            if affected > 0:
                # 扣除5积分
                from services.score_service import ScoreService, SCORE_SOURCE_TYPES, SCORE_RULES
                source_type = f"{SCORE_SOURCE_TYPES['POST']}_DELETE"
                await ScoreService.add_score(user_id, SCORE_RULES["POST_DELETE"], source_type, post_id)
                
                # 清除用户信息缓存，确保用户信息中的post_count及时更新
                from database.cache import cache_manager
                
                # 直接查询数据库获取用户名，避免使用缓存
                user = await db.fetchone("SELECT username FROM users WHERE id = %s", (user_id,))
                username = user.get('username') if user else None
                
                # 清除所有相关缓存
                await cache_manager.delete(f"user:{user_id}")
                if username:
                    await cache_manager.delete(f"user:username:{username}")
            
            return affected > 0
        except Exception as e:
            logger.error(f"删除帖子失败: {e}")
            return False
    
    # 获取帖子的评论列表
    @staticmethod
    async def get_post_comments(post_id: int, page: int = 1, page_size: int = 50) -> Dict[str, Any]:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        # 从数据库获取评论列表
        comments_data = await db.query.get_comments_by_post(post_id=post_id, page=page, page_size=page_size)
        
        # 格式化评论数据
        formatted_comments = PostService._format_comments(comments_data['comments'])
        
        return {
            'comments': formatted_comments,
            'total': comments_data['total'],
            'page': comments_data['page'],
            'page_size': comments_data['page_size']
        }
    
    # 发送评论通知（内部使用）
    @staticmethod
    async def _send_comment_notifications(sender_id: int, post_id: int, comment_id: int, parent_id: int = None) -> None:
        try:
            # 获取发送者的用户名
            sender = await db.query.user.get_user_by_id(sender_id)
            if not sender:
                return
            sender_username = sender['username']
            
            # 如果是回复评论
            if parent_id:
                # 获取被回复的评论信息
                parent_comment = await db.query.comment.get_comment_by_id(parent_id)
                if parent_comment and parent_comment['user_id'] != sender_id:  # 不要通知自己
                    # 构建通知内容
                    content = f"用户 {sender_username} 回复了你的评论"
                    # 创建通知
                    await NotificationService.create_notification(
                        user_id=parent_comment['user_id'],
                        sender_id=sender_id,
                        notification_type='comment_reply',
                        content=content,
                        related_id=comment_id,
                        related_type='comment'
                    )
            
            # 获取帖子的作者信息（无论是顶级评论还是回复，都需要通知帖子作者）
            post = await db.query.post.get_post_by_id(post_id)
            if post and post['user_id'] != sender_id:  # 不要通知自己
                # 构建通知内容
                content = f"用户 {sender_username} 评论了你的帖子"
                # 创建通知
                await NotificationService.create_notification(
                    user_id=post['user_id'],
                    sender_id=sender_id,
                    notification_type='post_comment',
                    content=content,
                    related_id=comment_id,
                    related_type='comment'
                )
        except Exception as e:
            logger.error(f"发送评论通知失败: {e}")
            return

    # 创建评论
    @staticmethod
    async def create_comment(user_id: int, post_id: int, content: str, parent_id: int = None) -> Optional[Dict]:
        try:
            # 确保数据库查询服务已初始化
            if db.query is None:
                await db.connect()
            
            # 通过db.query创建评论（包含事务处理）
            comment_id = await db.query.create_comment(user_id, post_id, content, parent_id)
            
            if comment_id:
                # 更新帖子的评论数
                update_sql = """
                UPDATE posts
                SET comment_count = comment_count + 1, updated_at = NOW()
                WHERE id = %s
                """
                await db.execute(update_sql, (post_id,))
                
                # 异步处理积分奖励
                import asyncio
                asyncio.create_task(score_service.ScoreService.award_comment_score(user_id, comment_id, post_id))
                asyncio.create_task(score_service.ScoreService.award_post_commented_score(post_id, user_id))
                
                # 异步创建通知
                asyncio.create_task(PostService._send_comment_notifications(user_id, post_id, comment_id, parent_id))
                
                # 清除用户信息缓存，确保用户信息中的comment_count及时更新
                from database.cache import cache_manager
                
                # 直接查询数据库获取用户名，避免使用缓存
                user = await db.fetchone("SELECT username FROM users WHERE id = %s", (user_id,))
                username = user.get('username') if user else None
                
                # 清除所有相关缓存
                await cache_manager.delete(f"user:{user_id}")
                if username:
                    await cache_manager.delete(f"user:username:{username}")
                
                # 返回创建的评论信息
                return await PostService.get_comment_by_id(comment_id)
            return None
        except Exception as e:
            logger.error(f"创建评论失败: {e}")
            return None
    
    # 根据ID获取评论
    @staticmethod
    async def get_comment_by_id(comment_id: int) -> Optional[Dict]:
        # 确保数据库查询服务已初始化
        await PostService._ensure_db_connected()
        
        comment = await db.query.get_comment_by_id(comment_id)
        if comment:
            return PostService._format_comments([comment])[0]
        return None
    
    # 格式化评论数据
    @staticmethod
    def _format_comments(comments: List[Dict]) -> List[Dict]:
        formatted_comments = []
        for comment in comments:
            formatted_comment = comment.copy()
            
            # 将datetime对象转换为字符串
            formatted_comment = PostService._format_datetime_fields(formatted_comment)
            
            # 处理子评论
            if 'replies' in formatted_comment:
                formatted_comment['replies'] = PostService._format_comments(formatted_comment['replies'])
            
            formatted_comments.append(formatted_comment)
        
        return formatted_comments
    
    # 更新评论
    @staticmethod
    async def update_comment(comment_id: int, content: str, user_id: int) -> Optional[Dict]:
        try:
            # 确保数据库查询服务已初始化
            if db.query is None:
                await db.connect()
            
            # 检查评论是否存在且属于当前用户
            comment = await PostService.get_comment_by_id(comment_id)
            if not comment or comment['user_id'] != user_id:
                return None
            
            # 更新评论内容
            update_sql = """
            UPDATE comments
            SET content = %s, updated_at = NOW()
            WHERE id = %s AND user_id = %s
            """
            affected = await db.execute(update_sql, (content, comment_id, user_id))
            
            if affected > 0:
                # 返回更新后的评论信息
                return await PostService.get_comment_by_id(comment_id)
            return None
        except Exception as e:
            logger.error(f"更新评论失败: {e}")
            return None
    
    # 删除评论（软删除）
    @staticmethod
    async def delete_comment(comment_id: int, user_id: int) -> bool:
        try:
            # 确保数据库查询服务已初始化
            if db.query is None:
                await db.connect()
            
            # 检查评论是否存在且属于当前用户
            comment = await PostService.get_comment_by_id(comment_id)
            if not comment or comment['user_id'] != user_id:
                return False
            
            # 软删除评论
            delete_sql = """
            UPDATE comments
            SET deleted_at = NOW(), status = 2
            WHERE id = %s AND user_id = %s
            """
            affected = await db.execute(delete_sql, (comment_id, user_id))
            
            # 更新帖子的评论数
            if affected > 0:
                update_sql = """
                UPDATE posts
                SET comment_count = GREATEST(comment_count - 1, 0), updated_at = NOW()
                WHERE id = %s
                """
                await db.execute(update_sql, (comment['post_id'],))
                
                # 清除用户信息缓存，确保用户信息中的comment_count及时更新
                from database.cache import cache_manager
                
                # 直接查询数据库获取用户名，避免使用缓存
                user = await db.fetchone("SELECT username FROM users WHERE id = %s", (user_id,))
                username = user.get('username') if user else None
                
                # 清除所有相关缓存
                await cache_manager.delete(f"user:{user_id}")
                if username:
                    await cache_manager.delete(f"user:username:{username}")
            
            return affected > 0
        except Exception as e:
            logger.error(f"删除评论失败: {e}")
            return False