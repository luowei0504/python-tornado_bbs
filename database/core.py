import aiomysql
import logging
from typing import Dict, List, Optional

# 从配置文件导入MySQL配置
from config import MYSQL_Config

# 导入模型定义
from .models import (
    TableManager, DatabaseSchemaGenerator,
    UserStatus, PostStatus, CommentStatus,
    UsersTable, PostsTable, TagsTable, PostTagsTable,
    CommentsTable, ScoresTable, FavoritesTable
)

# 创建日志记录器
logger = logging.getLogger('tornado_bbs.database.core')

# 数据库连接管理器-（连接和关闭数据库；事务；表的增删改查；查询SQL记录；创建、删除、重置表；检查表状态（是否有表，是否能使用）；）
class Database:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.pool = None
            cls._instance.redis_client = None
            cls._instance.query = None
            cls._instance.deletion = None
            cls._instance.create = None
            cls._instance.delete = None
            cls._instance.update = None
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
            from .deletion import DeleteService
            from .create import DatabaseCreate
            from .delete import DatabaseDelete
            from .update import DatabaseUpdate
            from .migration import DatabaseMigration
            self.query = DatabaseQuery(self)
            self.deletion = DeleteService(self)
            self.create = DatabaseCreate(self)
            self.delete = DatabaseDelete(self)
            self.update = DatabaseUpdate(self)
            self.migration = DatabaseMigration(self)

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

    #检查表(是否存在)
    async def check_table_exists(self, table_name: str) -> bool:
        try:
            sql = """
            SELECT COUNT(*) as count 
            FROM information_schema.tables 
            WHERE table_schema = DATABASE() 
            AND table_name = %s
            """
            result = await self.fetchone(sql, (table_name,))
            return result['count'] > 0 if result else False
        except Exception as e:
            logger.error(f"检查表存在失败: {e}")
            return False

    #获取所有表的状态信息
    async def get_table_status(self) -> Dict[str, Dict]:
        tables_status = {}
        all_tables = ['users', 'posts', 'tags', 'post_tags',
                      'comments', 'scores', 'favorites']

        for table_name in all_tables:
            exists = await self.check_table_exists(table_name)
            tables_status[table_name] = {
                'exists': exists,
                'status': '✅ 存在' if exists else '❌ 不存在'
            }

            if exists:
                try:
                    result = await self.fetchone(f"SELECT COUNT(*) as count FROM `{table_name}`")
                    tables_status[table_name]['row_count'] = result['count']
                except Exception:
                    tables_status[table_name]['row_count'] = 'N/A'

        return tables_status

    # 数据库维护-获取表结构信息
    async def get_table_structure(self, table_name: str) -> List[Dict]:
        sql = """
        SELECT COLUMN_NAME, DATA_TYPE, COLUMN_DEFAULT, IS_NULLABLE, COLUMN_COMMENT
        FROM information_schema.columns
        WHERE table_schema = DATABASE() AND table_name = %s
        ORDER BY ORDINAL_POSITION
        """
        return await self.fetchall(sql, (table_name,))
    #数据库维护-数据库健康检查
    async def health_check(self) -> bool:
        try:
            result = await self.fetchone("SELECT 1 as status")
            return result is not None and result['status'] == 1
        except Exception as e:
            logger.error(f"❌ 数据库健康检查失败: {e}")
            return False
    # 数据库维护-获取数据库信息
    async def get_database_info(self) -> Dict:
        try:
            info = {}

            # 数据库版本
            version = await self.fetchone("SELECT VERSION() as version")
            info['version'] = version['version'] if version else 'Unknown'

            # 所有表信息
            tables = await self.fetchall("""
                SELECT TABLE_NAME, TABLE_ROWS, CREATE_TIME, UPDATE_TIME
                FROM information_schema.tables 
                WHERE table_schema = DATABASE()
                ORDER BY TABLE_NAME
            """)
            info['tables'] = tables

            # 连接状态
            info['connected'] = self.pool is not None

            # 数据库大小
            size_info = await self.fetchone("""
                SELECT 
                    ROUND(SUM(DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) AS size_mb
                FROM information_schema.tables 
                WHERE table_schema = DATABASE()
            """)
            info['size_mb'] = size_info['size_mb'] if size_info else 0

            return info
        except Exception as e:
            logger.error(f"获取数据库信息失败: {e}")
            return {'error': str(e)}

# 创建全局数据库实例
db = Database()