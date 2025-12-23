import asyncio
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath('.'))

from services.auth_service import auth_service
from database import init_database, close_database

async def test_register():
    # 测试用的注册数据
    username = "testuser"
    email = "2790160255@qq.com"  # 这个邮箱已存在
    password = "123456"
    confirm_password = "123456"
    captcha = "1234"

    print(f"测试注册：username={username}, email={email}")
    
    try:
        # 直接调用auth_service的register方法
        result = await auth_service.register(username, email, password, confirm_password, captcha)
        print(f"注册结果: {result}")
        
        if not result['success']:
            if '邮箱已被注册' in result['errors']:
                print("✅ 测试通过：重复邮箱被正确拦截")
                return True
            else:
                print(f"❌ 测试失败：返回了错误信息，但不是预期的'邮箱已被注册'")
                print(f"错误信息：{result['errors']}")
                return False
        else:
            print("❌ 测试失败：注册成功了，但这是一个已存在的邮箱")
            return False
    except Exception as e:
        print(f"❌ 测试失败：发生异常: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    try:
        # 初始化数据库
        print("初始化数据库...")
        await init_database()
        print("数据库初始化完成")
        
        # 运行测试
        await test_register()
    finally:
        # 关闭数据库连接
        print("关闭数据库连接...")
        await close_database()
        print("数据库连接已关闭")

if __name__ == "__main__":
    asyncio.run(main())
