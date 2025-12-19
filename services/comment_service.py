from database import db
from typing import Dict, List, Any

class CommentService:
    """评论服务类，处理与评论相关的业务逻辑"""
    
    @staticmethod
    async def get_comments_by_post_id(post_id: int, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        """根据帖子ID获取评论列表"""
        comments_data = await db.query.get_comments_by_post(post_id, page=page, page_size=page_size)
        comments = comments_data.get('comments', [])
        total_comments = comments_data.get('total', 0)
        total_pages = comments_data.get('total_pages', 1)
        
        # 格式化评论数据
        formatted_comments = CommentService._format_comments(comments)
        
        # 生成分页数据
        pagination = CommentService._generate_pagination(page, total_pages, total_comments)
        
        return {
            'comments': formatted_comments,
            'pagination': pagination
        }
    
    @staticmethod
    async def create_comment(post_id: int, user_id: int, content: str) -> Dict[str, Any]:
        """创建新评论"""
        comment = await db.query.create_comment(post_id, user_id, content)
        if comment:
            return CommentService._format_comment(comment)
        return None
    
    @staticmethod
    def _format_comments(comments: List[Dict]) -> List[Dict]:
        """格式化评论列表"""
        return [CommentService._format_comment(comment) for comment in comments]
    
    @staticmethod
    def _format_comment(comment: Dict) -> Dict:
        """格式化单条评论"""
        formatted = comment.copy()
        
        # 将datetime对象转换为字符串
        if 'created_at' in formatted and formatted['created_at']:
            formatted['created_at'] = formatted['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        if 'updated_at' in formatted and formatted['updated_at']:
            formatted['updated_at'] = formatted['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
        
        return formatted
    
    @staticmethod
    def _generate_pagination(page: int, total_pages: int, total_comments: int) -> Dict[str, Any]:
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
            "total": total_comments
        }

# 创建评论服务实例
comment_service = CommentService()