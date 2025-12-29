# Tornado BBS

## 项目简介
Tornado BBS 是一个基于 Tornado Web 框架开发的现代化论坛系统，采用异步编程模型，致力于提供高性能、高可扩展性的社区交流平台。系统以用户体验为中心，提供全面的社区功能，包括用户管理、内容发布、社交互动和信息共享等核心功能。

### 设计理念
- **异步优先**: 充分利用 Tornado 的异步特性，提高系统并发处理能力
- **分层架构**: 采用清晰的分层设计（表现层、控制器层、服务层、数据访问层），便于维护和扩展
- **松耦合**: 模块间通过接口通信，降低耦合度，提高代码复用性
- **安全性**: 实现完整的安全机制，包括密码加密、CSRF 防护、XSS 防护等
- **可扩展性**: 支持插件式开发，便于功能扩展

### 系统架构
```
┌─────────────────────────────────────────────────────────────────┐
│                         表现层 (UI Layer)                       │
├─────────────────────────────────────────────────────────────────┤
│                     控制器层 (Controller Layer)                 │
│                    (Tornado Handlers)                          │
├─────────────────────────────────────────────────────────────────┤
│                       服务层 (Service Layer)                    │
│                    (业务逻辑处理)                               │
├─────────────────────────────────────────────────────────────────┤
│                    数据访问层 (Data Access Layer)               │
│              (数据库查询、缓存操作)                              │
├─────────────────────────────────────────────────────────────────┤
│                         数据层 (Data Layer)                      │
│               (MySQL 数据库 + Redis 缓存)                        │
└─────────────────────────────────────────────────────────────────┘
```

## 技术栈

### 后端技术栈
| 技术/框架 | 版本 | 用途 | 选择原因 |
|-----------|------|------|----------|
| Tornado | 6.0+ | Web 框架 | 高性能异步 Web 框架，适合高并发场景 |
| Python | 3.8+ | 开发语言 | 简洁易读，强大的生态系统，支持异步编程 |
| aiomysql | 0.3.2 | MySQL 异步驱动 | 支持异步数据库操作，与 Tornado 无缝集成 |
| Redis | 6.0+ | 缓存系统 | 提高数据访问速度，减少数据库压力 |
| bcrypt | 5.0.0 | 密码加密 | 安全的密码哈希算法，防止密码泄露 |
| Pillow | 10.0.0+ | 图像处理 | 支持验证码生成和图片处理 |
| cryptography | 41.0.0+ | 加密库 | 提供安全的加密功能 |

### 前端技术栈
| 技术/框架 | 版本 | 用途 | 选择原因 |
|-----------|------|------|----------|
| Tornado Templates | 内置 | 模板引擎 | 与 Tornado 框架深度集成，性能优异 |
| 原生 CSS | - | 样式设计 | 轻量高效，无额外依赖，响应式设计 |
| 原生 JavaScript | ES6+ | 交互逻辑 | 现代 JavaScript 特性，轻量高效 |
| TinyMCE | 6.x | 富文本编辑器 | 功能强大，易于集成，支持图片上传 |

## 核心功能特性

### 用户管理模块
- ✅ **用户注册与登录**：支持邮箱和用户名注册，安全的密码验证机制
- ✅ **个人资料管理**：编辑个人信息、上传头像、设置个人简介
- ✅ **密码管理**：支持密码修改和找回功能
- ✅ **用户等级系统**：基于积分的等级计算和显示
- ✅ **关注/粉丝系统**：支持用户间的关注和粉丝管理
- ✅ **登录状态保持**：安全的 Cookie 管理，自动登录功能
- ✅ **验证码系统**：基于 Pillow 的图形验证码生成和验证

### 内容管理模块
- ✅ **帖子发布**：支持富文本编辑，图片上传，标签分类
- ✅ **帖子编辑与删除**：用户可管理自己发布的帖子
- ✅ **帖子详情**：完整的帖子展示，包括内容、作者、发布时间等
- ✅ **帖子列表**：按时间、热度、评论数等多种方式排序
- ✅ **标签系统**：支持标签的创建、管理和帖子分类
- ✅ **内容审核**：支持帖子和评论的审核机制

