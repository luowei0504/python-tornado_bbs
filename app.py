import tornado.ioloop
import tornado.web
import asyncio
from urls import URLPatterns
from config import APP_Config
from database import init_database,test_database,db
from database.schedule import scheduler, setup_default_tasks
from utils.logging import configure_logging, get_server_logger

# 配置日志系统
configure_logging()

# 获取服务器日志器
app_logger = get_server_logger()


# 应用工厂函数(定义路由、设置、数据库连接池等)
def make_app():
    return tornado.web.Application(
        handlers=URLPatterns.urlpatterns,
        **APP_Config.settings
    )

# 应用初始化函数(包括数据库初始化、应用创建、路由打印、IOLoop启动等)
async def initialize_app(no_init_db: bool = False, apply_migration: bool = False,
                         apply_Status: bool = False,apply_rollback: bool = False):
    try:
        # 初始化数据库（包括连接、创建表、初始化数据）
        if not no_init_db:
            app_logger.info("正在初始化数据库...")
            await init_database()
            app_logger.info("✅ 数据库初始化完成")
        else:
            app_logger.info("跳过数据库初始化，直接连接...")
            await db.connect()
        # 应用数据库迁移
        if apply_migration:
            # 应用数据库迁移
            app_logger.info("正在应用数据库迁移...")
            from database import database_migrate
            success = await database_migrate('003_add_user_bio_column')
            if success:
                app_logger.info("✅ 数据库迁移应用成功")
            else:
                app_logger.error("❌ 数据库迁移应用失败")
        # 检查数据库迁移状态
        if apply_Status:
            # 检查数据库迁移状态
            app_logger.info("正在检查数据库迁移状态...")
            from database import database_migration_status
            await database_migration_status()
        # 回滚数据库迁移
        if apply_rollback:

            # 回滚数据库迁移
            app_logger.info("正在回滚数据库迁移...")
            from database import database_rollback
            success = await database_rollback()
            if success:
                app_logger.info("✅ 数据库迁移回滚成功")
            else:
                app_logger.error("❌ 数据库迁移回滚失败")
        # 测试数据库连接和功能
        app_logger.info("正在测试数据库...")
        await test_database()
        
        # 创建应用
        app = make_app()
        app.listen(8000, "localhost")
        
        # 初始化并启动定时任务调度器-redis获取数据库mysql
        if await scheduler.init():
            setup_default_tasks()
            # 在后台运行定时任务
            await asyncio.create_task(scheduler.run())
        
        # 打印所有命名路由
        print("=== 应用路由列表 ===")
        for handler in URLPatterns.urlpatterns:
            if hasattr(handler, 'name'):
                print(f"URLSpec: 名称={handler.name}, 正则={handler.regex.pattern}, 处理器={handler.handler_class}")
            # 对于元组格式的路由
            elif isinstance(handler, tuple):
                print(f"路径={handler[0]}, 处理器={handler[1]}")
            else:
                print(f"其他类型: {handler}")
        print(f"服务器运行在: http://localhost:8000")

        app_logger.info(f"服务器运行在: http://localhost:8000")

        # 保持事件循环运行
        try:
            # 使用asyncio.Future来保持服务器运行 5.0+开始和asyncio库进行联合
            #不使用tornado.ioloop.IOLoop.current().start()是因为它会阻塞事件循环，导致定时任务无法运行
            await asyncio.Future()
        except KeyboardInterrupt:
            app_logger.info("接收到中断信号，正在关闭服务器...")
            # 停止定时任务调度器
            scheduler.stop()
        except Exception as e:
            app_logger.error(f"服务器运行时发生错误: {e}")
            raise
        
    except Exception as e:
        app_logger.error(f"应用初始化失败: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(initialize_app(no_init_db=True, apply_migration=False,
                               apply_Status=False, apply_rollback=False))