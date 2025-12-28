import logging
import time
import os
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Callable, Any

logger = logging.getLogger('tornado_bbs.database.migration')


# # 迁移操作类型(添加字段、删除字段、添加索引、删除索引)

# 迁移父类
class MigrationOperation:
    def __init__(self, table_name: str, description: str = ""):
        self.table_name = table_name
        self.description = description

    # 执行升级操作
    async def execute_up(self, db) -> bool:
        raise NotImplementedError

    # 执行降级操作（回滚）
    async def execute_down(self, db) -> bool:
        raise NotImplementedError

# 添加字段操作(引用函数需要传入表名table_name、字段名column_name、字段类型column_type、是否可空nullable、默认值default、_after字段名after)
# AddColumnOperation.execute_up('table_name', 'column_name', 'column_type', nullable=True, default=None, after=None)
class AddColumnOperation(MigrationOperation):

    def __init__(self, table_name: str, column_name: str, column_type: str,
                 nullable: bool = True, default: Any = None, after: str = None):
        super().__init__(table_name, f"添加字段 {column_name}")
        self.column_name = column_name
        self.column_type = column_type
        self.nullable = nullable
        self.default = default
        self.after = after

    # 执行添加字段操作
    async def execute_up(self, db) -> bool:
        try:
            # 检查字段是否已存在
            check_sql = f"""
            SELECT COUNT(*) as count FROM information_schema.columns 
            WHERE table_schema = DATABASE() 
            AND table_name = '{self.table_name}' 
            AND column_name = '{self.column_name}'
            """

            result = await db.fetchone(check_sql)
            if result and result['count'] > 0:
                logger.info(f"✅ 字段已存在: {self.table_name}.{self.column_name}")
                return True

            # 构建SQL
            sql = f"ALTER TABLE `{self.table_name}` ADD COLUMN `{self.column_name}` {self.column_type}"

            if not self.nullable:
                sql += " NOT NULL"

            if self.default is not None:
                if isinstance(self.default, str):
                    sql += f" DEFAULT '{self.default}'"
                else:
                    sql += f" DEFAULT {self.default}"

            if self.after:
                sql += f" AFTER `{self.after}`"

            await db.execute(sql)
            logger.info(f"✅ 添加字段成功: {self.table_name}.{self.column_name}")
            return True

        except Exception as e:
            logger.error(f"❌ 添加字段失败 {self.table_name}.{self.column_name}: {e}")
            return False
    # 执行删除字段操作（回滚）
    async def execute_down(self, db) -> bool:
        try:
            sql = f"ALTER TABLE `{self.table_name}` DROP COLUMN `{self.column_name}`"
            await db.execute(sql)
            logger.info(f"✅ 删除字段成功: {self.table_name}.{self.column_name}")
            return True
        except Exception as e:
            logger.error(f"❌ 删除字段失败 {self.table_name}.{self.column_name}: {e}")
            return False

