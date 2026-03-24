import json
import logging
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class CacheService:
    """缓存服务 - 支持 Redis 和内存缓存"""
    
    def __init__(self, redis_url: str = None):
        self.redis_client = None
        self.memory_cache = {}
        self._use_redis = False
        
        if redis_url:
            try:
                import redis
                self.redis_client = redis.from_url(redis_url)
                self.redis_client.ping()
                self._use_redis = True
                logger.info("Redis 缓存已连接")
            except Exception as e:
                logger.warning(f"Redis 连接失败，使用内存缓存: {e}")
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        try:
            if self._use_redis:
                value = self.redis_client.get(key)
                if value:
                    return json.loads(value)
            else:
                cache_item = self.memory_cache.get(key)
                if cache_item and cache_item.get('expires_at') > datetime.utcnow():
                    return cache_item.get('data')
        except Exception as e:
            logger.error(f"获取缓存失败: {e}")
        return None
    
    def set(self, key: str, value: Any, ttl: int = 60):
        """设置缓存"""
        try:
            if self._use_redis:
                self.redis_client.setex(key, ttl, json.dumps(value, default=str))
            else:
                from datetime import timedelta
                self.memory_cache[key] = {
                    'data': value,
                    'expires_at': datetime.utcnow() + timedelta(seconds=ttl)
                }
        except Exception as e:
            logger.error(f"设置缓存失败: {e}")
    
    def delete(self, key: str):
        """删除缓存"""
        try:
            if self._use_redis:
                self.redis_client.delete(key)
            else:
                self.memory_cache.pop(key, None)
        except Exception as e:
            logger.error(f"删除缓存失败: {e}")
    
    def clear_all(self):
        """清除所有缓存"""
        try:
            if self._use_redis:
                self.redis_client.flushdb()
            else:
                self.memory_cache.clear()
        except Exception as e:
            logger.error(f"清除缓存失败: {e}")
