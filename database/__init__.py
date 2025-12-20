# 导出核心数据库类和实例
from .core import Database
from .queries import DatabaseQuery
from .deletion import DeleteService
from .create import DatabaseCreate
from .delete import DatabaseDelete
from .update import DatabaseUpdate
from .migration import DatabaseMigration

# 导出全局数据库实例
from .core import db

# 初始化和关闭函数
async def init_database():
    from .core import db
    await db.connect()
    # 创建表（如果不存在）
    #await db.create.create_all_tables()
    #重置表
    await db.update.reset_tables()
    # 初始化默认数据
    await db.create.init_default_data()
    

# 关闭数据库连接
async def close_database():
    from .core import db
    await db.close()

# 健康检查函数
async def health_check():
    from .core import db
    if not await db.connect():
        return False
    try:
        return await db.health_check()
    finally:
        await db.close()

# 导出测试函数
async def test_database():
    from .core import db
    print("=== 测试数据库 ===")

    # 健康检查
    healthy = await db.health_check()
    print(f"健康检查: {'✅' if healthy else '❌'}")

    # 表状态
    status = await db.get_table_status()
    for table, info in status.items():
        print(f"{info['status']} {table}")

    # 数据库信息
    info = await db.get_database_info()
    print(f"数据库版本: {info.get('version')}")

    print("数据库测试完成")