# 删除字段操作(引用函数需要传入表名table_name、字段名column_name)
# DropColumnOperation.execute_up('table_name', 'column_name')
class DropColumnOperation(MigrationOperation):
    def __init__(self, table_name: str, column_name: str):
        super().__init__(table_name, f"删除字段 {column_name}")
        self.column_name = column_name
        self.column_info = None  # 用于存储字段信息以便回滚

    # 执行删除字段操作
    async def execute_up(self, db) -> bool:
        try:
            # 先保存字段信息以便回滚
            info_sql = f"""
            SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_DEFAULT
            FROM information_schema.columns 
            WHERE table_schema = DATABASE() 
            AND table_name = '{self.table_name}' 
            AND column_name = '{self.column_name}'
            """

            result = await db.fetchone(info_sql)
            if not result:
                logger.warning(f"⚠️  字段不存在: {self.table_name}.{self.column_name}")
                return True

            self.column_info = result

            # 删除字段
            sql = f"ALTER TABLE `{self.table_name}` DROP COLUMN `{self.column_name}`"
            await db.execute(sql)
            logger.info(f"✅ 删除字段成功: {self.table_name}.{self.column_name}")
            return True

        except Exception as e:
            logger.error(f"❌ 删除字段失败 {self.table_name}.{self.column_name}: {e}")
            return False
    # 执行删除字段操作（回滚）
    async def execute_down(self, db) -> bool:
        if not self.column_info:
            logger.error(f"❌ 无法回滚，字段信息丢失: {self.table_name}.{self.column_name}")
            return False

        try:
            info = self.column_info
            column_type = info['COLUMN_TYPE']
            nullable = "YES" if info['IS_NULLABLE'] == 'YES' else "NOT NULL"
            default = info['COLUMN_DEFAULT']

            sql = f"ALTER TABLE `{self.table_name}` ADD COLUMN `{self.column_name}` {column_type} {nullable}"

            if default and default != 'NULL':
                sql += f" DEFAULT {default}"

            await db.execute(sql)
            logger.info(f"✅ 恢复字段成功: {self.table_name}.{self.column_name}")
            return True

        except Exception as e:
            logger.error(f"❌ 恢复字段失败 {self.table_name}.{self.column_name}: {e}")
            return False

# 添加索引操作(引用函数需要传入表名table_name、索引名index_name、字段名列表columns、是否唯一unique=False)
# AddIndexOperation.execute_up('table_name', 'index_name', ['column1', 'column2'], unique=True)
class AddIndexOperation(MigrationOperation):
    def __init__(self, table_name: str, index_name: str, columns: List[str],
                 unique: bool = False):
        super().__init__(table_name, f"添加{'唯一' if unique else ''}索引 {index_name}")
        self.index_name = index_name
        self.columns = columns
        self.unique = unique

    # 执行添加索引操作
    async def execute_up(self, db) -> bool:
        try:
            # 检查索引是否已存在
            check_sql = f"""
            SELECT COUNT(*) as count FROM information_schema.statistics 
            WHERE table_schema = DATABASE() 
            AND table_name = '{self.table_name}' 
            AND index_name = '{self.index_name}'
            """

            result = await db.fetchone(check_sql)
            if result and result['count'] > 0:
                logger.info(f"✅ 索引已存在: {self.table_name}.{self.index_name}")
                return True

            # 构建SQL
            columns_str = ', '.join([f'`{col}`' for col in self.columns])
            unique_str = "UNIQUE" if self.unique else ""
            sql = f"ALTER TABLE `{self.table_name}` ADD {unique_str} INDEX `{self.index_name}` ({columns_str})"

            await db.execute(sql)
            logger.info(f"✅ 添加索引成功: {self.table_name}.{self.index_name}")
            return True

        except Exception as e:
            logger.error(f"❌ 添加索引失败 {self.table_name}.{self.index_name}: {e}")
            return False
    # 执行删除索引操作（回滚）
    async def execute_down(self, db) -> bool:
        try:
            sql = f"ALTER TABLE `{self.table_name}` DROP INDEX `{self.index_name}`"
            await db.execute(sql)
            logger.info(f"✅ 删除索引成功: {self.table_name}.{self.index_name}")
            return True
        except Exception as e:
            logger.error(f"❌ 删除索引失败 {self.table_name}.{self.index_name}: {e}")
            return False

# 创建表操作(引用函数需要传入表名table_name、创建表的SQL语句create_sql)
# CreateTableOperation.execute_up('table_name', 'CREATE TABLE `table_name` (...);')class CreateTableOperation(MigrationOperation):
class CreateTableOperation(MigrationOperation):
    def __init__(self, table_name: str, create_sql: str):
        super().__init__(table_name, f"创建表 {table_name}")
        self.create_sql = create_sql

    # 执行创建表操作
    async def execute_up(self, db) -> bool:
        try:
            await db.execute(self.create_sql)
            logger.info(f"✅ 创建表成功: {self.table_name}")
            return True
        except Exception as e:
            logger.error(f"❌ 创建表失败 {self.table_name}: {e}")
            return False
    # 执行删除表操作（回滚）
    async def execute_down(self, db) -> bool:
        try:
            sql = f"DROP TABLE IF EXISTS `{self.table_name}`"
            await db.execute(sql)
            logger.info(f"✅ 删除表成功: {self.table_name}")
            return True
        except Exception as e:
            logger.error(f"❌ 删除表失败 {self.table_name}: {e}")
            return False

