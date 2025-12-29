import os
import builtins
BASE_DIR = os.path.dirname(__file__)

    # 应用设置（数据库连接、模板引擎、静态文件路径等）
class APP_Config:
    # 自定义模板函数
    def template_functions():
        return {
            "enumerate": builtins.enumerate,
        }
    
    settings = {
    #服务器设置（模板路径、静态文件路径、cookie密钥、登录URL等）
    "debug": True,
    "template_path": os.path.join(BASE_DIR, "templates"),
    "static_path": os.path.join(BASE_DIR, "static"),
    "static_url_prefix": "/static/",
    "cookie_secret": "change_this_in_production",
    "login_url": "/login",
    "autoescape": "xhtml_escape",
    "xsrf_cookies": False,
    "ui_modules": template_functions(),
    }

#数据库配置
class MYSQL_Config:
    config = {
    "host": 'localhost',
    "port": 3306,
    "user": 'root',
    "password": '123456',
    "db": 'tornado_bbs',
    "charset": 'utf8mb4',
    "autocommit": True,  
    "minsize": 5,
    "maxsize": 100,
    "connect_timeout": 30,
    "auth_plugin": "mysql_native_password",
    }

#Redis配置
class Redis_Config:
    config = {
    "host": 'localhost',
    "port": 6379,
    "password": '',
    "db": 0,
    "encoding": 'utf-8',
    "decode_responses": True,
    "minsize": 5,
    "maxsize": 100,
    "connect_timeout": 30,
    }
   