### 社交互动模块
- ✅ **点赞功能**：支持帖子和评论的点赞/取消点赞
- ✅ **收藏功能**：支持帖子的收藏和管理
- ✅ **评论系统**：支持多级评论和回复功能
- ✅ **评论编辑与删除**：用户可管理自己发布的评论
- ✅ **通知系统**：实时通知用户的互动信息（点赞、评论、关注等）
- ✅ **实时通信**：采用长轮询和短轮询混合模式实现实时通知推送

### 社区功能模块
- ✅ **排行榜**：基于积分、活跃度等的用户排行榜
- ✅ **积分系统**：完善的积分获取和消耗机制
- ✅ **搜索功能**：支持帖子标题和内容的全文搜索
- ✅ **浏览记录**：记录用户的浏览历史
- ✅ **热门内容推荐**：基于用户行为的内容推荐

### 系统管理模块
- ✅ **数据库迁移**：支持数据库结构的版本化管理
- ✅ **日志系统**：完整的操作日志和系统日志记录
- ✅ **错误处理**：统一的错误处理机制和友好的错误页面
- ✅ **性能监控**：系统性能指标的监控和分析
- ✅ **安全防护**：CSRF 防护、XSS 防护、SQL 注入防护

## 实时通信技术实现

### 长轮询（Long Polling）实现
**文件位置**：`handlers/notificationr.py`

服务器端长轮询实现，当客户端发起请求后，服务器会保持连接一段时间（超时时间30秒），如果有新通知则立即响应，否则在超时后返回空结果。

### 短轮询（Short Polling）实现
**文件位置**：`static/js/base.js`

客户端短轮询实现，通过固定时间间隔（5秒）周期性发起HTTP请求获取最新通知数据，配合服务器端的长轮询机制实现实时通信效果。

### WebSocket 实现状态
项目中**未使用**WebSocket技术实现实时通信。主要考虑到：
- 长轮询和短轮询基于HTTP协议，兼容性更好，无需特殊服务器配置
- 对于通知系统这类低频率更新的场景，长轮询+短轮询的混合模式已经足够满足需求
- 实现复杂度更低，维护成本更小

### 混合模式架构
项目采用了**长轮询（服务器端）+ 短轮询（客户端）**的混合模式：
- 服务器端使用长轮询保持连接，有新数据时立即推送
- 客户端在收到响应后通过短轮询机制立即发起新请求

这种模式在实现复杂度和实时性之间取得了较好的平衡，适合项目的实际需求。

## 开发环境搭建

### 环境要求
- **Python**: 3.8+ (推荐 3.10+)
- **MySQL**: 8.0+ (支持 JSON 数据类型)
- **Redis**: 6.0+ (可选，用于缓存)
- **操作系统**: Windows 10/11, Linux, macOS

### 安装步骤

#### 1. 克隆项目代码
```bash
git clone https://github.com/yourusername/tornado_bbs.git
cd tornado_bbs
```

#### 2. 创建虚拟环境
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

#### 3. 安装依赖包
```bash
pip install -r requirements.txt
```

#### 4. 配置数据库

##### 4.1 创建数据库
```sql
CREATE DATABASE tornado_bbs DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

##### 4.2 配置数据库连接
编辑 `config.py` 文件，修改数据库连接信息：

```python
class MYSQL_Config:
    config = {
        "host": 'localhost',  # 数据库主机地址
        "port": 3306,         # 数据库端口
        "user": 'root',       # 数据库用户名
        "password": 'your_password',  # 数据库密码
        "db": 'tornado_bbs',  # 数据库名称
        "charset": 'utf8mb4', # 字符集
        "autocommit": True,   # 自动提交
        "maxsize": 20,        # 连接池最大连接数
        "minsize": 5,         # 连接池最小连接数
    }
```

#### 5. 配置 Redis (可选)

编辑 `config.py` 文件，修改 Redis 连接信息：

```python
class Redis_Config:
    config = {
        "host": 'localhost',  # Redis 主机地址
        "port": 6379,         # Redis 端口
        "password": '',       # Redis 密码
        "db": 0,              # Redis 数据库编号
        "encoding": 'utf-8',  # 编码
        "decode_responses": True,  # 自动解码响应
    }
```

#### 6. 运行数据库初始化

```bash
# 运行数据库初始化和生成默认数据
python app.py

# 或者使用专门的数据库重置脚本（会删除现有数据）
python reset_database.py
```

系统将自动初始化数据库结构和默认数据。

#### 7. 启动开发服务器

```bash
# 正常启动（推荐）
python app.py

