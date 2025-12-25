import tornado.ioloop
import tornado.web
import asyncio
import os
from urls import URLPatterns
from config import APP_Config
from database import init_database, close_database, test_database, db
# 导入定时任务调度器
from database.schedule import scheduler, setup_default_tasks
# 配置日志系统
import logging.handlers

# 创建logs目录
if not os.path.exists('logs'):
    os.makedirs('logs')

# 配置根日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# 配置滚动文件日志处理器
file_handler = logging.handlers.RotatingFileHandler(
    'logs/app.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5,
    encoding='utf-8'
)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)-30s - %(levelname)-8s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
))

# 为关键模块配置独立日志
app_logger = logging.getLogger('tornado_bbs.app')
db_logger = logging.getLogger('tornado_bbs.database')
web_logger = logging.getLogger('tornado_bbs.web')

# 配置数据库模块的日志级别
db_logger.setLevel(logging.INFO)

# 将文件处理器添加到根日志
logging.getLogger('').addHandler(file_handler)

# 配置控制台日志格式
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)-20s - %(levelname)-8s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
))
logging.getLogger('').addHandler(console_handler)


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
        app.listen(8888, "localhost")
        
        # 初始化并启动定时任务调度器-redis获取数据库mysql
        if await scheduler.init():
            setup_default_tasks()
            # 在后台运行定时任务
            asyncio.create_task(scheduler.run())
        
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
        print(f"服务器运行在: http://localhost:8888")

        app_logger.info(f"服务器运行在: http://localhost:8888")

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