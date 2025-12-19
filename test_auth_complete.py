import asyncio
import logging
from services.auth_service import auth_service
from database import db

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_registration():
    """测试用户注册功能"""
    logger.info("=== 开始测试注册功能 ===")
    
    # 测试用的用户名和密码
    test_username = "testuser1"
    test_password = "password123"
    
    # 先检查是否已存在该用户
    existing_user = await db.fetchone("SELECT * FROM users WHERE username = %s", (test_username,))
    if existing_user:
        logger.info(f"用户 {test_username} 已存在，先删除")
        await db.execute("DELETE FROM users WHERE username = %s", (test_username,))
    
    # 测试1: 正常注册
    logger.info("\n测试1: 正常注册")
    result = await auth_service.register(
        username=test_username,
        password=test_password,
        confirm_password=test_password,
        captcha="test"
    )
    logger.info(f"注册结果: {result}")
    
    if result['success']:
        logger.info("✓ 正常注册测试通过")
    else:
        logger.error("✗ 正常注册测试失败: %s", result['errors'])
        return False
    
    # 测试2: 密码不一致
    logger.info("\n测试2: 密码不一致")
    result = await auth_service.register(
        username="testuser2",
        password=test_password,
        confirm_password="differentpassword",
        captcha="test"
    )
    logger.info(f"注册结果: {result}")
    
    if not result['success'] and '两次输入的密码不一致' in result['errors']:
        logger.info("✓ 密码不一致测试通过")
    else:
        logger.error("✗ 密码不一致测试失败")
    
    # 测试3: 用户名已存在
    logger.info("\n测试3: 用户名已存在")
    result = await auth_service.register(
        username=test_username,
        password=test_password,
        confirm_password=test_password,
        captcha="test"
    )
    logger.info(f"注册结果: {result}")
    
    if not result['success'] and '用户名已存在' in result['errors']:
        logger.info("✓ 用户名已存在测试通过")
    else:
        logger.error("✗ 用户名已存在测试失败")
    
    return True

async def test_login():
    """测试用户登录功能"""
    logger.info("\n=== 开始测试登录功能 ===")
    
    test_username = "testuser1"
    test_password = "password123"
    
    # 测试1: 正常登录
    logger.info("\n测试1: 正常登录")
    try:
        # 添加调试信息：检查用户是否存在
        logger.info(f"调试：检查用户 {test_username} 是否存在...")
        user_before_login = await db.fetchone("SELECT * FROM users WHERE username = %s", (test_username,))
        if user_before_login:
            logger.info(f"调试：用户存在，ID = {user_before_login['id']}")
        else:
            logger.info("调试：用户不存在")
            
        user = await auth_service.login(test_username, test_password)
        logger.info(f"登录成功: 用户ID = {user['id']}, 用户名 = {user['username']}")
        logger.info("✓ 正常登录测试通过")
        
        # 验证last_login_time是否已更新
        updated_user = await db.fetchone("SELECT last_login_time FROM users WHERE id = %s", (user['id'],))
        if updated_user['last_login_time']:
            logger.info("✓ last_login_time 已成功更新")
        else:
            logger.error("✗ last_login_time 未更新")
            
    except Exception as e:
        logger.error("✗ 正常登录测试失败: %s", str(e))
        import traceback
        traceback.print_exc()
        return False
    
    # 测试2: 密码错误
    logger.info("\n测试2: 密码错误")
    try:
        user = await auth_service.login(test_username, "wrongpassword")
        logger.error("✗ 密码错误测试失败: 应该抛出异常")
    except Exception as e:
        logger.info(f"✓ 密码错误测试通过: {str(e)}")
    
    # 测试3: 用户不存在
    logger.info("\n测试3: 用户不存在")
    try:
        user = await auth_service.login("nonexistentuser", test_password)
        logger.error("✗ 用户不存在测试失败: 应该抛出异常")
    except Exception as e:
        logger.info(f"✓ 用户不存在测试通过: {str(e)}")
    
    return True

async def test_edge_cases():
    """测试边界情况"""
    logger.info("\n=== 开始测试边界情况 ===")
    
    # 测试1: 空用户名
    logger.info("\n测试1: 空用户名")
    result = await auth_service.register(
        username="",
        password="password123",
        confirm_password="password123",
        captcha="test"
    )
    if not result['success'] and '用户名不能为空' in result['errors']:
        logger.info("✓ 空用户名测试通过")
    else:
        logger.error("✗ 空用户名测试失败")
    
    # 测试2: 空密码
    logger.info("\n测试2: 空密码")
    result = await auth_service.register(
        username="testuser3",
        password="",
        confirm_password="",
        captcha="test"
    )
    if not result['success'] and '密码不能为空' in result['errors']:
        logger.info("✓ 空密码测试通过")
    else:
        logger.error("✗ 空密码测试失败")
    
    # 测试3: 密码长度不足
    logger.info("\n测试3: 密码长度不足")
    result = await auth_service.register(
        username="testuser4",
        password="12345",
        confirm_password="12345",
        captcha="test"
    )
    if not result['success'] and '密码长度必须在6-20个字符之间' in result['errors']:
        logger.info("✓ 密码长度不足测试通过")
    else:
        logger.error("✗ 密码长度不足测试失败")
    
    return True

async def main():
    """主测试函数"""
    logger.info("=== 开始完整的注册和登录功能测试 ===")
    
    try:
        # 初始化数据库连接
        logger.info("初始化数据库连接...")
        from database import init_database
        await init_database()  # 初始化数据库连接和表结构
        
        # 运行测试
        registration_success = await test_registration()
        login_success = await test_login()
        edge_cases_success = await test_edge_cases()
        
        logger.info("\n=== 测试总结 ===")
        logger.info(f"注册测试: {'通过' if registration_success else '失败'}")
        logger.info(f"登录测试: {'通过' if login_success else '失败'}")
        logger.info(f"边界情况测试: {'通过' if edge_cases_success else '失败'}")
        
        if registration_success and login_success and edge_cases_success:
            logger.info("\n✓ 所有测试通过！")
        else:
            logger.error("\n✗ 部分测试失败！")
            
    except Exception as e:
        logger.error("测试过程中发生异常: %s", str(e))
        import traceback
        traceback.print_exc()
    finally:
        # 关闭数据库连接
        logger.info("\n关闭数据库连接...")
        await db.close()

if __name__ == "__main__":
    asyncio.run(main())
