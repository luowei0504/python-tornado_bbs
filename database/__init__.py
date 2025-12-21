import aiomysql
import logging
import contextlib
import asyncio
from typing import Dict, List, Optional, Tuple
from config import MYSQL_Config
from .queries import DatabaseQuery
from .deletion import DatabaseSoftDelete
from .create import DatabaseCreate
from .delete import DatabaseDelete
from .update import DatabaseUpdate
from .migration import DatabaseMigration, migrate_database, rollback_database, show_migration_status
from .maintenance import DatabaseMaintenance

# 创建日志记录器
logger = logging.getLogger('tornado_bbs.database.core')

# 数据库连接管理器-只包含核心功能：连接、关闭、事务管理、SQL执行
class Database:
    _instance = None
    # 单例模式
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.pool = None
            cls._instance.query = None
            cls._instance.deletion = None
            cls._instance.create = None
            cls._instance.delete = None
            cls._instance.update = None
            cls._instance.migration = None
            cls._instance.maintenance = None
        return cls._instance

    #连接到MySQL数据库
    async def connect(self):
        try:
            # 获取数据库配置
            temp_config = MYSQL_Config.config.copy()
            db_name = temp_config['db']

            # 先尝试直接连接到指定数据库
            try:
                self.pool = await aiomysql.create_pool(**temp_config)
                logger.info(f"✅ 数据库已存在，成功连接到: {temp_config['host']}:{temp_config['port']}/{db_name}")

            except aiomysql.OperationalError as e:
                # 如果数据库不存在，创建数据库
                if "Unknown database" in str(e):
                    logger.info(f"数据库 {db_name} 不存在，开始创建...")

                    # 移除数据库名，创建临时连接池
                    temp_config_no_db = temp_config.copy()
                    temp_config_no_db.pop('db')

                    temp_pool = await aiomysql.create_pool(**temp_config_no_db)

                    # 创建数据库
                    async with temp_pool.acquire() as conn:
                        async with conn.cursor() as cursor:
                            await cursor.execute(f"CREATE DATABASE `{db_name}` DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_unicode_ci;")
                            logger.info(f"✅ 数据库 {db_name} 创建成功")

                    # 关闭临时连接池
                    temp_pool.close()
                    await temp_pool.wait_closed()

                    # 重新创建正式连接池
                    self.pool = await aiomysql.create_pool(**temp_config)
                    logger.info(f"✅ 成功连接到新创建的数据库: {temp_config['host']}:{temp_config['port']}/{db_name}")
                else:
                    # 其他连接错误，直接抛出
                    raise e

            # 初始化工具类
            from .queries import DatabaseQuery
            from .deletion import DatabaseSoftDelete
            from .create import DatabaseCreate
            from .delete import DatabaseDelete
            from .update import DatabaseUpdate
            from .migration import DatabaseMigration
            from .maintenance import DatabaseMaintenance
            # 查询类
            self.query = DatabaseQuery(self)
            # 创建服务类
            self.create = DatabaseCreate(self)
            # 软删除服务类
            self.deletion = DatabaseSoftDelete(self)
            # 删除服务类
            self.delete = DatabaseDelete(self)
            # 更新服务类
            self.update = DatabaseUpdate(self)
            # 迁移服务类
            self.migration = DatabaseMigration(self)
            # 维护服务类
            self.maintenance = DatabaseMaintenance(self)

            return True
        except Exception as e:
            logger.error(f"FAIL: 数据库连接失败: {e}")
            return False

    #关闭连接
    async def close(self):
        """关闭数据库连接"""
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()
            logger.info("PASS: 数据库连接已关闭")

    # 事务管理
    @contextlib.asynccontextmanager
    async def transaction(self):
        conn = await self.pool.acquire()
        try:
            await conn.begin()
            yield conn
            await conn.commit()
        except Exception as e:
            await conn.rollback()
            raise e
        finally:
            self.pool.release(conn)
    #在事务中执行SQL
    async def execute_in_transaction(self, sql: str, args: tuple = None):
        conn = await self.pool.acquire()
        try:
            await conn.begin()
            async with conn.cursor() as cursor:
                await cursor.execute(sql, args or ())
                post_id = cursor.lastrowid
            await conn.commit()
            return post_id
        except Exception as e:
            await conn.rollback()
            raise e
        finally:
            self.pool.release(conn)

    # 执行SQL语句（增删改）
    async def execute(self, sql: str, args: tuple = None) -> int:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(sql, args or ())
                await conn.commit()
                return cursor.rowcount

    #查询单条记录
    async def fetchone(self, sql: str, args: tuple = None) -> Optional[Dict]:
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute(sql, args or ())
                return await cursor.fetchone()
    #查询多条记录
    async def fetchall(self, sql: str, args: tuple = None) -> List[Dict]:
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute(sql, args or ())
                return await cursor.fetchall()