# 跳过数据库初始化启动
python app.py --no-init-db

# 应用数据库迁移启动
python app.py --apply-migration
```

#### 8. 访问系统

打开浏览器，访问：`http://localhost:8888`

## 项目结构详解

```
├── .venv/                  # Python 虚拟环境
├── database/               # 数据库相关代码
│   ├── migrations/         # 数据库迁移文件
│   │   ├── 001_initial.py  # 初始数据库结构
│   │   ├── 002_add_comment_unique_constraint.py  # 添加评论唯一约束
│   │   └── 003_add_user_bio_column.py  # 添加用户简介列
│   ├── test/               # 数据库测试文件
│   │   └── data_generator.py  # 测试数据生成器
│   ├── __init__.py         # 模块初始化
│   ├── cache.py            # 缓存操作封装
│   ├── core.py             # 数据库核心连接
│   ├── create.py           # 数据创建操作
│   ├── delete.py           # 数据删除操作
│   ├── deletion.py         # 数据软删除实现
│   ├── maintenance.py      # 数据库维护功能
│   ├── migration.py        # 数据库迁移管理
│   ├── models.py           # 数据模型定义
│   ├── performance_test.py # 性能测试工具
│   ├── queries.py          # 数据库查询封装
│   ├── schedule.py         # 定时任务管理
│   ├── schema_migration.py # 模式迁移实现
│   ├── services.py         # 数据库服务封装
│   └── update.py           # 数据更新操作
├── handlers/               # Tornado 请求处理器
│   ├── __init__.py         # 模块初始化
│   ├── about.py            # 关于页面处理器
│   ├── auth.py             # 认证相关处理器
│   ├── base.py             # 基础处理器类
│   ├── index.py            # 首页处理器
│   ├── notificationr.py    # 通知系统处理器
│   ├── post.py             # 帖子相关处理器
│   ├── ranking.py          # 排行榜处理器
│   ├── tag.py              # 标签系统处理器
│   ├── upload.py           # 上传功能处理器
│   └── user.py             # 用户相关处理器
├── logs/                   # 日志文件
│   ├── database.log        # 数据库操作日志
│   ├── server.log          # 服务器运行日志
│   └── user.log            # 用户操作日志
├── services/               # 业务逻辑层
│   ├── __init__.py         # 模块初始化
│   ├── auth_service.py     # 认证服务
│   ├── base_service.py     # 基础服务类
│   ├── notification_service.py # 通知服务
│   ├── post_service.py     # 帖子服务
│   ├── ranking_service.py  # 排行榜服务
│   ├── score_service.py    # 积分服务
│   └── user_service.py     # 用户服务
├── static/                 # 静态资源文件
│   ├── css/                # 样式文件
│   ├── images/             # 图片资源
│   │   ├── avatars/        # 用户头像
│   │   ├── posts/          # 帖子图片
│   │   └── uploads/        # 上传文件
│   └── js/                 # JavaScript 文件
├── templates/              # HTML 模板文件
│   ├── 403.html            # 权限错误页面
│   ├── 404.html            # 页面不存在错误页面
│   ├── 500.html            # 服务器错误页面
│   ├── about/              # 关于页面模板
│   ├── auth/               # 认证相关模板
│   ├── base.html           # 基础模板
│   ├── index/              # 首页模板
│   ├── post/               # 帖子相关模板
│   ├── rank/               # 排行榜模板
│   ├── ranking/            # 排行榜相关模板
│   └── user/               # 用户相关模板
├── utils/                  # 工具函数
│   ├── __init__.py         # 模块初始化
│   ├── captcha.py          # 验证码生成工具
│   ├── logging.py          # 日志配置工具
│   ├── password.py         # 密码加密工具
│   └── time.py             # 时间处理工具
├── app.py                  # 应用入口文件
├── config.py               # 配置文件
├── reset_database.py       # 数据库重置脚本
├── tree.py                 # 项目结构生成脚本
├── urls.py                 # 路由配置文件
└── requirements.txt        # 项目依赖列表
```

### 核心模块说明