# 自定义SQL操作(引用函数需要传入表名table_name、升级SQL语句up_sql、降级SQL语句down_sql、操作描述description="")
# CustomSQLOperation.execute_up('table_name', 'ALTER TABLE `table_name` ...;', 'ALTER TABLE `table_name` ...;', '自定义SQL操作')class CustomSQLOperation(MigrationOperation):
class CustomSQLOperation(MigrationOperation):
    def __init__(self, table_name: str, up_sql: str, down_sql: str, description: str = ""):
        super().__init__(table_name, description or "自定义SQL操作")
        self.up_sql = up_sql
        self.down_sql = down_sql
    # 执行升级SQL操作
    async def execute_up(self, db) -> bool:
        try:
            await db.execute(self.up_sql)
            logger.info(f"✅ 执行SQL成功: {self.description}")
            return True
        except Exception as e:
            logger.error(f"❌ 执行SQL失败: {e}")
            return False
    # 执行降级SQL操作（回滚）
    async def execute_down(self, db) -> bool:
        try:
            await db.execute(self.down_sql)
            logger.info(f"✅ 回滚SQL成功: {self.description}")
            return True
        except Exception as e:
            logger.error(f"❌ 回滚SQL失败: {e}")
            return False


# 迁移版本类(引用函数需要传入版本IDversion_id、版本名称name、迁移操作列表operations)
class MigrationVersion:
    def __init__(self, version_id: str, name: str, operations: List[MigrationOperation]):
        self.version_id = version_id
        self.name = name
        self.operations = operations

    async def apply(self, db) -> bool:
        logger.info(f"🔄 开始应用迁移: {self.version_id} - {self.name}")
        success = True
        for operation in self.operations:
            if not await operation.execute_up(db):
                success = False
                break
        if success:
            logger.info(f"✅ 迁移应用成功: {self.version_id} - {self.name}")
        else:
            logger.error(f"❌ 迁移应用失败: {self.version_id} - {self.name}")
        return success

    async def rollback(self, db) -> bool:
        logger.info(f"🔄 开始回滚迁移: {self.version_id} - {self.name}")
        success = True
        # 回滚时逆序执行操作
        for operation in reversed(self.operations):
            if not await operation.execute_down(db):
                success = False
                break
        if success:
            logger.info(f"✅ 迁移回滚成功: {self.version_id} - {self.name}")
        else:
            logger.error(f"❌ 迁移回滚失败: {self.version_id} - {self.name}")
        return success

