from database import db
import logging
from typing import Dict, List, Any, Optional

# 创建日志记录器
logger = logging.getLogger(__name__)

# 帖子服务类
class PostService:

    # 首页帖子列表
    @staticmethod
    async def get_posts_with_pagination(page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        # 确保数据库查询服务已初始化
        if db.query is None:
            await db.connect()
        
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

    # 首页热门帖子列表
    @staticmethod
    async def get_hot_posts(days: int = 7, limit: int = 5) -> List[Dict]:
        """获取热门帖子"""

        # 确保数据库查询服务已初始化
        if db.query is None:
            await db.connect()
        
        hot_posts = await db.query.get_hot_posts(days=days, limit=limit)
        return PostService._format_posts(hot_posts)

    # 帖子总数统计信息
    @staticmethod
    async def get_site_statistics() -> Dict[str, int]:
        # 确保数据库查询服务已初始化
        if db.query is None:
            await db.connect()
        
        stats_data = await db.query.get_statistics()
        return {
            # 帖子总数
            "total_posts": stats_data.get('posts', {}).get('total_posts', 0),

        }

    # 热门标签列表
    @staticmethod
    async def get_hot_tags(limit: int = 10) -> List[Dict]:
        # 确保数据库查询服务已初始化
        if db.query is None:
            await db.connect()
        
        tags = await db.query.get_all_tags()
        return tags[:limit]  # 取前10个热门标签

    # 根据标签获取帖子列表
    @staticmethod
    async def get_posts_by_tag(tag_id: int, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        # 确保数据库查询服务已初始化
        if db.query is None:
            await db.connect()
        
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
        if db.query is None:
            await db.connect()
        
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
        if db.query is None:
            await db.connect()
        
        post = await db.query.get_post_by_id(post_id)
        if post:
            return PostService._format_posts([post])[0]  # 使用现有的格式化方法
        return None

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
            if 'created_at' in article and article['created_at']:
                article['created_at'] = article['created_at'].strftime('%Y-%m-%d %H:%M:%S')
            if 'updated_at' in article and article['updated_at']:
                article['updated_at'] = article['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
            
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
    async def create_post(user_id: int, title: str, content: str, tags: List[int] = None) -> Optional[Dict]:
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
            return affected > 0
        except Exception as e:
            logger.error(f"删除帖子失败: {e}")
            return False