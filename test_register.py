import asyncio
import logging
from services.auth_service import auth_service
from database import init_database
from database import db

# 设置日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_register():
    try:
        logger.info("=== 开始注册测试 ===")
        
        # 初始化数据库连接
        await init_database()
        logger.info("数据库初始化完成")
        
        # 生成一个唯一的测试用户名（只包含字母和数字，符合10个字符限制）
        import uuid
        test_username = f"test{uuid.uuid4().hex[:5]}"
        test_password = "123456"
        
        logger.info(f"\n=== 测试正常注册流程 ===")
        logger.info(f"尝试注册用户: {test_username}")
        
        # 正常注册
        register_result = await auth_service.register(
            username=test_username,
            password=test_password,
            confirm_password=test_password,
            captcha="test"
        )
        
        if register_result['success']:
            logger.info(f"注册成功！用户信息: {register_result['user']}")
            
            # 验证用户是否已存在于数据库
            user = await db.fetchone("SELECT * FROM users WHERE username = %s", (test_username,))
            if user:
                logger.info(f"数据库验证成功，用户已存在: {user['username']} (ID: {user['id']})")
            else:
                logger.error("数据库中未找到新注册的用户")
        else:
            logger.error(f"注册失败: {register_result['errors']}")
        
        logger.info("\n=== 测试注册失败情况 ===")
        
        # 用户名已存在
        logger.info("尝试使用已存在的用户名注册...")
        result = await auth_service.register(
            username=test_username,
            password=test_password,
            confirm_password=test_password,
            captcha="test"
        )
        if not result['success'] and '用户名已存在' in result['errors']:
            logger.info(f"注册失败(预期): {result['errors']}")
        else:
            logger.error("预期的注册失败没有发生")
        
        # 密码长度不足
        try:
            logger.info("尝试使用过短的密码注册...")
            result = await auth_service.register(
                username="shortpass",
                password="123",
                confirm_password="123",
                captcha="test"
            )
            if not result['success'] and '密码长度必须在6-20个字符之间' in result['errors']:
                logger.info(f"注册失败(预期): {result['errors']}")
            else:
                logger.error("预期的密码长度验证失败没有发生")
        except Exception as e:
            logger.info(f"注册失败(预期): {e}")
        
        # 密码和确认密码不匹配
        try:
            logger.info("尝试使用不匹配的密码注册...")
            result = await auth_service.register(
                username="mismatchpass",
                password="123456",
                confirm_password="654321",
                captcha="test"
            )
            if not result['success'] and '两次输入的密码不一致' in result['errors']:
                logger.info(f"注册失败(预期): {result['errors']}")
            else:
                logger.error("预期的密码不匹配验证失败没有发生")
        except Exception as e:
            logger.info(f"注册失败(预期): {e}")
        
        logger.info("\n=== 注册测试完成 ===")
        
    except Exception as e:
        logger.error(f"测试过程中发生错误: {e}", exc_info=True)

if __name__ == "__main__":
    asyncio.run(test_register())
