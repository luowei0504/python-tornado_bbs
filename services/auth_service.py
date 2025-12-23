
import re
from multiprocessing import AuthenticationError
from database import db
from typing import Dict, Any
from utils.password import hash_password, verify_password

# 登录验证
class AuthService:

    # 验证用户名密码(如果验证成功，需要更新登录状态)
    async def login(self, username, password):
        # 查询用户
        user = await db.fetchone("SELECT * FROM users WHERE username = %s", (username,))
        # 验证用户是否存在
        if not user:
            raise AuthenticationError("用户名不存在，请注册！")
        # 验证密码和用户状态
        if not verify_password(password, user['password_hash']):
            raise AuthenticationError("用户名或密码错误")
        
        # 检查用户是否已注销
        from database.models import UserStatus
        if user['status'] == UserStatus.DELETED.value:
            raise AuthenticationError("该账号已注销，无法登录")

        # 更新登录状态
        await self.update_login_stats(user['id'])

        return user
    
    # 更新登录状态(给本类使用)
    async def update_login_stats(self, user_id):
        # 更新表数据 last_login_time(最近登录时间), updated_at(表更新时间)
        await db.execute("UPDATE users SET last_login_time = NOW(), updated_at = NOW() WHERE id = %s", (user_id,))
    
    # 注册用户
    async def register(self, username: str, email: str, password: str, confirm_password: str, captcha: str) -> Dict[str, Any]:
        # 表单验证
        errors = []
        # 验证用户名 - 基本格式验证
        if not username:
            errors.append('用户名不能为空')
        elif len(username) > 10:
            errors.append('用户名长度不能超过10个字符')
        elif not username.isalnum():
            errors.append('用户名只能包含字母和数字')
        #elif not re.match(r'^[\u4e00-\u9fa5a-zA-Z0-9_]+$', username):
        #errors.append('用户名只能包含汉字、字母、数字和下划线')
        
        # 验证邮箱
        if not email:
            errors.append('邮箱不能为空')
        elif not re.match(r'^\d+@[a-zA-Z]+\.com$', email):
            errors.append('邮箱格式不正确，必须为数字@英文.com格式')
        
        # 验证用户名-是否已存在
        if not errors:
            existing_user = await db.fetchone("SELECT * FROM users WHERE username = %s", (username,))
            if existing_user:
                errors.append('用户名已存在')
                return {'success': False, 'errors': errors}
        
        # 验证邮箱-是否已存在
        if not errors:
            existing_email = await db.fetchone("SELECT * FROM users WHERE email = %s", (email,))
            if existing_email:
                errors.append('邮箱已被注册')
                return {'success': False, 'errors': errors}
        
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
        # 注意：验证码的实际验证应该在RegisterHandler中完成，这里只做基本检查
        
        if errors:
            return {'success': False, 'errors': errors}
        
        # 生成密码哈希
        password_hash = hash_password(password)
        
        # 创建用户
        try:
            # 使用事务进行插入操作来确保数据一致性
            user_id = await db.execute_in_transaction(
                "INSERT INTO users (username, email, password_hash, created_at) VALUES (%s, %s, %s, NOW())",
                (username, email, password_hash)
            )
            
            # 直接返回包含用户名和user_id的字典，避免查询数据库
            new_user = {'id': user_id, 'username': username}
            
            return {'success': True, 'user': new_user}
        except Exception as e:
            return {'success': False, 'errors': [f'注册失败: {str(e)}']}

#创建实例
auth_service = AuthService()
