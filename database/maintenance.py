import logging
from typing import Dict, List, Optional

# 创建日志记录器
logger = logging.getLogger('tornado_bbs.database.maintenance')

# 数据库维护类
class DatabaseMaintenance:
    def __init__(self, db):
        self.db = db

    #检查表(是否存在)
    async def check_table_exists(self, table_name: str) -> bool:
        try:
            sql = """
            SELECT COUNT(*) as count 
            FROM information_schema.tables 
            WHERE table_schema = DATABASE() 
            AND table_name = %s
            """
            result = await self.db.fetchone(sql, (table_name,))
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
                    result = await self.db.fetchone(f"SELECT COUNT(*) as count FROM `{table_name}`")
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
        return await self.db.fetchall(sql, (table_name,))
    
    #数据库维护-数据库健康检查
    async def health_check(self) -> bool:
        try:
            result = await self.db.fetchone("SELECT 1 as status")
            return result is not None and result['status'] == 1
        except Exception as e:
            logger.error(f"❌ 数据库健康检查失败: {e}")
            return False
    
    # 数据库维护-获取数据库信息
    async def get_database_info(self) -> Dict:
        try:
            info = {}

            # 数据库版本
            version = await self.db.fetchone("SELECT VERSION() as version")
            info['version'] = version['version'] if version else 'Unknown'

            # 所有表信息
            tables = await self.db.fetchall("""
                SELECT TABLE_NAME, TABLE_ROWS, CREATE_TIME, UPDATE_TIME
                FROM information_schema.tables 
                WHERE table_schema = DATABASE()
                ORDER BY TABLE_NAME
            """)
            info['tables'] = tables

            # 连接状态
            info['connected'] = self.db.pool is not None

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

    # 辅助函数：从db实例调用fetchone
    async def fetchone(self, sql: str, args: tuple = None) -> Optional[Dict]:
        return await self.db.fetchone(sql, args)

    # 辅助函数：从db实例调用fetchall
    async def fetchall(self, sql: str, args: tuple = None) -> List[Dict]:
        return await self.db.fetchall(sql, args)