# 创建全局数据库实例
db = Database()


# 初始化数据库
async def init_database():
    await db.connect()
    # 创建表（如果不存在）
    #await db.create.create_all_tables()
    #重置表
    await DatabaseUpdate(db).reset_all_tables()
    # 初始化默认数据
    await DatabaseCreate(db).init_default_data()
    

# 关闭数据库连接
async def close_database():
    await db.close()


# 数据库迁移函数
async def run_migrations(target_version: str = None) -> bool:
    """运行数据库迁移"""
    logger.info("🔄 开始应用数据库迁移...")
    
    # 确保数据库连接已建立
    if db.pool is None:
        logger.info("📡 数据库未连接，正在连接...")
        if not await db.connect():
            logger.error("❌ 数据库连接失败，无法进行迁移")
            return False
    
    try:
        # 应用迁移
        success = await migrate_database(db, target_version)
        if success:
            logger.info("✅ 数据库迁移成功完成")
        else:
            logger.error("❌ 数据库迁移失败")
        return success
    except Exception as e:
        logger.error(f"❌ 数据库迁移过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False


# 数据库回滚函数
async def run_rollback(steps: int = 1) -> bool:
    """回滚数据库迁移"""
    logger.info(f"🔄 开始回滚数据库迁移 (回滚 {steps} 步)...")
    
    # 确保数据库连接已建立
    if db.pool is None:
        logger.info("📡 数据库未连接，正在连接...")
        if not await db.connect():
            logger.error("❌ 数据库连接失败，无法进行回滚")
            return False
    
    try:
        # 执行回滚
        success = await rollback_database(db, steps)
        if success:
            logger.info("✅ 数据库回滚成功完成")
        else:
            logger.error("❌ 数据库回滚失败")
        return success
    except Exception as e:
        logger.error(f"❌ 数据库回滚过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False


# 数据库当前版本函数
async def get_database_version() -> List[str]:
    """获取数据库当前迁移版本"""
    logger.info("📋 获取数据库迁移状态...")
    
    # 确保数据库连接已建立
    if db.pool is None:
        logger.info("📡 数据库未连接，正在连接...")
        if not await db.connect():
            logger.error("❌ 数据库连接失败，无法获取版本信息")
            return []
    
    try:
        # 显示迁移状态
        await show_migration_status(db)
        
        # 返回已应用的版本
        from .migration import SimpleMigrationManager
        manager = SimpleMigrationManager(db)
        return await manager.get_applied_versions()
    except Exception as e:
        logger.error(f"❌ 获取数据库版本过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return []


# 导出测试函数
async def test_database():
    print("=== 测试数据库 ===")

    # 确保数据库连接已建立
    if db.pool is None:
        print("❌ 数据库未连接，正在连接...")
        await db.connect()
    
    # 确保维护服务已初始化
    if db.maintenance is None:
        print("❌ 维护服务未初始化，正在初始化...")
        from .maintenance import DatabaseMaintenance
        db.maintenance = DatabaseMaintenance(db)

    # 健康检查
    healthy = await db.maintenance.health_check()
    print(f"健康检查: {'✅' if healthy else '❌'}")

    # 表状态
    status = await db.maintenance.get_table_status()
    for table, info in status.items():
        print(f"{info['status']} {table}")

    # 数据库信息
    info = await db.maintenance.get_database_info()
    print(f"数据库版本: {info.get('version')}")

    print("数据库测试完成")


# 数据库迁移功能
async def database_migrate(target_version: str = None) -> bool:
    from .migration import migrate_database
    
    # 确保数据库连接已建立
    if db.pool is None:
        print("❌ 数据库未连接，正在连接...")
        await db.connect()
    
    print("🔄 开始应用迁移...")
    success = await migrate_database(db, target_version)
    if success:
        print("✅ 迁移应用成功")
    else:
        print("❌ 迁移应用失败")
    
    return success

# 数据库回滚功能
async def database_rollback(steps: int = 1) -> bool:
    from .migration import rollback_database
    
    # 确保数据库连接已建立
    if db.pool is None:
        print("❌ 数据库未连接，正在连接...")
        await db.connect()
    
    print("🔄 开始回滚迁移...")
    success = await rollback_database(db, steps)
    if success:
        print("✅ 迁移回滚成功")
    else:
        print("❌ 迁移回滚失败")
    
    return success

# 数据库迁移状态函数
async def database_migration_status():

    from .migration import show_migration_status
    
    # 确保数据库连接已建立
    if db.pool is None:
        print("❌ 数据库未连接，正在连接...")
        await db.connect()
    
    print("📋 当前迁移状态:")
    await show_migration_status(db)