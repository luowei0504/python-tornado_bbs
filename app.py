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
                         apply_Status: bool = False):
    try:
        # 初始化数据库（包括连接、创建表、初始化数据）
        if not no_init_db:
            app_logger.info("正在初始化数据库...")
            await init_database()
            app_logger.info("✅ 数据库初始化完成")
        else:
            app_logger.info("跳过数据库初始化，直接连接...")
            await db.connect()

        # 检查数据库迁移状态
        if apply_Status:
            # 检查数据库迁移状态
            app_logger.info("正在检查数据库迁移状态...")
            from database import database_migration_status
            #不指定版本号，检查所有迁移
            await database_migration_status()

        # 如果指定的版本比当前版本新，则执行迁移；如果旧，则执行回滚
        target_version = "003_add_user_bio_column"
        
        # 应用数据库迁移或回滚
        if apply_migration:
            from database import database_migrate, database_rollback
            from database.migration import DatabaseMigration
            
            # 获取当前已应用的迁移版本
            migration = DatabaseMigration(db)
            applied_versions = await migration.migration_manager.get_applied_versions()
            current_version = applied_versions[-1] if applied_versions else None
            
            if target_version:
                # 如果指定了目标版本
                app_logger.info(f"正在执行数据库迁移/回滚，目标版本: {target_version}")
                
                if not current_version:
                    # 没有当前版本，直接迁移到目标版本
                    success = await database_migrate(target_version)
                elif target_version > current_version:
                    # 目标版本比当前版本新，执行迁移
                    app_logger.info(f"当前版本: {current_version}，执行迁移到 {target_version}")
                    success = await database_migrate(target_version)
                elif target_version < current_version:
                    # 目标版本比当前版本旧，执行回滚
                    app_logger.info(f"当前版本: {current_version}，执行回滚到 {target_version}")
                    success = await database_rollback(target_version=target_version)
                else:
                    # 目标版本与当前版本相同，无需操作
                    app_logger.info(f"当前版本: {current_version}，已达到目标版本 {target_version}")
                    success = True
            else:
                # 没有指定目标版本，只执行迁移
                app_logger.info("正在应用数据库迁移...")
                success = await database_migrate()
            
            if success:
                app_logger.info("✅ 数据库迁移/回滚操作成功")
            else:
                app_logger.error("❌ 数据库迁移/回滚操作失败")
            
            # 如果只是执行数据库迁移或回滚操作，完成后直接返回
            # 不执行后续的服务器启动和测试数据库操作
            return

        # 测试数据库连接和功能
        app_logger.info("正在测试数据库...")
        await test_database()
        
        # 创建应用
        app = make_app()
        app.listen(8889, "localhost")
        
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
        # 修正服务器地址输出
        print(f"服务器运行在: http://localhost:8889")
        app_logger.info(f"服务器运行在: http://localhost:8889")

        # 保持事件循环运行
        try:
            # 使用传统的Tornado IOLoop启动方式
            app_logger.info("正在启动IOLoop...")
            tornado.ioloop.IOLoop.current().start()
        except KeyboardInterrupt:
            app_logger.info("接收到中断信号，正在关闭服务器...")
            # 停止定时任务调度器
            scheduler.stop()
            # 停止IOLoop
            tornado.ioloop.IOLoop.current().stop()
        except Exception as e:
            app_logger.error(f"服务器运行时发生错误: {e}")
            raise
        
    except Exception as e:
        app_logger.error(f"应用初始化失败: {e}")
        raise


# 启动服务器的函数（单独的，不包含关闭逻辑）
async def start_server():
    # 暂时跳过所有数据库操作，只测试服务器启动
    app_logger.info("正在创建应用...")
    app = make_app()
    app.listen(8889, "localhost")
    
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
    
    print(f"服务器运行在: http://localhost:8889")
    app_logger.info(f"服务器运行在: http://localhost:8889")
    
    # 启动IOLoop
    try:
        app_logger.info("正在启动IOLoop...")
        tornado.ioloop.IOLoop.current().start()
    except KeyboardInterrupt:
        app_logger.info("接收到中断信号，正在关闭服务器...")
        tornado.ioloop.IOLoop.current().stop()

if __name__ == "__main__":
    # 直接使用Tornado的IOLoop来启动应用
    # 创建应用
    app_logger.info("正在创建应用...")
    app = make_app()
    app.listen(8889, "localhost")
    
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
    
    print(f"服务器运行在: http://localhost:8889")
    app_logger.info(f"服务器运行在: http://localhost:8889")
    
    try:
        app_logger.info("正在启动IOLoop...")
        # 直接启动Tornado的IOLoop
        tornado.ioloop.IOLoop.current().start()
    except KeyboardInterrupt:
        app_logger.info("接收到中断信号，正在关闭服务器...")
        tornado.ioloop.IOLoop.current().stop()
