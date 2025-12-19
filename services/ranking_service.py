from typing import Dict, List, Any
import datetime
from database import db

# 排行榜服务类
class RankingService:

    # 获取热门帖子排行榜
    @staticmethod
    async def get_hot_articles(limit: int = 10) -> List[Dict[str, Any]]:
        # 从数据库获取热门帖子
        hot_posts = await db.query.get_hot_posts(days=7, limit=limit)
        result = []
        
        for post in hot_posts:
            result.append({
                "id": post["id"],
                "title": post["title"],
                "author": post["username"],
                "views": post["view_count"],
                "comments": post["comment_count"],
                "likes": post["like_count"],
                "created_at": post["created_at"].strftime("%Y-%m-%d"),
                "hot_score": post["hot_score"]
            })
        
        return result

    # 获取热门标签排行榜
    @staticmethod
    async def get_hot_tags(limit: int = 10) -> List[Dict[str, Any]]:
        # 从数据库获取所有标签并排序
        all_tags = await db.query.get_all_tags()
        # 按帖子数量排序，取前limit个
        sorted_tags = sorted(all_tags, key=lambda x: x.get("post_count", 0), reverse=True)[:limit]
        
        result = []
        for tag in sorted_tags:
            result.append({
                "id": tag["id"],
                "name": tag["name"],
                "count": tag["post_count"]
            })
        
        return result

    # 获取活跃用户排行榜
    @staticmethod
    async def get_active_users(limit: int = 10) -> List[Dict[str, Any]]:
        # 活跃用户：目前使用用户积分排行榜代替
        # TODO: 实现基于登录时间的活跃用户查询
        user_ranking = await db.query.get_user_ranking(limit=limit)
        result = []
        
        for user in user_ranking:
            # 计算在线状态（假设最近15分钟内登录为在线）
            last_login = user.get("last_login_time")
            online = False
            if last_login:
                now = datetime.datetime.now()
                # 确保last_login是datetime对象
                if isinstance(last_login, str):
                    last_login = datetime.datetime.strptime(last_login, "%Y-%m-%d %H:%M:%S")
                time_diff = now - last_login
                online = time_diff.total_seconds() < 15 * 60  # 15分钟内登录视为在线
            
            result.append({
                "username": user["username"],
                "nickname": user.get("nickname", user["username"]),
                "score": user["score"],
                "online": online,
                "last_login": last_login.strftime("%Y-%m-%d %H:%M") if last_login else "从未登录"
            })
        
        return result

    # 获取热门作者排行榜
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
                "ranking": user["ranking"]
            })
        
        return result

    # 获取站点统计信息
    @staticmethod
    async def get_site_stats() -> Dict[str, Any]:
        # 从数据库获取统计信息
        stats = await db.query.get_statistics()
        
        # 处理统计数据
        user_stats = stats.get("users", {})
        post_stats = stats.get("posts", {})
        comment_stats = stats.get("comments", {})
        tag_stats = stats.get("tags", {})
        
        return {
            "total_articles": post_stats.get("total_posts", 0),
            "total_users": user_stats.get("total_users", 0),
            "total_views": post_stats.get("total_views", 0),
            "total_comments": comment_stats.get("total_comments", 0),
            "total_tags": tag_stats.get("total_tags", 0),
            "active_users": user_stats.get("active_users", 0),
            "today_articles": 0,  # 今日新增文章数，后续可从数据库查询
            "today_comments": 0   # 今日评论数，后续可从数据库查询
        }

    # 获取完整的排行榜数据
    @staticmethod
    async def get_ranking_data() -> Dict[str, Any]:
        # 获取当前时间
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        
        # 调用各方法获取排行榜数据
        hot_articles = await RankingService.get_hot_articles()
        hot_authors = await RankingService.get_hot_authors()
        hot_tags = await RankingService.get_hot_tags()
        active_users = await RankingService.get_active_users()
        stats = await RankingService.get_site_stats()

        # 组合所有数据
        return {
            "hot_articles": hot_articles,
            "hot_authors": hot_authors,
            "hot_tags": hot_tags,
            "active_users": active_users,
            "stats": stats,
            "current_time": current_time
        }
