import logging
from typing import Dict,List,Tuple
from .models import DatabaseSchemaGenerator

# 创建日志记录器
logger = logging.getLogger('tornado_bbs.database.migration')

# 数据库迁移类
class DatabaseMigration:
    def __init__(self, db):
        self.db = db

    #迁移用的创建所有表
    async def create_tables(self) -> Tuple[int, int]:
        logger.info("📦 开始创建数据库表...")
        success_count = 0
        error_count = 0

        all_sql = DatabaseSchemaGenerator.generate_all_tables_sql()

        for sql in all_sql:
            try:
                await self.db.execute(sql)
                # 提取表名
                table_line = sql.split('\n')[1] if '\n' in sql else sql
                if 'IF NOT EXISTS' in table_line:
                    table_name = table_line.split('`')[1]
                else:
                    table_name = table_line.split()[2].strip('`')
                success_count += 1
                logger.info(f"✅ 表创建成功: {table_name}")
            except Exception as e:
                error_count += 1
                logger.error(f"❌ 表创建失败: {e}")

        logger.info(f"表创建完成: 成功 {success_count}个, 失败 {error_count}个")
        return success_count, error_count

    #迁移用的删除所有表
    async def drop_tables(self):
        logger.warning("⚠️  正在删除所有表...")
        all_drop_sql = DatabaseSchemaGenerator.generate_drop_all_tables_sql()

        for sql in all_drop_sql:
            try:
                await self.db.execute(sql)
                table_name = sql.split('`')[1]
                logger.info(f"🗑️  删除表: {table_name}")
            except Exception as e:
                logger.error(f"❌ 删除表失败: {e}")

    #重置所有表
    async def reset_tables(self):
        await self.drop_tables()
        await self.create_tables()
        logger.info("🔄 数据库表已重置")

    # 运行数据库迁移
    async def run_migrations(self, migrations_dir: str = "database/migrations") -> Tuple[int, int]:
        return await self.schema_migration.run_migrations(migrations_dir)

    # 创建迁移文件
    async def create_migration(self, name: str, table_name: str, operations: List[Dict]) -> str:
        return await self.schema_migration.create_migration(name, table_name, operations)



