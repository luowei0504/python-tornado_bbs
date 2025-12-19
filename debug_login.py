import asyncio
import logging
from database import db, init_database
from utils.password import hash_password, verify_password

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def debug_login():
    """调试登录问题"""
    logger.info("=== 开始调试登录问题 ===")
    
    test_username = "testuser1"
    test_password = "password123"
    
    try:
        # 初始化数据库
        await init_database()
        
        # 1. 检查用户是否存在
        logger.info(f"1. 检查用户 {test_username} 是否存在...")
        user = await db.fetchone("SELECT * FROM users WHERE username = %s", (test_username,))
        if not user:
            logger.error("用户不存在!")
            return
        
        logger.info(f"用户存在: ID = {user['id']}, 用户名 = {user['username']}")
        logger.info(f"密码哈希: {user['password_hash']}")
        logger.info(f"创建时间: {user['created_at']}")
        
        # 2. 检查密码验证
        logger.info(f"\n2. 验证密码 '{test_password}'...")
        hashed_password = user['password_hash']
        is_password_correct = verify_password(test_password, hashed_password)
        
        if is_password_correct:
            logger.info("✓ 密码验证成功!")
        else:
            logger.error("✗ 密码验证失败!")
            
            # 调试：重新生成哈希并比较
            logger.info("\n调试信息:")
            logger.info(f"输入密码: {test_password}")
            logger.info(f"数据库中的哈希: {hashed_password}")
            logger.info(f"重新生成的哈希: {hash_password(test_password)}")
            
            # 检查哈希格式
            if hashed_password.startswith('$2b$') or hashed_password.startswith('$2a$'):
                logger.info("哈希格式：bcrypt")
            else:
                logger.info("哈希格式：未知")
        
        # 3. 测试直接登录
        logger.info(f"\n3. 测试直接登录...")
        from services.auth_service import auth_service
        try:
            login_result = await auth_service.login(test_username, test_password)
            logger.info("✓ 登录成功!")
            logger.info(f"登录结果: {login_result}")
        except Exception as e:
            logger.error(f"✗ 登录失败: {str(e)}")
            import traceback
            traceback.print_exc()
            
    except Exception as e:
        logger.error(f"调试过程中发生异常: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # 关闭数据库
        await db.close()

if __name__ == "__main__":
    asyncio.run(debug_login())
