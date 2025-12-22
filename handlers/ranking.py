from handlers.base import BaseHandler
from services.ranking_service import RankingService
from services.score_service import ScoreService
import datetime

# 排行榜
class RankHandler(BaseHandler):
    async def get(self):
        # 获取搜索关键词
        search_keyword = self.get_query_argument("search", default="")
        
        # 获取排行榜数据
        limit = 100
        rankings = await ScoreService.get_user_rankings(limit=limit, search_username=search_keyword)
        
        # 获取当前用户排名（如果已登录）
        current_user_ranking = None
        if self.current_user:
            current_user_ranking = await ScoreService.get_user_ranking_position(self.current_user)
        
        # 获取热门作者列表
        hot_authors = await RankingService.get_hot_authors(limit=20)  # 显示前20名作者
        
        # 获取当前时间
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 渲染新的排行榜页面
        self.render(
            "rank/ranking.html",
            hot_authors=hot_authors,
            current_user_ranking=current_user_ranking,
            current_time=current_time,
            search_keyword=search_keyword
        )


# 积分规则
class ScoreRulesHandler(BaseHandler):
    async def get(self):
        current_user = self.current_user
        
        # 渲染积分规则页面
        await self.render(
            "score/score_rules.html",
            current_user=current_user
        )
