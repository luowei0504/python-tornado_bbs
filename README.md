# Tornado BBS

## 项目简介
Tornado BBS 是一个基于 Tornado Web 框架开发的现代化论坛系统，提供用户注册、登录、发帖、评论、收藏、点赞、关注等核心功能。系统采用异步编程模式，具有高性能和良好的可扩展性。

## 技术栈

### 后端
- **框架**: Tornado 6.0+
- **数据库**: MySQL 8.0+
- **ORM**: aiomysql (异步MySQL驱动)
- **缓存**: Redis (可选)
- **认证**: 自定义认证系统 + bcrypt 密码加密
- **异步编程**: async/await 模式
- **日志**: Python logging 模块

### 前端
- **模板引擎**: Tornado 内置模板
- **CSS**: 原生 CSS (响应式设计)
- **JavaScript**: 原生 JavaScript (ES6+)
- **UI组件**: 自定义模态框、表单验证、消息提示等

## 功能特性

### 用户功能
- ✅ 用户注册与登录
- ✅ 个人资料管理（编辑信息、上传头像）
- ✅ 用户密码修改
- ✅ 关注/粉丝系统
- ✅ 登录状态保持
- ✅ 验证码系统

### 帖子功能
- ✅ 发布新帖子
- ✅ 编辑和删除帖子
- ✅ 帖子详情查看
- ✅ 帖子标签系统
- ✅ 帖子点赞功能
- ✅ 帖子收藏功能
- ✅ 帖子分类浏览

### 评论功能
- ✅ 发布评论
- ✅ 编辑和删除评论
- ✅ 评论点赞功能
- ✅ 评论回复功能

### 社交功能
- ✅ 用户排行榜
- ✅ 积分系统
- ✅ 收藏夹管理
- ✅ 关注动态

### 其他功能
- ✅ 响应式设计（适配移动端）
- ✅ 完善的错误处理
- ✅ 详细的日志记录
- ✅ 数据库迁移功能
- ✅ 图片上传功能

## 安装说明

### 环境要求
- Python 3.8+
- MySQL 8.0+
- Redis 6.0+ (可选)

### 安装步骤

1. **克隆项目**
```bash
git clone https://github.com/yourusername/tornado_bbs.git
cd tornado_bbs
```

2. **创建虚拟环境**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置数据库**
- 创建MySQL数据库：
```sql
CREATE DATABASE tornado_bbs DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```
- 修改 `config.py` 中的数据库配置：
```python
class MYSQL_Config:
    config = {
        "host": 'localhost',
        "port": 3306,
        "user": 'root',
        "password": 'your_password',
        "db": 'tornado_bbs',
        "charset": 'utf8mb4',
        # ...
    }
```

5. **配置Redis** (可选)
- 修改 `config.py` 中的Redis配置：
```python
class Redis_Config:
    config = {
        "host": 'localhost',
        "port": 6379,
        "password": '',
        "db": 0,
        # ...
    }
```

6. **运行项目**
```bash
python app.py
```

7. **访问项目**
打开浏览器访问：`http://localhost:8888`

## 项目结构

```
tornado_bbs/
├── database/           # 数据库相关代码
│   ├── migrations/     # 数据库迁移文件
│   ├── test/           # 数据库测试文件
│   ├── __init__.py
│   ├── cache.py        # Redis缓存实现
│   ├── core.py         # 数据库核心连接
│   ├── create.py       # 创建数据方法
│   ├── delete.py       # 删除数据方法
│   ├── models.py       # 数据模型
│   └── queries.py      # 数据库查询
├── handlers/           # 请求处理器
│   ├── __init__.py
│   ├── auth.py         # 认证相关处理器
│   ├── base.py         # 基础处理器
│   ├── index.py        # 首页处理器
│   ├── post.py         # 帖子相关处理器
│   ├── tag.py          # 标签相关处理器
│   ├── user.py         # 用户相关处理器
│   └── ranking.py      # 排行榜处理器
├── services/           # 业务逻辑层
│   ├── __init__.py
│   ├── auth_service.py # 认证服务
│   ├── base_service.py # 基础服务
│   ├── post_service.py # 帖子服务
│   ├── user_service.py # 用户服务
│   └── ranking_service.py # 排行榜服务
├── static/             # 静态文件
│   ├── css/            # 样式文件
│   ├── js/             # JavaScript文件
│   └── images/         # 图片文件
├── templates/          # HTML模板
│   ├── auth/           # 认证模板
│   ├── post/           # 帖子模板
│   ├── user/           # 用户模板
│   ├── about/          # 关于页面模板
│   └── base.html       # 基础模板
├── utils/              # 工具函数
│   ├── __init__.py
│   ├── captcha.py      # 验证码生成
│   └── password.py     # 密码加密
├── logs/               # 日志文件
├── README.md           # 项目说明文档
├── app.py              # 应用入口
├── config.py           # 配置文件
├── urls.py             # 路由配置
└── requirements.txt    # 依赖列表
```

