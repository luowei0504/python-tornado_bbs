import json
import logging
from typing import Any, Optional
from config import Redis_Config

logger = logging.getLogger(__name__)

class CacheManager:
    _instance = None
    _pool = None
    _enabled = True
    _aioredis = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def init_pool(self):
        if not self._enabled:
            return None
            
        if self._pool is None:
            try:
                # 动态导入aioredis，使其成为可选依赖
                import aioredis
                self._aioredis = aioredis
                
                self._pool = await self._aioredis.create_pool(
                    (Redis_Config.config['host'], Redis_Config.config['port']),
                    password=Redis_Config.config['password'],
                    db=Redis_Config.config['db'],
                    minsize=Redis_Config.config['minsize'],
                    maxsize=Redis_Config.config['maxsize'],
                    encoding=Redis_Config.config['encoding'],
                    decode_responses=Redis_Config.config['decode_responses'],
                )
                logger.info("✅ Redis缓存连接池初始化成功")
            except ImportError as e:
                logger.warning(f"⚠️ Redis模块导入失败: {e}，将禁用缓存功能")
                self._enabled = False
                self._pool = None
            except Exception as e:
                logger.warning(f"⚠️ Redis缓存初始化失败: {e}，将禁用缓存功能")
                self._enabled = False
                self._pool = None
        return self._pool

    async def close(self):
        if self._pool:
            self._pool.close()
            await self._pool.wait_closed()
            self._pool = None

    async def get(self, key: str) -> Optional[Any]:
        if not self._enabled or not self._pool:
            return None
        try:
            async with self._pool.acquire() as conn:
                data = await conn.get(key)
                if data:
                    return json.loads(data)
                return None
        except Exception as e:
            logger.warning(f"⚠️ Redis get操作失败: {e}")
            return None

    async def set(self, key: str, value: Any, expire: int = 3600) -> None:
        if not self._enabled or not self._pool:
            return
        try:
            async with self._pool.acquire() as conn:
                await conn.set(key, json.dumps(value), expire=expire)
        except Exception as e:
            logger.warning(f"⚠️ Redis set操作失败: {e}")

    async def delete(self, key: str) -> None:
        if not self._enabled or not self._pool:
            return
        try:
            async with self._pool.acquire() as conn:
                await conn.delete(key)
        except Exception as e:
            logger.warning(f"⚠️ Redis delete操作失败: {e}")

    async def delete_pattern(self, pattern: str) -> None:
        if not self._enabled or not self._pool:
            return
        try:
            async with self._pool.acquire() as conn:
                keys = await conn.keys(pattern)
                if keys:
                    await conn.delete(*keys)
        except Exception as e:
            logger.warning(f"⚠️ Redis delete_pattern操作失败: {e}")

    async def exists(self, key: str) -> bool:
        if not self._enabled or not self._pool:
            return False
        try:
            async with self._pool.acquire() as conn:
                return await conn.exists(key) > 0
        except Exception as e:
            logger.warning(f"⚠️ Redis exists操作失败: {e}")
            return False


cache_manager = CacheManager()