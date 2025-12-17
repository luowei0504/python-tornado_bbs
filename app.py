import tornado.ioloop
import tornado.web
from urls import URLPatterns
from config import settings


# 应用工厂函数(定义路由、设置、数据库连接池等)
def make_app():
    return tornado.web.Application(
        handlers=URLPatterns.urlpatterns,
        **settings
    )


if __name__ == "__main__":
    app = make_app()
    app.listen(8889)

    # 打印所有命名路由
    print("=== 应用路由列表 ===")
    for handler in URLPatterns.urlpatterns:
        # 对于 tornado.web.URLSpec 对象
        if hasattr(handler, 'name'):
            print(f"URLSpec: 名称={handler.name}, 正则={handler.regex.pattern}, 处理器={handler.handler_class}")
        # 对于元组格式的路由
        elif isinstance(handler, tuple):
            print(f"元组: 路径={handler[0]}, 处理器={handler[1]}, 参数字典={handler[2] if len(handler) > 2 else '无'}")
        else:
            print(f"其他类型: {handler}")

    print(f"服务器运行在: http://localhost:8889")
    tornado.ioloop.IOLoop.current().start()