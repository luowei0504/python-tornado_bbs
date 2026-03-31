from services.auth_service import AuthenticationError
from handlers.base import BaseHandler
from services.auth_service import auth_service
from utils.captcha import captcha_service
from utils.logging import get_user_logger

# 获取用户操作日志器
user_logger = get_user_logger()

# 登录处理器
class LoginHandler(BaseHandler):
    def get(self):
        # 获取表单数据和消息参数
        form_data = {
            'username': self.get_argument('username', '')
        }
        
        messages = []
        error = self.get_argument('error', '')
        success = self.get_argument('success', '')
        
        # 注册成功后传递的信息
        success_username = self.get_argument('success_username', None)
        
        # 构建消息列表
        if error:
            messages.append(('error', error))
        elif success and not success_username:
            messages.append(('success', '登录成功'))

        self.render(
            'auth/login.html',
            form_data=form_data,
            messages=messages,
            success_username=success_username,
            user_id=None
        )
    async def post(self):
        # 处理登录请求
        username = self.get_argument('username')
        password = self.get_argument('password')

        # 调用service层进行登录验证
        try:
            user = await auth_service.login(username, password)
            self.set_secure_cookie("user_id", str(user['id']))
            self.redirect('/')
        except AuthenticationError as e:
            # 登录失败时，返回登录页面并显示错误信息
            self.render(
                'auth/login.html',
                form_data={'username': username},
                messages=[('error', str(e))],
                success_username=None,
                user_id=None
            )

# 注册处理器
class RegisterHandler(BaseHandler):
    def get(self):
        # 生成验证码并渲染注册页面
        captcha_text = captcha_service.generate_captcha_text()
        image_bytes, _ = captcha_service.generate_captcha_image(captcha_text)
        captcha_base64 = captcha_service.captcha_to_base64(image_bytes)
        
        # 将验证码文本存储在cookie中（有效期5分钟）
        self.set_secure_cookie("captcha_text", captcha_text, expires_days=0, max_age=300)
        
        # 获取表单数据和错误参数
        form_data = {
            'username': self.get_argument('username', ''),
            'email': self.get_argument('email', ''),
            'captcha': ''  # 验证码每次都清空
        }

        # 处理消息和错误
        messages = []
        error_messages = []
        error = self.get_argument('error', '')
        success = self.get_argument('success', '')
        captcha_error = self.get_argument('captcha_error', '')
        if error:
            messages.append(('error', error))
        elif success:
            messages.append(('success', '注册成功，请登录'))
        if captcha_error:
            error_messages.append('验证码错误')
        self.render(
            'auth/register.html',
            form_data=form_data,
            messages=messages,
            error_messages=error_messages,
            captcha_image=captcha_base64
        )
    async def post(self):
        # 处理注册请求
        form_data = {
            'username': self.get_argument('username', ''),
            'email': self.get_argument('email', ''),
            'captcha': self.get_argument('captcha', '')
        }
        password = self.get_argument('password', '')
        confirm_password = self.get_argument('confirm_password', '')
        # 验证验证码
        stored_captcha = self.get_secure_cookie("captcha_text")
        if not stored_captcha:
            return await self._render_register_with_errors(form_data, ['验证码已过期，请重新获取'])
        stored_captcha = stored_captcha.decode('utf-8')
        is_valid = form_data['captcha'].upper() == stored_captcha.upper()
        if not is_valid:
            return await self._render_register_with_errors(form_data, ['验证码错误'])
        # 调用service层处理注册逻辑
        result = await auth_service.register(
            form_data['username'], 
            form_data['email'], 
            password, 
            confirm_password,
            form_data['captcha']
        )
        if not result['success']:
            return await self._render_register_with_errors(form_data, result['errors'])
        #注册成功后的处理
        self.clear_cookie("captcha_text")
        # 注册成功后重定向到登录页，并传递成功信息
        self.redirect(self.reverse_url('login') + f'?success=1&success_username={result["user"]["username"]}')
    async def _render_register_lwith_errors(self, form_data, error_messages):
        # 生成新验证码并渲染带有错误信息的注册页面
        captcha_text = captcha_service.generate_captcha_text()
        image_bytes, _ = captcha_service.generate_captcha_image(captcha_text)
        captcha_base64 = captcha_service.captcha_to_base64(image_bytes)
        
        self.set_secure_cookie("captcha_text", captcha_text, expires_days=0, max_age=300)
        
        self.render(
            'auth/register.html',
            form_data=form_data,
            messages=[],
            error_messages=error_messages,
            captcha_image=captcha_base64
        )

# 生成验证码图片
class CaptchaHandler(BaseHandler):
    def get(self):
        # 生成新的验证码
        captcha_text = captcha_service.generate_captcha_text()
        image_bytes, _ = captcha_service.generate_captcha_image(captcha_text)
        captcha_base64 = captcha_service.captcha_to_base64(image_bytes)
        
        # 将验证码文本存储在cookie中（有效期5分钟）
        self.set_secure_cookie("captcha_text", captcha_text, expires_days=0, max_age=300)
        
        # 返回JSON响应，包含新的验证码图片
        self.write({
            'captcha_image': captcha_base64
        })
        self.set_header('Content-Type', 'application/json')

# 退出登录
class LogoutHandler(BaseHandler):
    async def get(self):
        # 获取当前登录用户ID
        user_id = self.get_secure_cookie("user_id")
        if user_id:
            user_id = user_id.decode('utf-8')
            # 获取用户名
            from database import db
            user = await db.fetchone("SELECT username FROM users WHERE id = %s", (user_id,))
            username = user['username'] if user else "未知用户"
            user_logger.info(f"用户注销：用户名 {username}，用户ID {user_id}")
        else:
            user_logger.info(f"用户注销：未登录用户尝试注销")
        
        # 清除用户登录状态cookie
        self.clear_cookie("user_id")
        # 重定向到登录页面或首页
        self.redirect("/login")