# 简单迁移管理器类(引用函数需要传入迁移目录migration_dir="migrations")
# SimpleMigrationManager.apply(db)
class SimpleMigrationManager:
    def __init__(self, db):
        self.db = db
        # 迁移版本列表
        self.migrations = []

        # 迁移目录是否存在
        # 确保迁移目录存在
        self.migration_dir = self.ensure_migration_directory()
        # 已应用迁移文件存储路径
        self.applied_migrations_file = os.path.join(self.migration_dir, "applied_migrations.json")

        #迁移初始化
        # 生成迁移文件
        self.load_initial_migrations()
        # 从文件加载后续迁移
        self.load_migrations_from_files()
        
        # 按版本号排序迁移
        self.migrations.sort(key=lambda m: m.version_id)

    # 确保迁移目录存在
    def ensure_migration_directory(self) -> str:
        migration_dir = os.path.join(os.path.dirname(__file__), "migrations")
        if not os.path.exists(migration_dir):
            os.makedirs(migration_dir)
        return migration_dir
    # 加载初始迁移（如果不存在）
    def load_initial_migrations(self):
        try:
            # 首先从models.py加载表定义生成初始迁移
            from database.models import TableManager
            create_sqls = TableManager.generate_all_create_sql()
            operations = []
            for sql in create_sqls:
                # 从SQL语句中提取表名
                import re
                table_name_match = re.search(r'CREATE TABLE IF NOT EXISTS `([^`]+)`', sql)
                if table_name_match:
                    table_name = table_name_match.group(1)
                    operations.append(CreateTableOperation(table_name, sql))
            if operations:
                self.migrations.append(MigrationVersion("001_initial", "创建初始表结构", operations))
                # 生成迁移文件
                self._generate_migration_file("001_initial", "创建初始表结构", operations)
        except Exception as e:
            logger.error(f"❌ 加载初始迁移失败: {e}")
    # 生成迁移文件
    def _generate_migration_file(self, version_id: str, name: str, operations: List[MigrationOperation]):
        try:
            file_path = os.path.join(self.migration_dir, f"{version_id}.py")
            
            # 构建文件内容
            content = f"""# 迁移文件: {version_id} - {name}
            # 自动生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}

from typing import List
from database.migration import MigrationVersion, MigrationOperation, CreateTableOperation

# 迁移操作列表
def get_operations() -> List[MigrationOperation]:
    operations = []
"""
            
            # 添加每个操作的代码
            for op in operations:
                if isinstance(op, CreateTableOperation):
                    # 转义SQL字符串中的引号
                    escaped_sql = op.create_sql.replace('"', '\\"').replace("'", "\\'")
                    content += f"\n    # 创建表 {op.table_name}\n    operations.append(CreateTableOperation('{op.table_name}', '''{escaped_sql}'''))"
            
            content += "\n\n    return operations\n\n# 迁移版本对象\nmigration_version = MigrationVersion(\n    version_id='{version_id}',\n    name='{name}',\n    operations=get_operations()\n)\n""".format(version_id=version_id, name=name)
            
            # 写入文件
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"✅ 迁移文件生成成功: {file_path}")
        except Exception as e:
            logger.error(f"❌ 生成迁移文件失败: {e}")
    
    # 从database/migrations目录下加载迁移文件
    def load_migrations_from_files(self):
        try:
            import importlib
            import glob
            
            # 构建迁移文件路径
            migration_files = glob.glob(os.path.join(self.migration_dir, "*.py"))
            
            for migration_file in migration_files:
                # 排除__pycache__目录和__init__.py文件
                if "__pycache__" in migration_file or migration_file.endswith("__init__.py"):
                    continue
                
                # 提取模块名
                module_name = os.path.basename(migration_file).replace(".py", "")
                
                # 动态导入模块
                module_path = f"database.migrations.{module_name}"
                module = importlib.import_module(module_path)
                
                # 检查模块中是否有migration_version对象
                if hasattr(module, "migration_version"):
                    migration = getattr(module, "migration_version")
                    if isinstance(migration, MigrationVersion):
                        # 检查是否已经加载过该迁移
                        if not any(m.version_id == migration.version_id for m in self.migrations):
                            self.migrations.append(migration)
                            logger.info(f"✅ 加载迁移文件成功: {migration_file}")
        except Exception as e:
            logger.error(f"❌ 从文件加载迁移失败: {e}")
    
    # 获取已应用迁移版本列表
    async def get_applied_versions(self) -> List[str]:
        if not os.path.exists(self.applied_migrations_file):
            return []
        try:
            with open(self.applied_migrations_file, 'r', encoding='utf-8') as f:
                applied = json.load(f)
                return [m['version'] for m in applied]
        except Exception as e:
            logger.error(f"❌ 读取应用的迁移记录失败: {e}")
            return []
    # 记录已应用迁移
    async def record_migration(self, version: str, name: str):
        try:
            applied = []
            if os.path.exists(self.applied_migrations_file):
                with open(self.applied_migrations_file, 'r', encoding='utf-8') as f:
                    applied = json.load(f)
            
            # 检查是否已记录
            for m in applied:
                if m['version'] == version:
                    return
            
            applied.append({
                "version": version,
                "name": name,
                "applied_at": int(time.time())
            })
            
            with open(self.applied_migrations_file, 'w', encoding='utf-8') as f:
                json.dump(applied, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"❌ 记录迁移失败: {e}")
    # 删除已应用迁移记录
    async def remove_migration_record(self, version: str):
        try:
            if not os.path.exists(self.applied_migrations_file):
                return
            
            with open(self.applied_migrations_file, 'r', encoding='utf-8') as f:
                applied = json.load(f)
            
            applied = [m for m in applied if m['version'] != version]
            
            with open(self.applied_migrations_file, 'w', encoding='utf-8') as f:
                json.dump(applied, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"❌ 删除迁移记录失败: {e}")
    # 执行迁移（参数：目标版本号）
    async def migrate(self, target_version: str = None) -> Tuple[int, int]:
        applied_versions = await self.get_applied_versions()
        applied_count = 0
        failed_count = 0

        for migration in self.migrations:
            if migration.version_id not in applied_versions:
                if await migration.apply(self.db):
                    await self.record_migration(migration.version_id, migration.name)
                    applied_count += 1
                else:
                    failed_count += 1
                    break
            
            if target_version and migration.version_id == target_version:
                break

        return applied_count, failed_count
    # 回滚迁移
    async def rollback(self, steps: int = 1, target_version: str = None) -> Tuple[int, int]:
        applied_versions = await self.get_applied_versions()
        rollback_count = 0
        failed_count = 0

        # 按应用顺序的逆序回滚
        for version in reversed(applied_versions):
            # 如果指定了目标版本且当前版本已经小于或等于目标版本，则停止回滚
            if target_version and version <= target_version:
                break
                
            # 如果使用步数回滚，且已经回滚了足够的步数，则停止
            if not target_version and rollback_count >= steps:
                break
                
            for migration in self.migrations:
                if migration.version_id == version:
                    if await migration.rollback(self.db):
                        await self.remove_migration_record(migration.version_id)
                        rollback_count += 1
                    else:
                        failed_count += 1
                    break

        return rollback_count, failed_count
    # 获取迁移状态
    async def status(self):
        applied_versions = await self.get_applied_versions()
        logger.info("📋 迁移状态:")
        for migration in self.migrations:
            status = "✅ 已应用" if migration.version_id in applied_versions else "⏳ 未应用"
            logger.info(f"  {migration.version_id} - {migration.name} {status}")