#### 1. 数据库模块 (database/)
- **models.py**: 定义数据库表结构，使用原生 SQL 生成表创建语句
- **cache.py**: 封装 Redis 缓存操作
- **create.py**: 数据创建操作封装
- **delete.py**: 数据删除操作封装
- **deletion.py**: 数据软删除实现
- **maintenance.py**: 数据库维护功能
- **migration.py**: 实现数据库版本控制和迁移功能
- **queries.py**: 封装常用数据库查询操作
- **schedule.py**: 定时任务管理
- **update.py**: 数据更新操作封装

#### 2. 控制器模块 (handlers/)
- **base.py**: 所有处理器的基类，提供通用功能
- **auth.py**: 处理用户认证相关请求（登录、注册、注销等）
- **user.py**: 处理用户中心相关请求
- **post.py**: 处理帖子相关请求
- **notificationr.py**: 处理通知系统相关请求

#### 3. 服务模块 (services/)
- **base_service.py**: 所有服务的基类
- **auth_service.py**: 处理认证业务逻辑
- **user_service.py**: 处理用户业务逻辑
- **post_service.py**: 处理帖子业务逻辑
- **notification_service.py**: 处理通知业务逻辑

#### 4. 路由配置 (urls.py)
定义系统所有的 URL 路由规则，将请求映射到对应的处理器。

#### 5. 应用入口 (app.py)
系统启动入口，负责初始化数据库、创建应用、配置路由、启动服务器等。

## API 接口文档

### 用户认证接口

#### 登录接口
- **URL**: `/login`
- **方法**: `POST`
- **参数**: 
  - `username`: 用户名
  - `password`: 密码
- **响应**: 
  - 成功: 重定向到首页
  - 失败: 返回登录页面并显示错误信息

#### 注册接口
- **URL**: `/register`
- **方法**: `POST`
- **参数**: 
  - `username`: 用户名 (3-20 个字符)
  - `email`: 邮箱 (格式验证)
  - `password`: 密码 (6-20 个字符)
  - `confirm_password`: 确认密码
  - `captcha`: 验证码
- **响应**: 
  - 成功: 重定向到登录页面
  - 失败: 返回注册页面并显示错误信息

#### 验证码接口
- **URL**: `/api/captcha`
- **方法**: `GET`
- **参数**: 无
- **响应**: 
  ```json
  {
    "captcha_image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAYAAADDPmHLAA..."
  }
  ```

#### 注销接口
- **URL**: `/logout`
- **方法**: `GET`
- **参数**: 无
- **响应**: 重定向到登录页面

### 帖子相关接口

#### 发布帖子接口
- **URL**: `/post/create`
- **方法**: `POST`
- **参数**: 
  - `title`: 帖子标题 (5-100 个字符)
  - `content`: 帖子内容 (富文本格式)
  - `tags`: 标签列表 (多个标签用逗号分隔)
- **响应**: 
  - 成功: 重定向到帖子详情页
  - 失败: 返回发帖页面并显示错误信息

#### 帖子详情接口
- **URL**: `/post/<post_id>` 或 `/post?id=<post_id>`
- **方法**: `GET`
- **参数**: 
  - `post_id`: 帖子 ID
- **响应**: 帖子详情页面

#### 编辑帖子接口
- **URL**: `/post/edit/<post_id>`
- **方法**: `POST`
- **参数**: 
  - `title`: 帖子标题
  - `content`: 帖子内容
  - `tags`: 标签列表
- **响应**: 
  - 成功: 重定向到帖子详情页
  - 失败: 返回编辑页面并显示错误信息

#### 删除帖子接口
- **URL**: `/post/delete/<post_id>`
- **方法**: `POST`
- **参数**: 
  - `post_id`: 帖子 ID
- **响应**: 
  - 成功: 重定向到用户中心
  - 失败: 返回错误信息

#### 帖子点赞接口
- **URL**: `/api/post/like`
- **方法**: `POST`
- **参数**: 
  - `post_id`: 帖子 ID
- **响应**: 
  ```json
  {
    "success": true,
    "like_count": 123,
    "is_liked": true
  }
  ```

#### 帖子收藏接口
- **URL**: `/api/post/favorite`
- **方法**: `POST`
- **参数**: 
  - `post_id`: 帖子 ID
- **响应**: 
  ```json
  {
    "success": true,
    "favorite_count": 45,
    "is_favorited": true
  }
  ```

### 评论相关接口

