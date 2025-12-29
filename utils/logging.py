import logging
import logging.handlers
import os

# 创建logs目录
def _ensure_logs_directory():
    if not os.path.exists('logs'):
        os.makedirs('logs')

# 配置日志系统
def configure_logging():
    _ensure_logs_directory()
    
    # 配置根日志为WARNING级别，避免过多日志输出
    logging.basicConfig(
        level=logging.WARNING,
        format='%(asctime)s - %(name)s - %(levelname)s - [%(module)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # 创建企业级日志格式
    ENTERPRISE_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - [%(module)s:%(lineno)d] - %(message)s'

    # 配置三个独立的日志器
    # 1. 服务器日志器
    server_logger = logging.getLogger('server')
    server_logger.setLevel(logging.INFO)
    server_logger.propagate = False

    # 2. 数据库日志器
    db_logger = logging.getLogger('database')
    db_logger.setLevel(logging.INFO)
    db_logger.propagate = False

    # 3. 用户操作日志器
    user_logger = logging.getLogger('user')
    user_logger.setLevel(logging.INFO)
    user_logger.propagate = False

    # 为每个日志器配置文件处理器
    # 服务器日志处理器
    server_handler = logging.handlers.RotatingFileHandler(
        'logs/server.log',
        maxBytes=100*1024*1024,  # 100MB
        backupCount=5,
        encoding='utf-8'
    )
    server_handler.setFormatter(logging.Formatter(ENTERPRISE_FORMAT, datefmt='%Y-%m-%d %H:%M:%S'))
    server_logger.addHandler(server_handler)

    # 数据库日志处理器
    db_handler = logging.handlers.RotatingFileHandler(
        'logs/database.log',
        maxBytes=100*1024*1024,  # 100MB
        backupCount=5,
        encoding='utf-8'
    )
    db_handler.setFormatter(logging.Formatter(ENTERPRISE_FORMAT, datefmt='%Y-%m-%d %H:%M:%S'))
    db_logger.addHandler(db_handler)

    # 用户操作日志处理器
    user_handler = logging.handlers.RotatingFileHandler(
        'logs/user.log',
        maxBytes=100*1024*1024,  # 100MB
        backupCount=5,
        encoding='utf-8'
    )
    user_handler.setFormatter(logging.Formatter(ENTERPRISE_FORMAT, datefmt='%Y-%m-%d %H:%M:%S'))
    user_logger.addHandler(user_handler)

    # 配置控制台日志（可选，用于开发调试）
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(ENTERPRISE_FORMAT, datefmt='%Y-%m-%d %H:%M:%S'))

    # 将控制台处理器添加到所有日志器
    server_logger.addHandler(console_handler)
    db_logger.addHandler(console_handler)
    user_logger.addHandler(console_handler)

# 获取服务器日志器
def get_server_logger():
    return logging.getLogger('server')

# 获取数据库日志器
def get_database_logger():
    return logging.getLogger('database')

# 获取用户操作日志器
def get_user_logger():
    return logging.getLogger('user')
