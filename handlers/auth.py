import tornado.web
from tornado.web import authenticated

#登录
class LoginHandler(tornado.web.RequestHandler):
    def get(self):
        # 获取表单数据（如果有的话）
        form_data = self.get_argument('user_id', '')

        # 获取消息参数（如果有的话）
        messages = []
        
        # 只有当有错误或成功参数时才显示消息
        error = self.get_argument('error', '')
        success = self.get_argument('success', '')
        
        if error:
            messages.append(('error', '用户名或密码错误'))
        elif success:
            messages.append(('success', '登录成功'))

        self.render(
            'auth/login.html',
            form_data={'user_id': form_data},
            messages=messages,
            success_username=None,  # 或者实际的用户名
            user_id=None  # 或者实际的用户ID
        )

    def post(self):
        user_id = self.get_argument('user_id', '')
        password = self.get_argument('password', '')

        # 模拟登录验证
        # 实际应用中应该连接数据库验证
        if user_id == 'admin' and password == 'password123':
            # 登录成功，重定向到首页
            self.redirect('/')
        else:
            # 登录失败，显示错误消息
            self.render(
                'auth/login.html',
                form_data={'user_id': user_id},
                messages=[('error', '用户名或密码错误')],  # 登录失败时显示错误消息
                success_username=None,
                user_id=None
            )

#注册
class RegisterHandler(tornado.web.RequestHandler):
    def get(self):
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
            error_messages=error_messages
        )

    def post(self):
        username = self.get_argument('username', '')
        password = self.get_argument('password', '')
        confirm_password = self.get_argument('confirm_password', '')
        captcha = self.get_argument('captcha', '')

        # 表单验证逻辑
        error_messages = []

        if len(password) < 6:
            error_messages.append('密码长度不能少于6位')

        if password != confirm_password:
            error_messages.append('两次输入的密码不一致')

        # 验证验证码
        # ...

        if error_messages:
            self.render(
                'auth/register.html',
                form_data={'username': username, 'captcha': captcha},
                messages=[],  # 只显示表单验证错误，不显示全局消息
                error_messages=error_messages
            )
            return

        # 模拟用户名已存在的情况
        if username == 'admin':
            self.render(
                'auth/register.html',
                form_data={'username': username, 'captcha': captcha},
                messages=[('error', '用户名已存在')],
                error_messages=[]
            )
            return

        # 如果验证通过，创建用户
        # ...

        # 注册成功后重定向到登录页
        self.redirect(self.reverse_url('login'))
