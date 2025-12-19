import argparse
import asyncio
import logging
from typing import Optional

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 导入数据库功能
from .core import db
from .migration import DatabaseMigration


async def create_tables():
    """创建所有数据库表"""
    logger.info("开始创建数据库表...")
    if not await db.connect():
        logger.error("数据库连接失败")
        return
    try:
        migration = DatabaseMigration(db)
        success, error = await migration.create_tables()
        logger.info(f"表创建完成: 成功 {success}个, 失败 {error}个")
    finally:
        await db.close()


async def drop_tables():
    """删除所有数据库表"""
    logger.info("开始删除数据库表...")
    if not await db.connect():
        logger.error("数据库连接失败")
        return
    try:
        migration = DatabaseMigration(db)
        await migration.drop_tables()
        logger.info("所有表删除完成")
    finally:
        await db.close()


async def reset_tables():
    """重置所有数据库表"""
    logger.info("开始重置数据库表...")
    if not await db.connect():
        logger.error("数据库连接失败")
        return
    try:
        migration = DatabaseMigration(db)
        await migration.reset_tables()
        logger.info("表重置完成")
    finally:
        await db.close()


async def init_data():
    """初始化默认数据"""
    logger.info("开始初始化默认数据...")
    if not await db.connect():
        logger.error("数据库连接失败")
        return
    try:
        migration = DatabaseMigration(db)
        success = await migration.init_default_data()
        logger.info(f"数据初始化{'成功' if success else '失败'}")
    finally:
        await db.close()


async def health_check():
    """检查数据库健康状态"""
    logger.info("开始数据库健康检查...")
    if not await db.connect():
        logger.error("数据库连接失败")
        return
    try:
        healthy = await db.health_check()
        logger.info(f"数据库健康状态: {'健康' if healthy else '异常'}")
        return healthy
    finally:
        await db.close()


async def show_table_status():
    """显示所有表的状态"""
    logger.info("开始获取表状态...")
    if not await db.connect():
        logger.error("数据库连接失败")
        return
    try:
        status = await db.get_table_status()
        logger.info("表状态信息:")
        for table, info in status.items():
            logger.info(f"- {table}: {info['status']}, 行数: {info['row_count']}")
    finally:
        await db.close()


async def show_database_info():
    """显示数据库信息"""
    logger.info("开始获取数据库信息...")
    if not await db.connect():
        logger.error("数据库连接失败")
        return
    try:
        info = await db.get_database_info()
        logger.info(f"数据库版本: {info.get('version')}")
        logger.info(f"表数量: {len(info.get('tables', []))}")
        logger.info(f"数据库大小: {info.get('size_mb')} MB")
        logger.info(f"连接状态: {'已连接' if info.get('connected') else '未连接'}")
    finally:
        await db.close()


async def init_all():
    """初始化整个数据库（创建表和初始化数据）"""
    logger.info("开始初始化整个数据库...")
    if not await db.connect():
        logger.error("数据库连接失败")
        return
    try:
        migration = DatabaseMigration(db)
        
        # 创建表
        logger.info("创建数据库表...")
        success, error = await migration.create_tables()
        if error > 0:
            logger.warning(f"部分表创建失败: {error}个")
        
        # 初始化数据
        logger.info("初始化默认数据...")
        await migration.init_default_data()
        
        # 显示数据库信息
        logger.info("数据库初始化完成")
        await show_database_info()
        await show_table_status()
        
    finally:
        await db.close()


async def main():
    """命令行主函数"""
    parser = argparse.ArgumentParser(description="数据库管理工具")
    
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # 创建表
    subparsers.add_parser("create-tables", help="创建所有数据库表")
    
    # 删除表
    subparsers.add_parser("drop-tables", help="删除所有数据库表")
    
    # 重置表
    subparsers.add_parser("reset-tables", help="重置所有数据库表")
    
    # 初始化数据
    subparsers.add_parser("init-data", help="初始化默认数据")
    
    # 健康检查
    subparsers.add_parser("health-check", help="检查数据库健康状态")
    
    # 显示表状态
    subparsers.add_parser("show-table-status", help="显示所有表的状态")
    
    # 显示数据库信息
    subparsers.add_parser("show-database-info", help="显示数据库信息")
    
    # 初始化所有
    subparsers.add_parser("init-all", help="初始化整个数据库")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # 根据命令执行相应的函数
    if args.command == "create-tables":
        await create_tables()
    elif args.command == "drop-tables":
        await drop_tables()
    elif args.command == "reset-tables":
        await reset_tables()
    elif args.command == "init-data":
        await init_data()
    elif args.command == "health-check":
        await health_check()
    elif args.command == "show-table-status":
        await show_table_status()
    elif args.command == "show-database-info":
        await show_database_info()
    elif args.command == "init-all":
        await init_all()


if __name__ == "__main__":
    asyncio.run(main())
