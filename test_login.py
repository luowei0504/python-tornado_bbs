import asyncio
import logging
from services.auth_service import auth_service
from database import init_database

# 设置日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_login():
    try:
        logger.info("=== 开始登录测试 ===")
        
        # 初始化数据库连接
        await init_database()
        logger.info("数据库初始化完成")
        
        # 测试登录功能
        username = "test5d2bd"
        password = "123456"
        
        logger.info(f"尝试登录用户: {username}")
        user = await auth_service.login(username, password)
        logger.info(f"登录成功！用户信息: {user}")
        
        # 测试登录失败情况
        logger.info("\n=== 测试登录失败情况 ===")
        
        # 错误的密码
        try:
            logger.info("尝试使用错误密码登录...")
            await auth_service.login(username, "wrong_password")
            logger.error("预期的登录失败没有发生")
        except Exception as e:
            logger.info(f"登录失败(预期): {e}")
            
        # 不存在的用户
        try:
            logger.info("尝试使用不存在的用户登录...")
            await auth_service.login("nonexistent", "password")
            logger.error("预期的登录失败没有发生")
        except Exception as e:
            logger.info(f"登录失败(预期): {e}")
            
        logger.info("\n=== 登录测试完成 ===")
        
    except Exception as e:
        logger.error(f"测试过程中发生错误: {e}", exc_info=True)

if __name__ == "__main__":
    asyncio.run(test_login())
