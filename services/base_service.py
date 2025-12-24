from typing import Dict, List, Any, Optional
from database import db
import logging

# 创建日志记录器
logger = logging.getLogger(__name__)

class ServiceBase:
    """
    服务基类，包含所有服务共享的通用功能
    """
    
    @staticmethod
    async def _ensure_db_connected() -> None:
        """
        确保数据库连接已建立
        """
        if db.query is None:
            await db.connect()
    
    @staticmethod
    def _format_datetime_fields(data: Dict[str, Any], datetime_fields: List[str] = None, format: str = '%Y-%m-%d %H:%M:%S') -> Dict[str, Any]:
        """
        将datetime对象转换为字符串
        :param data: 要处理的数据
        :param datetime_fields: 需要转换的字段列表
        :param format: 日期时间格式字符串
        :return: 处理后的数据
        """
        if datetime_fields is None:
            datetime_fields = ['created_at', 'updated_at', 'deleted_at', 'last_login_time']
        
        result = data.copy()
        for field in datetime_fields:
            if field in result and result[field]:
                result[field] = result[field].strftime(format)
        
        return result
    
    @staticmethod
    def _generate_pagination(page: int, total_pages: int, total_items: int) -> Dict[str, Any]:
        """
        生成分页数据
        :param page: 当前页码
        :param total_pages: 总页数
        :param total_items: 总条数
        :return: 分页数据
        """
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
            "total": total_items
        }
    
    @staticmethod
    def _calculate_level(score: int, base: int = 100, min_level: int = 1) -> int:
        """
        计算用户等级
        :param score: 用户积分
        :param base: 每升一级所需积分
        :param min_level: 最低等级
        :return: 用户等级
        """
        level = score // base
        return max(level, min_level)
    
    @staticmethod
    async def _execute_with_logging(func, operation_name=None, *args, **kwargs):
        """
        执行函数并记录日志
        :param func: 要执行的函数
        :param operation_name: 操作名称（用于日志记录）
        :param args: 位置参数
        :param kwargs: 关键字参数
        :return: 函数执行结果
        """
        # 提取default_return参数，不传递给被调用的函数
        default_return = kwargs.pop('default_return', None)
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            func_name = getattr(func, '__name__', 'anonymous function')
            if operation_name:
                logger.error(f"执行{operation_name}失败: {e}")
            else:
                logger.error(f"执行函数{func_name}失败: {e}")
            return default_return