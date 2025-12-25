import asyncio
import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta
from database import db
from database.cache import cache_manager
from services.score_service import ScoreService

# 创建日志记录器
logger = logging.getLogger(__name__)

# 定时任务调度器
class Scheduler:
    def __init__(self):
        self.tasks: List[Dict[str, Any]] = []
        self.running = False

    # 初始化调度器
    async def init(self):
        try:
            # 初始化数据库连接
            if db.query is None:
                await db.connect()
            
            # 初始化Redis缓存
            await cache_manager.init_pool()
            
            logger.info("✅ 定时任务调度器初始化完成")
            return True
        except Exception as e:
            logger.error(f"❌ 定时任务调度器初始化失败: {e}")
            return False

    # 添加定时任务
    def add_task(self, name: str, func, interval_seconds: int, args: tuple = None, kwargs: dict = None):
        self.tasks.append({
            "name": name,
            "func": func,
            "interval_seconds": interval_seconds,
            "args": args or (),
            "kwargs": kwargs or {},
            "last_run_time": datetime.now() - timedelta(seconds=interval_seconds)  # 立即执行一次
        })
        logger.info(f"✅ 已添加定时任务: {name} (间隔{interval_seconds}秒)")

    # 运行调度器
    async def run(self):
        self.running = True
        logger.info("🚀 定时任务调度器已启动")
        
        while self.running:
            current_time = datetime.now()
            
            # 检查并执行需要运行的任务
            for task in self.tasks:
                if (current_time - task["last_run_time"]).total_seconds() >= task["interval_seconds"]:
                    try:
                        logger.info(f"⏳ 开始执行定时任务: {task['name']}")
                        
                        # 执行任务
                        if asyncio.iscoroutinefunction(task["func"]):
                            await task["func"](*task["args"], **task["kwargs"])
                        else:
                            task["func"](*task["args"], **task["kwargs"])
                        
                        task["last_run_time"] = current_time
                        logger.info(f"✅ 定时任务执行完成: {task['name']}")
                    except Exception as e:
                        logger.error(f"❌ 定时任务执行失败: {task['name']}, 错误: {e}")
            
            # 休眠一段时间后再次检查
            await asyncio.sleep(1)

    # 停止调度器
    def stop(self):
        self.running = False
        logger.info("🛑 定时任务调度器已停止")

# 创建全局调度器实例
scheduler = Scheduler()

# 定义默认任务
def setup_default_tasks():
    # 添加排行榜更新任务
    scheduler.add_task(
        name="update_user_rankings",
        func=ScoreService.batch_update_rankings,
        interval_seconds=300  # 5分钟 = 300秒
    )

# 主函数
async def main():
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 初始化调度器
    if not await scheduler.init():
        logger.error("❌ 调度器初始化失败，无法启动")
        return False
    
    # 设置默认任务
    setup_default_tasks()
    
    try:
        # 运行调度器
        await scheduler.run()
    except KeyboardInterrupt:
        logger.info("⏹️  收到停止信号，正在关闭调度器...")
        scheduler.stop()
        await asyncio.sleep(1)  # 给任务一些时间来完成
    finally:
        logger.info("✅ 调度器已完全关闭")

if __name__ == "__main__":
    asyncio.run(main())
