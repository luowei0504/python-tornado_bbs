# handlers/rank.py
from handlers.base import BaseHandler
from services.ranking_service import RankingService

# 排行榜
class RankHandler(BaseHandler):
    async def get(self):
        # 调用服务层获取排行榜数据
        rank_data = await RankingService.get_ranking_data()
        
        # 渲染模板
        self.render("rank/ranking.html", **rank_data)