#### 添加评论接口
- **URL**: `/api/post/comment`
- **方法**: `POST`
- **参数**: 
  - `post_id`: 帖子 ID
  - `content`: 评论内容
  - `parent_id`: 父评论 ID (可选，用于回复)
- **响应**: 
  ```json
  {
    "success": true,
    "comment_id": 456,
    "comment_count": 78
  }
  ```

#### 评论点赞接口
- **URL**: `/api/comment/like`
- **方法**: `POST`
- **参数**: 
  - `comment_id`: 评论 ID
- **响应**: 
  ```json
  {
    "success": true,
    "like_count": 12,
    "is_liked": true
  }
  ```

#### 删除评论接口
- **URL**: `/api/comment/delete/<comment_id>`
- **方法**: `POST`
- **参数**: 
  - `comment_id`: 评论 ID
- **响应**: 
  ```json
  {
    "success": true,
    "comment_count": 77
  }
  ```

### 用户相关接口

#### 关注用户接口
- **URL**: `/api/user/follow`
- **方法**: `POST`
- **参数**: 
  - `user_id`: 被关注用户 ID
- **响应**: 
  ```json
  {
    "success": true,
    "follow_count": 56,
    "is_following": true
  }
  ```

#### 取消关注接口
- **URL**: `/api/user/unfollow`
- **方法**: `POST`
- **参数**: 
  - `user_id`: 被取消关注用户 ID
- **响应**: 
  ```json
  {
    "success": true,
    "follow_count": 55,
    "is_following": false
  }
  ```

#### 用户资料接口
- **URL**: `/api/user/<user_id>/profile`
- **方法**: `GET`
- **参数**: 
  - `user_id`: 用户 ID
- **响应**: 
  ```json
  {
    "id": 123,
    "username": "testuser",
    "email": "test@example.com",
    "avatar": "/static/images/avatars/default.png",
    "score": 1234,
    "level": 12,
    "created_at": "2023-01-01T12:00:00",
    "bio": "这是一个测试用户",
    "follow_count": 56,
    "follower_count": 78
  }
  ```

### 通知接口

#### 获取未读通知
- **URL**: `/api/notifications/unread`
- **方法**: `GET`
- **参数**: 无
- **响应**: 
  ```json
  {
    "notifications": [
      {
        "id": 1,
        "type": "like",
        "content": "用户 testuser 点赞了你的帖子",
        "created_at": "2023-01-01T12:00:00",
        "is_read": false
      }
    ]
  }
  ```

#### 标记通知为已读
- **URL**: `/api/notifications/<notification_id>/read`
- **方法**: `PUT`
- **参数**: 
  - `notification_id`: 通知 ID
- **响应**: 
  ```json
  {
    "success": true
  }
  ```

#### 标记所有通知为已读
- **URL**: `/api/notifications/read_all`
- **方法**: `PUT`
- **参数**: 无
- **响应**: 
  ```json
  {
    "success": true
  }
  ```

#### 长轮询获取通知
- **URL**: `/api/notifications`
- **方法**: `GET`
- **参数**: 
  - `last_check_time`: 最后检查时间 (可选)
- **响应**: 
  ```json
  {
    "notifications": [...],
    "last_check_time": "2023-01-01T12:00:00"
  }
  ```

### 图片上传接口

#### 图片上传接口
- **URL**: `/upload/image`
- **方法**: `POST`
- **参数**: 
  - `file`: 图片文件 (Multipart 表单)
- **响应**: 
  ```json
  {
    "location": "/static/images/posts/post_1_20230101_abc123.jpg"
  }
  ```

## 使用指南

### 用户注册与登录

1. **注册新用户**
   - 访问注册页面：`http://localhost:8888/register`
   - 填写用户名、邮箱、密码等信息
   - 输入验证码
   - 点击"注册"按钮

2. **用户登录**
   - 访问登录页面：`http://localhost:8888/login`
   - 输入用户名和密码
   - 点击"登录"按钮

### 发布和管理帖子

1. **发布新帖子**
   - 登录后，点击导航栏的"发布帖子"按钮
   - 填写帖子标题（5-100 个字符）
   - 使用富文本编辑器编写帖子内容
   - 选择或添加标签
   - 点击"发布"按钮

2. **编辑帖子**
   - 进入帖子详情页
   - 点击"编辑"按钮（仅帖子作者可见）
   - 修改帖子内容
   - 点击"保存修改"按钮

