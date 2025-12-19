from multiprocessing import AuthenticationError
import tornado.web
from handlers.base import BaseHandler
from services.auth_service import auth_service
from utils.captcha import captcha_service


#登录
class LoginHandler(BaseHandler):
    def get(self):
        # 获取表单数据（如果有的话）
        username = self.get_argument('username', '')

        # 获取消息参数（如果有的话）
        messages = []

        # 只有当有错误或成功参数时才显示消息
        error = self.get_argument('error', '')
        success = self.get_argument('success', '')
        
        # 获取注册成功的信息
        success_username = self.get_argument('username', None)
        user_id = self.get_argument('user_id', None)

        if error:
            messages.append(('error', '用户名或密码错误'))
        elif success and not success_username:
            messages.append(('success', '登录成功'))

        self.render(
            'auth/login.html',
            form_data={'username': username},
            messages=messages,
            success_username=success_username,
            user_id=user_id
        )

    async def post(self):
        username = self.get_argument('username')
        password = self.get_argument('password')

        # 调用service层
        try:

            user = await auth_service.login(username, password)
            self.set_secure_cookie("user_id", str(user['id']))
            self.redirect('/')
        except AuthenticationError as e:
            # 登录失败时，确保传递所有必要的参数
            self.render(
                'auth/login.html',
                form_data={'user_id': ''},
                messages=[('error', str(e))],
                success_username=None,
                user_id=None,
                error=str(e)
            )

#注册
class RegisterHandler(BaseHandler):
    def get(self):
        # 生成验证码
        captcha_text = captcha_service.generate_captcha_text()
        image_bytes, _ = captcha_service.generate_captcha_image(captcha_text)
        captcha_base64 = captcha_service.captcha_to_base64(image_bytes)
        
        # 将验证码文本存储在cookie中（有效期5分钟）
        self.set_secure_cookie("captcha_text", captcha_text, expires_days=0, max_age=300)
        
        # 获取表单数据（如果有的话）
        form_data = {
            'username': self.get_argument('username', ''),
            'captcha': self.get_argument('captcha', ''),
        }

        # 初始化空消息列表
        messages = []
        error_messages = []
        
        # 只有当有相应参数时才显示消息
        error = self.get_argument('error', '')
        success = self.get_argument('success', '')
        captcha_error = self.get_argument('captcha_error', '')
        
        if error:
            if error == 'username_exists':
                messages.append(('error', '用户名已存在'))
            else:
                messages.append(('error', '注册失败'))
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
        username = self.get_argument('username', '')
        password = self.get_argument('password', '')
        confirm_password = self.get_argument('confirm_password', '')
        captcha = self.get_argument('captcha', '')
        
        # 临时跳过验证码验证，用于测试
        # stored_captcha = self.get_secure_cookie("captcha_text")
        # if not stored_captcha:
        #     # 如果没有找到验证码，重新生成
        #     self.redirect(self.reverse_url('register') + f'?username={username}&captcha_error=1')
        #     return
        #     
        # stored_captcha = stored_captcha.decode('utf-8')
        # if not captcha_service.validate_captcha(captcha, stored_captcha):
        #     # 验证码错误，重定向回注册页面并显示错误信息
        #     self.redirect(self.reverse_url('register') + f'?username={username}&captcha_error=1')
        #     return
        
        # 验证码验证通过后，清除验证码cookie
        self.clear_cookie("captcha_text")

        # 调用service层处理业务逻辑
        print(f"调用auth_service.register")
        result = await auth_service.register(username, password, confirm_password, captcha)
        print(f"auth_service.register返回结果: {result}")
        
        if not result['success']:
            # 如果有错误，渲染注册页面并显示错误信息
            # 需要重新生成验证码
            captcha_text = captcha_service.generate_captcha_text()
            image_bytes, _ = captcha_service.generate_captcha_image(captcha_text)
            captcha_base64 = captcha_service.captcha_to_base64(image_bytes)
            self.set_secure_cookie("captcha_text", captcha_text, expires_days=0, max_age=300)
            
            self.render(
                'auth/register.html',
                form_data={'username': username, 'captcha': captcha},
                messages=[],  # 只显示表单验证错误，不显示全局消息
                error_messages=result['errors'],
                captcha_image=captcha_base64
            )
            return

        # 注册成功后重定向到登录页，并传递成功信息
        self.redirect(self.reverse_url('login') + f'?success=1&username={result["user"]["username"]}')

# 生成验证码图片的API路由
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
    def get(self):
        # 清除用户登录状态cookie
        self.clear_cookie("user_id")
        # 重定向到登录页面或首页
        self.redirect("/login")

