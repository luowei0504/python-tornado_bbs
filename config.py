import os

BASE_DIR = os.path.dirname(__file__)

# 应用设置（数据库连接、模板引擎、静态文件路径等）
settings = {
    #服务器设置（模板路径、静态文件路径、cookie密钥、登录URL等）
    "debug": True,
    "template_path": os.path.join(BASE_DIR, "templates"),
    "static_path": os.path.join(BASE_DIR, "static"),
    "static_url_prefix": "/static/",
    "cookie_secret": "change_this_in_production",
    "login_url": "/login",
    "autoescape": "xhtml_escape",
    "xsrf_cookies": True,

}
