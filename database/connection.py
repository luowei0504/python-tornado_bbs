# database/connection.py
import aiomysql
import logging
from contextlib import asynccontextmanager
import asyncio

logger = logging.getLogger(__name__)

# 数据库连接管理类
class DatabaseConnection:
    _pool = None
    
    @classmethod
    async def initialize(cls, config: dict):
        if cls._pool is None:
            try:
                cls._pool = await aiomysql.create_pool(
                    host=config.get('host', 'localhost'),
                    port=config.get('port', 3306),
                    user=config.get('user', 'root'),
                    password=config.get('password', ''),
                    db=config.get('database', 'tornado_bbs'),
                    charset=config.get('charset', 'utf8mb4'),
                    autocommit=config.get('autocommit', True),
                    maxsize=config.get('maxsize', 10),
                    minsize=config.get('minsize', 1),
                    pool_recycle=config.get('pool_recycle', 3600),
                    loop=asyncio.get_event_loop()
                )
                logger.info("数据库连接池初始化成功")
                return True
            except Exception as e:
                logger.error(f"数据库连接池初始化失败: {e}")
                raise
        return False
    
    @classmethod
    async def close(cls):
        """关闭数据库连接池"""
        if cls._pool:
            cls._pool.close()
            await cls._pool.wait_closed()
            cls._pool = None
            logger.info("数据库连接池已关闭")
    
    @classmethod
    @asynccontextmanager
    async def get_connection(cls):
        """获取数据库连接"""
        if cls._pool is None:
            raise RuntimeError("数据库连接池未初始化")
        
        conn = await cls._pool.acquire()
        try:
            yield conn
        finally:
            cls._pool.release(conn)
    
    @classmethod
    @asynccontextmanager
    async def get_cursor(cls, cursor_class=aiomysql.DictCursor):
        """获取数据库游标"""
        async with cls.get_connection() as conn:
            cursor = await conn.cursor(cursor_class)
            try:
                yield cursor
            finally:
                await cursor.close()
    
    @classmethod
    async def execute(cls, sql: str, params=None):
        """执行SQL语句"""
        async with cls.get_cursor() as cursor:
            await cursor.execute(sql, params or ())
            return cursor
    
    @classmethod
    async def fetch_one(cls, sql: str, params=None):
        """查询单条记录"""
        async with cls.get_cursor() as cursor:
            await cursor.execute(sql, params or ())
            return await cursor.fetchone()
    
    @classmethod
    async def fetch_all(cls, sql: str, params=None):
        """查询所有记录"""
        async with cls.get_cursor() as cursor:
            await cursor.execute(sql, params or ())
            return await cursor.fetchall()
    
    @classmethod
    async def execute_many(cls, sql: str, params_list):
        """批量执行SQL语句"""
        async with cls.get_cursor() as cursor:
            await cursor.executemany(sql, params_list)
            return cursor
    
    @classmethod
    async def get_lastrowid(cls):
        """获取最后插入的ID"""
        async with cls.get_cursor() as cursor:
            return cursor.lastrowid