# 数据库迁移主类
class DatabaseMigration:
    def __init__(self, db):
        self.db = db
        # 初始化迁移管理器
        self.migration_manager = SimpleMigrationManager(db)
    # 运行迁移（参数：目标版本号）
    async def run_migrations(self, target_version: str = None) -> Tuple[int, int]:
        return await self.migration_manager.migrate(target_version)
    # 回滚迁移(参数：回滚次数或目标版本)
    async def rollback_migrations(self, steps: int = 1, target_version: str = None) -> Tuple[int, int]:
        return await self.migration_manager.rollback(steps, target_version)

    # 获取迁移状态
    async def get_migration_status(self):
        await self.migration_manager.status()


# 快捷函数：迁移数据库
async def migrate_database(db, target_version: str = None) -> bool:
    migration = DatabaseMigration(db)
    applied_count, failed_count = await migration.run_migrations(target_version)
    return failed_count == 0


# 快捷函数：回滚数据库
async def rollback_database(db, steps: int = 1, target_version: str = None) -> bool:
    migration = DatabaseMigration(db)
    rolled_back_count, failed_count = await migration.rollback_migrations(steps, target_version)
    return failed_count == 0

# 快捷函数：显示迁移状态
async def show_migration_status(db):
    migration = DatabaseMigration(db)
    await migration.get_migration_status()


if __name__ == "__main__":
    import asyncio
    import sys
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from database import db
    # 显示迁移状态
    #asyncio.run(show_migration_status(db))

    # 迁移数据库
    asyncio.run(migrate_database(db))
