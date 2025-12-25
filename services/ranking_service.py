from typing import Dict, List, Any
import datetime
from database import db
from services.base_service import ServiceBase

# 排行榜服务类
class RankingService(ServiceBase):


    # 获取热门作者排行榜（基于用户积分）
    @staticmethod
    async def get_hot_authors(limit: int = 10) -> List[Dict[str, Any]]:
        # 从数据库获取用户积分排行榜（作为热门作者）
        user_ranking = await db.query.get_user_ranking(limit=limit)
        result = []
        for user in user_ranking:
            result.append({
                "username": user["username"],
                "nickname": user.get("nickname", user["username"]),
                "score": user["score"],
                "article_count": user.get("article_count", 0),
                "total_views": user.get("total_views", 0),
                "total_likes": user.get("total_likes", 0),
                "ranking": user["ranking"],
                "avatar": user.get("avatar")
            })

        return result

