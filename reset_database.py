import asyncio
import logging
from database import Database, db
from database.update import DatabaseUpdate
from database.test.data_generator import TestDataGenerator
from utils.logging import configure_logging

# 设置日志
configure_logging()
logger = logging.getLogger(__name__)

async def reset_and_generate_data():
    """重置数据库并生成测试数据"""
    try:
        logger.info("🚀 开始重置数据库...")
        
        # 确保数据库连接已建立
        if db.pool is None:
            await db.connect()
        
        try:
            # 1. 重置所有表
            update_manager = DatabaseUpdate(db)
            success = await update_manager.reset_all_tables()
            
            if not success:
                logger.error("❌ 数据库重置失败")
                return
            
            logger.info("✅ 数据库表重置成功")
            
            # 2. 生成测试数据
            logger.info("📊 开始生成测试数据...")
            data_generator = TestDataGenerator(db)
            
            # 生成完整的测试数据 (user01~user100)
            result = await data_generator.generate_test_data(user_count=100)
            logger.info(f"👥 生成了 {result['user_count']} 个用户")
            logger.info(f"📝 生成了 {result['post_count']} 个帖子")
            
            logger.info("🎉 所有测试数据生成完成！")
            
        finally:
            # 关闭数据库连接
            await db.close()
            logger.info("🔌 数据库连接已关闭")
            
    except Exception as e:
        logger.error(f"❌ 操作失败: {e}", exc_info=True)

if __name__ == "__main__":
    asyncio.run(reset_and_generate_data())