3. **删除帖子**
   - 进入帖子详情页
   - 点击"删除"按钮（仅帖子作者可见）
   - 确认删除操作

### 互动功能

1. **点赞功能**
   - 进入帖子或评论详情页
   - 点击点赞图标
   - 已点赞状态会显示不同的样式

2. **收藏功能**
   - 进入帖子详情页
   - 点击收藏图标
   - 收藏的帖子可以在个人中心查看

3. **评论功能**
   - 进入帖子详情页
   - 在评论框中输入评论内容
   - 点击"提交"按钮
   - 可以回复其他用户的评论

4. **关注功能**
   - 进入用户资料页
   - 点击"关注"按钮
   - 关注的用户可以在个人中心查看

### 个人中心

1. **个人资料管理**
   - 点击导航栏的"个人中心"按钮
   - 点击"编辑资料"按钮
   - 修改个人信息
   - 点击"保存"按钮

2. **我的帖子**
   - 点击个人中心的"我的帖子"标签
   - 查看自己发布的所有帖子
   - 可以进行编辑和删除操作

3. **我的评论**
   - 点击个人中心的"我的评论"标签
   - 查看自己发布的所有评论
   - 可以进行编辑和删除操作

4. **我的收藏**
   - 点击个人中心的"我的收藏"标签
   - 查看自己收藏的所有帖子
   - 可以取消收藏

5. **我的关注**
   - 点击个人中心的"我的关注"标签
   - 查看自己关注的所有用户
   - 可以取消关注

6. **我的粉丝**
   - 点击个人中心的"我的粉丝"标签
   - 查看关注自己的所有用户
   - 可以关注粉丝

### 其他功能

1. **搜索功能**
   - 在首页或帖子列表页的搜索框中输入关键词
   - 点击"搜索"按钮
   - 查看搜索结果

2. **排行榜**
   - 点击导航栏的"排行榜"按钮
   - 查看按积分、活跃度等排序的用户排行榜

3. **积分规则**
   - 点击导航栏的"积分规则"按钮
   - 查看积分获取和消耗的详细规则

## 开发指南

### 代码规范

1. **Python 代码规范**
   - 遵循 PEP 8 代码规范
   - 使用 4 个空格进行缩进
   - 每行代码不超过 100 个字符
   - 适当的注释和文档字符串

2. **命名规范**
   - 类名: 使用 PascalCase
   - 函数名: 使用 snake_case
   - 变量名: 使用 snake_case
   - 常量名: 使用全大写，单词间用下划线分隔

### 开发流程

1. **创建功能分支**
   ```bash
   git checkout -b feature/feature-name
   ```

2. **实现功能**
   - 编写代码
   - 编写测试
   - 运行测试

3. **提交代码**
   ```bash
   git add .
   git commit -m "Add feature-name"
   ```

4. **推送代码**
   ```bash
   git push origin feature/feature-name
   ```

5. **创建 Pull Request**

### 调试技巧

1. **日志调试**
   - 系统使用 Python logging 模块记录日志
   - 日志文件位于 `logs/` 目录下
   - 可以通过修改 `utils/logging.py` 调整日志级别

2. **断点调试**
   - 使用 PyCharm 或 VS Code 等 IDE 进行断点调试
   - 配置调试环境指向 `app.py`

3. **数据库调试**
   - 启用 SQL 日志记录查看执行的 SQL 语句
   - 使用 MySQL Workbench 等工具检查数据库状态

## 部署说明

### 开发环境部署

参考前面的开发环境搭建部分。

### 生产环境部署

#### 1. 使用 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name example.com;

    location / {
        proxy_pass http://localhost:8889;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /path/to/tornado_bbs/static/;
        expires 30d;
    }

    location /images/ {
        alias /path/to/tornado_bbs/static/images/;
        expires 30d;
    }
}
```

#### 2. 使用 Supervisor 管理进程

```ini
[program:tornado_bbs]
command=/path/to/venv/bin/python /path/to/tornado_bbs/app.py
directory=/path/to/tornado_bbs
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/path/to/tornado_bbs/logs/supervisor.log
```

#### 3. 配置 HTTPS

使用 Let's Encrypt 或其他证书颁发机构获取 SSL 证书，并在 Nginx 中配置：

```nginx
server {
    listen 443 ssl;
    server_name example.com;

    ssl_certificate /path/to/fullchain.pem;
    ssl_certificate_key /path/to/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:
    ssl_prefer_server_ciphers off;

    # 其他配置与 HTTP 版本相同
}

