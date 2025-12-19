import asyncio
import logging
from database import db, init_database
from services.auth_service import auth_service
from utils.password import hash_password, verify_password

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def debug_auth_flow():
    """调试注册和登录流程"""
    logger.info("=== 开始调试注册和登录流程 ===")
    
    # 测试用的用户名和密码
    test_username = "debuguser"
    test_password = "password123"
    
    try:
        # 初始化数据库
        logger.info("初始化数据库连接...")
        await init_database()
        
        # 清理测试用户
        logger.info(f"检查用户 {test_username} 是否存在...")
        existing_user = await db.fetchone("SELECT * FROM users WHERE username = %s", (test_username,))
        if existing_user:
            logger.info(f"删除已存在的用户 {test_username}")
            await db.execute("DELETE FROM users WHERE username = %s", (test_username,))
        
        # 1. 手动测试密码哈希生成
        logger.info("\n1. 手动测试密码哈希生成:")
        manual_hash = hash_password(test_password)
        logger.info(f"密码: {test_password}")
        logger.info(f"手动生成的哈希: {manual_hash}")
        logger.info(f"哈希长度: {len(manual_hash)}")
        
        # 2. 测试注册流程
        logger.info("\n2. 测试注册流程:")
        result = await auth_service.register(
            username=test_username,
            password=test_password,
            confirm_password=test_password,
            captcha="test"
        )
        
        if result['success']:
            logger.info("注册成功")
            user_id = result['user']['id']
            
            # 3. 检查数据库中的用户信息
            logger.info("\n3. 检查数据库中的用户信息:")
            db_user = await db.fetchone("SELECT * FROM users WHERE id = %s", (user_id,))
            logger.info(f"用户ID: {db_user['id']}")
            logger.info(f"用户名: {db_user['username']}")
            logger.info(f"数据库中的哈希: {db_user['password_hash']}")
            logger.info(f"哈希长度: {len(db_user['password_hash'])}")
            
            # 4. 比较手动生成的哈希和数据库中的哈希
            logger.info("\n4. 比较哈希值:")
            logger.info(f"手动生成哈希: {manual_hash}")
            logger.info(f"数据库存储哈希: {db_user['password_hash']}")
            logger.info(f"哈希是否相同: {manual_hash == db_user['password_hash']}")
            
            # 5. 手动测试密码验证
            logger.info("\n5. 手动测试密码验证:")
            is_valid = verify_password(test_password, db_user['password_hash'])
            logger.info(f"密码验证结果: {is_valid}")
            
            # 6. 测试登录流程
            logger.info("\n6. 测试登录流程:")
            try:
                login_result = await auth_service.login(test_username, test_password)
                logger.info(f"登录成功: {login_result['username']}")
            except Exception as e:
                logger.error(f"登录失败: {str(e)}")
                
                # 7. 深入调试登录过程
                logger.info("\n7. 深入调试登录过程:")
                # 模拟login函数的过程
                user = await db.fetchone("SELECT * FROM users WHERE username = %s", (test_username,))
                logger.info(f"查询到的用户: {user['username']}")
                logger.info(f"密码哈希: {user['password_hash']}")
                
                # 验证密码
                verify_result = verify_password(test_password, user['password_hash'])
                logger.info(f"密码验证结果: {verify_result}")
                
                # 尝试用手动生成的哈希验证
                manual_verify = verify_password(test_password, manual_hash)
                logger.info(f"手动哈希验证结果: {manual_verify}")
                
        else:
            logger.error(f"注册失败: {result['errors']}")
            
    except Exception as e:
        logger.error(f"调试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # 关闭数据库连接
        logger.info("\n关闭数据库连接...")
        await db.close()

if __name__ == "__main__":
    asyncio.run(debug_auth_flow())