## 使用指南

### 用户注册
1. 访问 `http://localhost:8888/register`
2. 填写用户名、邮箱、密码等信息
3. 输入验证码
4. 点击"注册"按钮

### 用户登录
1. 访问 `http://localhost:8888/login`
2. 输入用户名和密码
3. 点击"登录"按钮

### 发布帖子
1. 登录后，点击导航栏的"发布帖子"按钮
2. 填写帖子标题和内容
3. 选择或添加标签
4. 点击"发布"按钮

### 管理个人资料
1. 登录后，点击头像进入个人中心
2. 点击"编辑资料"按钮
3. 更新个人信息
4. 点击"保存"按钮

### 关注用户
1. 访问目标用户的个人主页
2. 点击"关注"按钮
3. 该用户将出现在您的关注列表中

### 收藏帖子
1. 在帖子详情页点击"收藏"按钮
2. 帖子将添加到您的收藏夹
3. 可在个人中心的收藏夹中查看

## 开发说明

### 代码风格
- 使用 PEP 8 代码风格
- 异步函数使用 `async/await` 语法
- 遵循 MVC 设计模式
- 清晰的命名规范

### 数据库迁移
数据库迁移文件存储在 `database/migrations/` 目录下，运行应用时可通过参数控制迁移的应用：

```bash
# 应用特定版本的迁移
python app.py --apply_migration 003_add_user_bio_column

# 查看迁移状态
python app.py --apply_Status

# 回滚迁移
python app.py --apply_rollback
```

### 日志记录
日志文件存储在 `logs/` 目录下，包含：
- 应用运行状态
- 错误信息
- 数据库操作记录
- 用户行为记录

### 测试
项目包含多种测试文件，可通过以下方式运行：

```bash
# 运行所有测试
python -m pytest

# 运行特定测试文件
python -m pytest test_login_edge_cases.py
```

## 配置说明

项目的主要配置位于 `config.py` 文件中：

### 应用配置
```python
class APP_Config:
    settings = {
        "debug": True,                  # 调试模式
        "template_path": "templates",    # 模板路径
        "static_path": "static",        # 静态文件路径
        "cookie_secret": "your_secret", # Cookie密钥
        "login_url": "/login",          # 登录URL
        # ...
    }
```

### 数据库配置
```python
class MYSQL_Config:
    config = {
        "host": 'localhost',
        "port": 3306,
        "user": 'root',
        "password": 'your_password',
        "db": 'tornado_bbs',
        # ...
    }
```

## 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本项目
2. 创建新分支 (`git checkout -b feature/foo-bar`)
3. 提交更改 (`git commit -am 'Add some foo-bar'`)
4. 推送到分支 (`git push origin feature/foo-bar`)
5. 创建 Pull Request

## 许可证

MIT License

## 联系方式

如有问题或建议，请通过以下方式联系：
- Email: your.email@example.com
- GitHub Issues: https://github.com/yourusername/tornado_bbs/issues

## 更新日志

### v1.0.0 (2025-12-24)
- ✅ 完成基础论坛功能开发
- ✅ 实现用户注册、登录功能
- ✅ 实现帖子发布、编辑、删除功能
- ✅ 实现评论功能
- ✅ 实现关注/粉丝系统
- ✅ 实现点赞、收藏功能
- ✅ 完善响应式设计
- ✅ 添加详细的项目文档

### 后续计划
- 添加私信功能
- 实现富文本编辑器
- 添加搜索功能
- 优化性能
- 添加更多社交功能

---

感谢使用 Tornado BBS！如果您觉得这个项目有帮助，请给我们一个 Star ⭐️