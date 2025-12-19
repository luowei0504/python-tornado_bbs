from database import db
from typing import Dict, List, Any, Optional

class PostService:
    """帖子服务类，处理与帖子相关的业务逻辑"""
    
    @staticmethod
    async def get_posts_with_pagination(page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """获取带分页的帖子列表"""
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
    
    @staticmethod
    async def get_hot_posts(days: int = 7, limit: int = 5) -> List[Dict]:
        """获取热门帖子"""
        hot_posts = await db.query.get_hot_posts(days=days, limit=limit)
        return PostService._format_posts(hot_posts)
    
    @staticmethod
    async def get_site_statistics() -> Dict[str, int]:
        """获取站点统计信息"""
        stats_data = await db.query.get_statistics()
        return {
            "total_posts": stats_data.get('posts', {}).get('total_posts', 0),
            "total_users": stats_data.get('users', {}).get('total_users', 0),
            "total_comments": stats_data.get('comments', {}).get('total_comments', 0)
        }
    
    @staticmethod
    async def get_hot_tags(limit: int = 10) -> List[Dict]:
        """获取热门标签"""
        tags = await db.query.get_all_tags()
        return tags[:limit]  # 取前N个热门标签
    
    @staticmethod
    async def get_posts_by_tag(tag_id: int, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """根据标签获取帖子列表"""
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
    
    @staticmethod
    async def get_tag_by_id(tag_id: int) -> Optional[Dict]:
        """根据ID获取标签信息"""
        # 从数据库获取所有标签
        tags = await db.query.get_all_tags()
        # 查找指定ID的标签
        for tag in tags:
            if tag['id'] == tag_id:
                return tag
        return None
    
    @staticmethod
    async def get_post_by_id(post_id: int) -> Optional[Dict]:
        """根据ID获取单个帖子"""
        post = await db.query.get_post_by_id(post_id)
        if post:
            return PostService._format_posts([post])[0]  # 使用现有的格式化方法
        return None
    
    @staticmethod
    def _format_posts(posts: List[Dict]) -> List[Dict]:
        """格式化帖子数据"""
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
    
    @staticmethod
    def _generate_pagination(page: int, total_pages: int, total_posts: int) -> Dict[str, Any]:
        """生成分页数据"""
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

# 创建帖子服务实例
post_service = PostService()
