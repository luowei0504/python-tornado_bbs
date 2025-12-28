import re
from typing import Dict, Any, Optional
from database import db
from utils.password import hash_password, verify_password
from utils.logging import get_user_logger

# 获取用户操作日志器
user_logger = get_user_logger()

# 自定义认证异常类，替代multiprocessing的AuthenticationError
class AuthenticationError(Exception):
    pass

# 登录验证服务
class AuthService:
    # 验证用户名密码(如果验证成功，需要更新登录状态)
    async def login(self, username: str, password: str) -> Dict[str, Any]:
        # 查询用户
        user = await db.fetchone("SELECT * FROM users WHERE username = %s", (username,))
        # 验证用户是否存在
        if not user:
            user_logger.warning(f"用户登录失败：用户名 {username} 不存在")
            raise AuthenticationError("用户名不存在，请注册！")
        # 验证密码和用户状态-verify_password为哈希验证
        if not verify_password(password, user['password_hash']):
            user_logger.warning(f"用户登录失败：用户名 {username} 密码错误")
            raise AuthenticationError("用户名或密码错误")
        
        # 检查用户是否已注销
        from database.models import UserStatus
        if user['status'] == UserStatus.DELETED.value:
            user_logger.warning(f"用户登录失败：用户名 {username} 账号已注销")
            raise AuthenticationError("该账号已注销，无法登录")

        # 更新登录状态
        await self.update_login_stats(user['id'])
        
        user_logger.info(f"用户登录成功：用户名 {username}，用户ID {user['id']}")

        return user
    
    # 更新登录状态(给本类使用)
    async def update_login_stats(self, user_id: int) -> None:
        # 更新表数据 last_login_time(最近登录时间), updated_at(表更新时间)
        await db.execute("UPDATE users SET last_login_time = NOW(), updated_at = NOW() WHERE id = %s", (user_id,))
    
    # 验证用户名格式
    def _validate_username(self, username: str) -> Optional[str]:
        if not username:
            return '用户名不能为空'
        if len(username) > 10:
            return '用户名长度不能超过10个字符'
        if not username.isalnum():
            return '用户名只能包含字母和数字'
        return None
    
    # 验证邮箱格式
    def _validate_email(self, email: str) -> Optional[str]:
        if not email:
            return '邮箱不能为空'
        if not re.match(r'^\d+@[a-zA-Z]+\.com$', email):
            return '邮箱格式不正确，必须为数字@英文.com格式'
        return None
    
    # 验证密码格式
    def _validate_password(self, password: str) -> Optional[str]:
        if not password:
            return '密码不能为空'
        if len(password) < 6 or len(password) > 20:
            return '密码长度必须在6-20个字符之间'
        if not password.isalnum():
            return '密码只能包含字母和数字'
        return None
    
    # 验证确认密码
    def _validate_confirm_password(self, password: str, confirm_password: str) -> Optional[str]:
        if not confirm_password:
            return '请确认密码'
        if password != confirm_password:
            return '两次输入的密码不一致'
        return None
    
    # 验证验证码
    def _validate_captcha(self, captcha: str) -> Optional[str]:
        if not captcha:
            return '请输入验证码'
        return None
    
    # 检查用户名和邮箱是否已存在
    async def _check_user_exists(self, username: str, email: str) -> Dict[str, str]:
        # 合并查询，减少数据库交互
        result = await db.fetchone(
            "SELECT "
            "    EXISTS(SELECT 1 FROM users WHERE username = %s) as username_exists, "
            "    EXISTS(SELECT 1 FROM users WHERE email = %s) as email_exists "
            "WHERE "
            "    EXISTS(SELECT 1 FROM users WHERE username = %s OR email = %s)",
            (username, email, username, email)
        )
        
        errors = {}
        if result and result['username_exists']:
            errors['username'] = '用户名已存在'
        if result and result['email_exists']:
            errors['email'] = '邮箱已被注册'
        
        return errors
    
    # 注册用户
    async def register(self, username: str, email: str, password: str, confirm_password: str, captcha: str) -> Dict[str, Any]:
        errors = []
        # 验证表单字段
        if error := self._validate_username(username):
            errors.append(error)
        if error := self._validate_email(email):
            errors.append(error)
        if error := self._validate_password(password):
            errors.append(error)
        if error := self._validate_confirm_password(password, confirm_password):
            errors.append(error)
        if error := self._validate_captcha(captcha):
            errors.append(error)
        # 检查用户名和邮箱是否已存在
        if not errors:
            exists_errors = await self._check_user_exists(username, email)
            if exists_errors:
                errors.extend(exists_errors.values())
        if errors:
            user_logger.warning(f"用户注册失败：用户名 {username}，错误信息：{', '.join(errors)}")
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
            
            user_logger.info(f"用户注册成功：用户名 {username}，邮箱 {email}，用户ID {user_id}")
            
            return {'success': True, 'user': new_user}
        except Exception as e:
            error_msg = f'注册失败: {str(e)}'
            user_logger.error(f"用户注册失败：用户名 {username}，邮箱 {email}，错误：{error_msg}")
            return {'success': False, 'errors': [error_msg]}

#创建实例
auth_service = AuthService()
