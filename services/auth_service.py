
from multiprocessing import AuthenticationError
from database import db
from typing import Dict, Any
from utils.password import hash_password, verify_password

# 登录验证
class AuthService:
    # 验证用户名密码
    async def login(self, username, password):

        user = await db.fetchone("SELECT * FROM users WHERE username = %s", (username,))
        if not user or not verify_password(password, user['password_hash']):
            raise AuthenticationError("用户名或密码错误")

        # 更新登录状态
        await self.update_login_stats(user['id'])

        return user
    
    # 更新登录状态
    async def update_login_stats(self, user_id):
        # 实际项目中可能需要更新登录时间、登录次数等
        await db.execute("UPDATE users SET last_login_time = NOW() WHERE id = %s", (user_id,))
    
    # 注册用户
    async def register(self, username: str, password: str, confirm_password: str, captcha: str) -> Dict[str, Any]:
        print(f"\n=== 开始注册流程 ===")
        print(f"用户名: {username}, 密码: {password}, 确认密码: {confirm_password}, 验证码: {captcha}")
        # 表单验证
        errors = []
        
        print(f"开始表单验证...")
        # 验证用户名
        if not username:
            errors.append('用户名不能为空')
        elif len(username) > 10:
            errors.append('用户名长度不能超过10个字符')
        elif not username.isalnum():
            errors.append('用户名只能包含字母和数字')
        
        # 验证密码
        if not password:
            errors.append('密码不能为空')
        elif len(password) < 6 or len(password) > 20:
            errors.append('密码长度必须在6-20个字符之间')
        elif not password.isalnum():
            errors.append('密码只能包含字母和数字')
        
        # 验证确认密码
        if not confirm_password:
            errors.append('请确认密码')
        elif password != confirm_password:
            errors.append('两次输入的密码不一致')
        
        # 验证验证码
        if not captcha:
            errors.append('请输入验证码')
        
        print(f"表单验证完成，错误信息: {errors}")
        if errors:
            return {'success': False, 'errors': errors}
        
        # 检查用户名是否已存在
        existing_user = await db.fetchone("SELECT * FROM users WHERE username = %s", (username,))
        print(f"检查用户名 {username} 是否存在: {existing_user}")
        if existing_user:
            return {'success': False, 'errors': ['用户名已存在']}
        
        # 生成密码哈希
        password_hash = hash_password(password)
        
        # 创建用户
        try:
            print(f"尝试插入用户: {username}")
            # 使用execute_in_transaction来获取lastrowid
            user_id = await db.execute_in_transaction(
                "INSERT INTO users (username, password_hash, created_at) VALUES (%s, %s, NOW())",
                (username, password_hash)
            )
            print(f"插入结果: user_id = {user_id}")
            
            # 直接返回包含用户名和user_id的字典，避免查询数据库
            new_user = {'id': user_id, 'username': username}
            print(f"新用户信息: {new_user}")
            
            return {'success': True, 'user': new_user}
        except Exception as e:
            print(f"注册异常: {str(e)}")
            return {'success': False, 'errors': [f'注册失败: {str(e)}']}
