# handlers/rank.py
from handlers.base import BaseHandler
import datetime

class RankHandler(BaseHandler):
    async def get(self):
        # 获取当前时间
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        
        # 模拟排行榜数据 - 实际应从数据库获取
        rank_data = {
            # 热门文章排行榜（按浏览量）
            "hot_articles": [
                # ... 数据保持不变 ...
            ],
            
            # 热门作者排行榜（按文章数）
            "hot_authors": [
                # ... 数据保持不变 ...
            ],
            
            # 热门标签排行榜
            "hot_tags": [
                # ... 数据保持不变 ...
            ],
            
            # 活跃用户排行榜（按最近登录）
            "active_users": [
                # ... 数据保持不变 ...
            ],
            
            # 统计信息
            "stats": {
                "total_articles": 12345,
                "total_users": 5678,
                "total_views": 12345678,
                "total_comments": 78901,
                "today_articles": 23,
                "today_comments": 156
            },
            
            # 添加当前时间
            "current_time": current_time
        }
        
        # 渲染模板
        self.render("ranking.html", **rank_data)