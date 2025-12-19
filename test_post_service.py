import asyncio
import logging
import traceback
from database import db
from services.post_service import PostService

# 设置日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_post_service():
    try:
        # 初始化数据库连接
        logger.info("正在初始化数据库连接...")
        await db.connect()
        
        # 测试PostService.get_hot_tags方法
        logger.info("正在测试PostService.get_hot_tags方法...")
        hot_tags = await PostService.get_hot_tags(limit=20)
        logger.info(f"PostService.get_hot_tags返回的标签: {hot_tags}")
        
        # 测试get_all_tags方法
        logger.info("正在测试db.query.get_all_tags方法...")
        all_tags = await db.query.get_all_tags()
        logger.info(f"db.query.get_all_tags返回的标签: {all_tags}")
        
    except Exception as e:
        logger.error(f"测试PostService时发生错误: {e}")
        logger.error(traceback.format_exc())
    finally:
        # 关闭数据库连接
        if db.pool:
            await db.close()

if __name__ == "__main__":
    asyncio.run(test_post_service())
