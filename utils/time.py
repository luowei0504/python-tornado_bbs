import datetime
from typing import Union

def format_time_diff(time_obj: Union[datetime.datetime, str]) -> str:
    """将时间对象格式化为友好的时间差字符串
    
    Args:
        time_obj: 时间对象或时间字符串
    
    Returns:
        格式化后的时间差字符串，如：3分钟前、2小时前、1天前等
    """
    if isinstance(time_obj, str):
        # 如果是字符串，尝试解析为时间对象
        try:
            time_obj = datetime.datetime.strptime(time_obj, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return time_obj
    
    now = datetime.datetime.now()
    diff = now - time_obj
    
    seconds = int(diff.total_seconds())
    if seconds < 60:
        return f"{seconds}秒前"
    
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes}分钟前"
    
    hours = minutes // 60
    if hours < 24:
        return f"{hours}小时前"
    
    days = hours // 24
    if days < 30:
        return f"{days}天前"
    
    months = days // 30
    if months < 12:
        return f"{months}个月前"
    
    years = months // 12
    return f"{years}年前"