# 重定向 HTTP 到 HTTPS
server {
    listen 80;
    server_name example.com;
    return 301 https://$host$request_uri;
}
```

## 维护与优化

### 数据库维护

1. **定期备份**
   ```bash
   # 备份数据库
   mysqldump -u root -p tornado_bbs > tornado_bbs_backup.sql

   # 恢复数据库
   mysql -u root -p tornado_bbs < tornado_bbs_backup.sql
   ```

2. **优化查询**
   - 为频繁查询的字段添加索引
   - 避免在查询中使用 `SELECT *`
   - 使用分页查询减少数据量

3. **清理过期数据**
   - 定期清理软删除的数据
   - 清理过期的验证码和临时数据

### 性能优化

1. **缓存优化**
   - 使用 Redis 缓存热点数据
   - 缓存频繁访问的页面内容
   - 优化缓存过期时间

2. **静态资源优化**
   - 压缩 CSS 和 JavaScript 文件
   - 使用 CDN 加速静态资源访问
   - 优化图片大小和格式

3. **代码优化**
   - 减少数据库查询次数
   - 使用异步编程提高并发处理能力
   - 优化算法和数据结构

### 安全维护

1. **定期更新依赖**
   ```bash
   pip list --outdated
   pip install --upgrade <package-name>
   ```

2. **安全扫描**
   - 使用安全扫描工具检查代码漏洞
   - 定期检查服务器安全日志

3. **访问控制**
   - 限制数据库和服务器的访问 IP
   - 配置防火墙规则
   - 使用强密码和密钥

## 故障排除

### 常见问题及解决方案

1. **数据库连接失败**
   - 检查 MySQL 服务是否运行
   - 检查数据库配置信息是否正确
   - 检查数据库用户权限

2. **验证码无法显示**
   - 检查 Pillow 库是否正确安装
   - 检查缓存目录权限
   - 检查浏览器缓存

3. **图片上传失败**
   - 检查上传目录权限
   - 检查文件大小和格式是否符合要求
   - 检查服务器磁盘空间

4. **页面显示错误**
   - 检查服务器日志文件
   - 检查模板文件是否存在语法错误
   - 检查数据库连接状态

### 日志文件

系统日志文件位于 `logs/` 目录下：
- `server.log`: 服务器运行日志
- `database.log`: 数据库操作日志
- `user.log`: 用户操作日志

## 贡献指南

### 贡献流程

1. **Fork 项目**
   - 在 GitHub 上 Fork 本项目

2. **创建分支**
   - 创建功能分支：`git checkout -b feature/feature-name`

3. **提交修改**
   - 提交代码：`git commit -m "Add feature-name"`

4. **推送代码**
   - 推送分支：`git push origin feature/feature-name`

5. **创建 Pull Request**
   - 在 GitHub 上创建 Pull Request
   - 描述修改内容和目的

### 代码审查

- 确保代码符合项目的代码规范
- 确保修改不会破坏现有功能
- 提供充分的测试用例
- 清晰的提交信息

### 问题报告

- 在 GitHub Issues 中提交问题
- 提供详细的问题描述
- 提供错误日志和截图
- 描述重现步骤

## 许可证

本项目采用 MIT 许可证，详见 LICENSE 文件。

## 联系方式

- **项目地址**: [https://github.com/yourusername/tornado_bbs](https://github.com/yourusername/tornado_bbs)
- **问题反馈**: [https://github.com/yourusername/tornado_bbs/issues](https://github.com/yourusername/tornado_bbs/issues)
- **作者**: Your Name
- **邮箱**: your.email@example.com

## 更新日志

### v1.0.0 (2024-01-01)
- 初始版本发布
- 实现核心功能
- 完成项目文档

### v1.1.0 (2024-02-01)
- 添加用户等级系统
- 优化通知系统
- 改进性能和安全性

### v1.2.0 (2024-03-01)
- 添加积分规则
- 优化用户体验
- 修复已知问题

---

感谢使用 Tornado BBS！如有任何问题或建议，请随时联系我们。