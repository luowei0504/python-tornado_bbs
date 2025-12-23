import asyncio
import aiohttp
import json

async def test_register():
    # 测试用的注册数据
    test_data = {
        "username": "testuser123",
        "email": "2790160255@qq.com",  # 这个邮箱已存在
        "password": "123456",
        "confirm_password": "123456",
        "captcha": "1234"  # 这里使用固定的验证码，实际测试时需要先获取有效的验证码
    }

    async with aiohttp.ClientSession() as session:
        # 首先获取有效的验证码
        try:
            async with session.get('http://localhost:8888/api/captcha') as captcha_resp:
                captcha_data = await captcha_resp.json()
                if captcha_data.get('captcha_image'):
                    print("获取验证码成功")
                    # 注意：这里只是模拟测试，实际验证码需要从响应中提取并正确传递
        except Exception as e:
            print(f"获取验证码失败: {e}")

        # 测试重复邮箱注册
        try:
            async with session.post('http://localhost:8888/register', data=test_data) as resp:
                html_content = await resp.text()
                print(f"注册请求状态码: {resp.status}")
                
                # 检查响应中是否包含预期的错误信息
                if "邮箱已被注册" in html_content:
                    print("✅ 测试通过：重复邮箱被正确拦截")
                elif "验证码错误" in html_content:
                    print("⚠️  验证码错误，需要获取有效的验证码")
                else:
                    print("❌ 测试失败：重复邮箱未被拦截")
                    # 打印部分响应内容用于调试
                    print(html_content[:500])
        except Exception as e:
            print(f"注册请求失败: {e}")

if __name__ == "__main__":
    asyncio.run(test_register())
