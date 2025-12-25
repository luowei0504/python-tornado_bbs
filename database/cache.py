import json
import logging
import datetime
from typing import Any, Optional
from config import Redis_Config


# 自定义JSON编码器，处理datetime对象
class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime.datetime):
            return obj.isoformat()
        return json.JSONEncoder.default(self, obj)

logger = logging.getLogger(__name__)

class CacheManager:
    _instance = None
    _redis = None
    _enabled = True
    _redis_module = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def init_pool(self):
        if not self._enabled:
            return None
            
        if self._redis is None:
            try:
                # 动态导入redis，使其成为可选依赖
                from redis import asyncio as aioredis
                self._redis_module = aioredis
                
                # 创建Redis客户端
                self._redis = aioredis.from_url(
                    f"redis://{Redis_Config.config['host']}:{Redis_Config.config['port']}",
                    password=Redis_Config.config['password'],
                    db=Redis_Config.config['db'],
                    encoding=Redis_Config.config['encoding'],
                    decode_responses=Redis_Config.config['decode_responses'],
                    max_connections=Redis_Config.config['maxsize'],
                )
                logger.info("✅ Redis缓存客户端初始化成功")
            except ImportError as e:
                logger.warning(f"⚠️ Redis模块导入失败: {e}，将禁用缓存功能")
                self._enabled = False
                self._redis = None
            except Exception as e:
                logger.warning(f"⚠️ Redis缓存初始化失败: {e}，将禁用缓存功能")
                self._enabled = False
                self._redis = None
        return self._redis

    async def close(self):
        if self._redis:
            await self._redis.close()
            self._redis = None

    async def get(self, key: str) -> Optional[Any]:
        if not self._enabled or not self._redis:
            return None
        try:
            data = await self._redis.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            logger.warning(f"⚠️ Redis get操作失败: {e}")
            return None

    async def set(self, key: str, value: Any, expire: int = 3600) -> None:
        if not self._enabled or not self._redis:
            return
        try:
            await self._redis.set(key, json.dumps(value, cls=DateTimeEncoder), ex=expire)
        except Exception as e:
            logger.warning(f"⚠️ Redis set操作失败: {e}")

    async def delete(self, key: str) -> None:
        if not self._enabled or not self._redis:
            return
        try:
            await self._redis.delete(key)
        except Exception as e:
            logger.warning(f"⚠️ Redis delete操作失败: {e}")

    async def delete_pattern(self, pattern: str) -> None:
        if not self._enabled or not self._redis:
            return
        try:
            keys = await self._redis.keys(pattern)
            if keys:
                await self._redis.delete(*keys)
        except Exception as e:
            logger.warning(f"⚠️ Redis delete_pattern操作失败: {e}")

    async def exists(self, key: str) -> bool:
        if not self._enabled or not self._redis:
            return False
        try:
            return await self._redis.exists(key) > 0
        except Exception as e:
            logger.warning(f"⚠️ Redis exists操作失败: {e}")
            return False

    # 新增方法：支持Redis有序集合操作
    async def zadd(self, key: str, score: float, member: str) -> None:
        if not self._enabled or not self._redis:
            return
        try:
            await self._redis.zadd(key, {member: score})
        except Exception as e:
            logger.warning(f"⚠️ Redis zadd操作失败: {e}")

    async def zrevrange(self, key: str, start: int, stop: int, withscores: bool = False) -> Any:
        if not self._enabled or not self._redis:
            return []
        try:
            return await self._redis.zrevrange(key, start, stop, withscores=withscores)
        except Exception as e:
            logger.warning(f"⚠️ Redis zrevrange操作失败: {e}")
            return []

    async def zrevrank(self, key: str, member: str) -> Optional[int]:
        if not self._enabled or not self._redis:
            return None
        try:
            return await self._redis.zrevrank(key, member)
        except Exception as e:
            logger.warning(f"⚠️ Redis zrevrank操作失败: {e}")
            return None

    async def zcard(self, key: str) -> int:
        if not self._enabled or not self._redis:
            return 0
        try:
            return await self._redis.zcard(key)
        except Exception as e:
            logger.warning(f"⚠️ Redis zcard操作失败: {e}")
            return 0


cache_manager = CacheManager()