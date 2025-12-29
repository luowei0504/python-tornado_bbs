from handlers.base import BaseHandler
from tornado.web import authenticated
from services.post_service import PostService


# 个人中心 - 帖子页面
class UserHandler(BaseHandler):
    @authenticated
    async def get(self):
        # 使用BaseHandler提供的通用方法获取用户ID和用户信息
        user_info = await self.get_current_user_info()
        if not user_info:
            self.redirect('/login')
            return
        username = user_info['username']
        
        # 获取分页参数
        page = self.get_argument('page', 1)
        try:
            page = int(page)
            if page < 1:
                page = 1
        except ValueError:
            page = 1
        
        # 调用服务层获取用户资料数据
        from services.user_service import UserService
        profile_data = await UserService.get_user_profile_data(username, page=page)
        
        if profile_data is None:
            self.set_status(404)
            self.render("404.html")
            return

        self.render("user/user.html",
                    user=profile_data['user'],
                    my_posts=profile_data['my_posts'],
                    activities=profile_data['activities'],
                    following=profile_data['following'],
                    active_tab='posts')

# 个人中心 - 评论页面
class UserCommentsHandler(BaseHandler):
    async def get(self):
        # 使用BaseHandler提供的通用方法获取用户ID和用户信息
        user_info = await self.get_current_user_info()
        if not user_info:
            self.redirect('/login')
            return
        
        username = user_info['username']
        
        # 获取分页参数
        page = self.get_argument('page', 1)
        try:
            page = int(page)
            if page < 1:
                page = 1
        except ValueError:
            page = 1
        
        # 调用服务层获取用户资料数据
        from services.user_service import UserService
        profile_data = await UserService.get_user_profile_data(username, page=page)
        
        if profile_data is None:
            self.set_status(404)
            self.render("404.html")
            return

        self.render("user/user_comments.html",
                    user=profile_data['user'],
                    my_comments=profile_data['my_comments'],
                    activities=profile_data['activities'],
                    following=profile_data['following'],
                    active_tab='comments')

# 个人中心 - 收藏页面
class UserFavoritesHandler(BaseHandler):
    @authenticated
    async def get(self):
        # 使用BaseHandler提供的通用方法获取用户ID和用户信息
        user_info = await self.get_current_user_info()
        if not user_info:
            self.redirect('/login')
            return
        
        username = user_info['username']
        
        # 获取分页参数
        page = self.get_argument('page', 1)
        try:
            page = int(page)
            if page < 1:
                page = 1
        except ValueError:
            page = 1
        
        # 调用服务层获取用户资料数据
        from services.user_service import UserService
        profile_data = await UserService.get_user_profile_data(username, page=page)
        
        if profile_data is None:
            self.set_status(404)
            self.render("404.html")
            return

        self.render("user/user_favorites.html",
                    user=profile_data['user'],
                    favorites=profile_data['favorites'],
                    activities=profile_data['activities'],
                    following=profile_data['following'],
                    active_tab='favorites')

# 个人中心 - 关注页面
class UserFollowingHandler(BaseHandler):
    @authenticated
    async def get(self):
        # 使用BaseHandler提供的通用方法获取用户ID和用户信息
        user_info = await self.get_current_user_info()
        if not user_info:
            self.redirect('/login')
            return
        
        username = user_info['username']
        
        # 获取分页参数
        page = self.get_argument('page', 1)
        try:
            page = int(page)
            if page < 1:
                page = 1
        except ValueError:
            page = 1
        
        # 调用服务层获取用户资料数据
        from services.user_service import UserService
        profile_data = await UserService.get_user_profile_data(username, page=page)
        
        if profile_data is None:
            self.set_status(404)
            self.render("404.html")
            return

        self.render("user/user_following.html",
                    user=profile_data['user'],
                    following=profile_data['following'],
                    activities=profile_data['activities'],
                    active_tab='following')

# 个人中心 - 粉丝页面
class UserFollowersHandler(BaseHandler):
    @authenticated
    async def get(self):
        # 使用BaseHandler提供的通用方法获取用户ID
        current_user_id = self.get_current_user_id()
        if not current_user_id:
            self.redirect('/login')
            return
        
        # 获取分页参数
        page = self.get_argument('page', 1)
        page_size = self.get_argument('page_size', 20)
        
        try:
            page = int(page)
            page_size = int(page_size)
        except ValueError:
            page = 1
            page_size = 20
        
        # 先通过user_id获取用户信息
        from services.user_service import UserService
        user_info = await UserService.get_user_by_id(current_user_id)
        if not user_info:
            self.redirect('/login')
            return
        
        username = user_info['username']
        
        # 调用服务层获取用户资料数据
        profile_data = await UserService.get_user_profile_data(username, page=page)
        
        if profile_data is None:
            self.set_status(404)
            self.render("404.html")
            return
            
        # 获取粉丝列表（带分页）
        from database import db
        followers_result = await db.query.get_user_followers(current_user_id, page=page, page_size=page_size)
        followers = followers_result.get('followers', [])
        
        # 获取总粉丝数
        total_followers = followers_result.get('total', 0)
        
        # 计算用户等级并获取关注状态
        for follower in followers:
            # 计算用户等级
            user_score = follower.get("score", 0)
            level = user_score // 100
            if level < 1:
                level = 1
            follower['level'] = level
            
            # 获取关注状态
            is_following = await UserService.is_following(current_user_id, follower['id'])
            follower['is_following'] = is_following

        # 计算分页信息
        total_pages = (total_followers + page_size - 1) // page_size

        self.render("user/user_followers.html",
                    user=profile_data['user'],
                    followers=followers,
                    total_followers=total_followers,
                    current_page=page,
                    total_pages=total_pages,
                    page_size=page_size,
                    activities=profile_data['activities'],
                    active_tab='followers')

# 账号注销
class AccountDeleteHandler(BaseHandler):
    async def get(self):
        # 使用BaseHandler提供的通用方法获取用户ID
        user_id = self.get_current_user_id()
        if not user_id:
            self.redirect("/login")
            return

        # 执行账号注销操作
        from services.user_service import UserService
        success = await UserService.delete_account(user_id)
        if success:
            # 清除用户登录状态
            self.clear_cookie("user_id")
            # 重定向到登录页面
            self.redirect("/login")
        else:
            self.set_status(500)
            self.render("500.html")

# 个人资料编辑
class UserProfileHandler(BaseHandler):
    @authenticated
    async def get(self):
        from services.user_service import UserService
        # 使用BaseHandler提供的通用方法获取用户ID和用户信息
        user_info = await self.get_current_user_info()
        if not user_info:
            self.redirect('/login')
            return
        
        # 获取用户活动记录
        username = user_info['username']
        profile_data = await UserService.get_user_profile_data(username)
        
        if profile_data is None:
            self.set_status(404)
            self.render("404.html")
            return
            
        self.render("user/user_profile.html",
                    user=user_info,
                    activities=profile_data['activities'],  # 传递完整的分页字典
                    error_msg="",
                    success_msg="",
                    active_tab="profile")
    
    @authenticated
    async def post(self):
        import os
        import uuid
        
        # 使用BaseHandler提供的通用方法获取用户ID
        user_id = self.get_current_user_id()
        if not user_id:
            self.redirect('/login')
            return
        
        # 获取表单数据
        username = self.get_argument("username", "")
        email = self.get_argument("email", "")
        bio = self.get_argument("bio", "")
        
        # 获取当前用户信息，用于处理头像逻辑
        from services.user_service import UserService
        current_user_info = await UserService.get_user_by_id(user_id)
        
        # 处理头像上传
        avatar = None
        if self.request.files and 'avatar' in self.request.files and self.request.files['avatar'][0]['filename']:
            avatar_file = self.request.files['avatar'][0]
            
            # 验证文件类型
            filename = avatar_file['filename']
            ext = os.path.splitext(filename)[1].lower()
            if ext not in ['.jpg', '.jpeg', '.png', '.gif']:
                # 重新渲染表单，显示错误信息
                username = current_user_info['username']
                profile_data = await UserService.get_user_profile_data(username)
                
                self.render("user/user_profile.html",
                            user=current_user_info,
                            activities=profile_data['activities'],
                            error_msg="不支持的文件类型，仅支持JPG、PNG、GIF格式",
                            success_msg="")
                return
            
            # 验证文件大小（最大5MB）
            if len(avatar_file['body']) > 5 * 1024 * 1024:
                # 重新渲染表单，显示错误信息
                username = current_user_info['username']
                profile_data = await UserService.get_user_profile_data(username)
                
                self.render("user/user_profile.html",
                            user=current_user_info,
                            activities=profile_data['activities'],
                            error_msg="文件大小超过限制，最大支持5MB",
                            success_msg="")
                return
            
            # 确保上传目录存在
            upload_dir = os.path.join('static', 'images', 'avatars')
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
            
            # 生成唯一的文件名
            unique_filename = f"user_{user_id}_{uuid.uuid4().hex}{ext}"
            file_path = os.path.join(upload_dir, unique_filename)
            
            # 保存文件
            with open(file_path, 'wb') as f:
                f.write(avatar_file['body'])
            
            # 保存相对路径到数据库，确保使用正斜杠
            avatar = os.path.join('images', 'avatars', unique_filename).replace('\\', '/')
        else:
            # 如果没有上传新头像，则保持现有头像
            avatar = current_user_info.get('avatar', '')
        
        # 验证数据
        error_msg = ""
        if not username:
            error_msg = "用户名不能为空"
        elif len(username) < 2 or len(username) > 20:
            error_msg = "用户名长度必须在2-20个字符之间"
        else:
            # 检查用户名是否已存在（排除当前用户）
            from services.user_service import UserService
            existing_user = await UserService.get_user_by_username(username)
            if existing_user and existing_user['id'] != user_id:
                error_msg = "用户名已存在，请使用其他用户名"
        
        # 验证邮箱格式
        import re
        if email:
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                error_msg = "邮箱格式不正确"
        
        if error_msg:
            # 重新渲染表单，显示错误信息
            from services.user_service import UserService
            user_info = await UserService.get_user_by_id(user_id)
            
            # 获取用户活动记录
            username = user_info['username']
            profile_data = await UserService.get_user_profile_data(username)
            
            self.render("user/user_profile.html",
                        user=user_info,
                        activities=profile_data['activities'],
                        error_msg=error_msg,
                        success_msg="")
            return
        
        # 更新用户信息
        from services.user_service import UserService
        updated_data = {
            "username": username,
            "email": email,
            "avatar": avatar
        }
        
        # 更新个人简介
        if bio:
            updated_data["bio"] = bio
        
        success = await UserService.update_user_profile(user_id, updated_data)
        if success:
            # 更新成功，重定向到个人中心
            self.redirect('/user')
        else:
            # 更新失败
            error_msg = "更新个人资料失败，请稍后重试"
            user_info = await UserService.get_user_by_id(user_id)
            username = user_info['username']
            profile_data = await UserService.get_user_profile_data(username)
            self.render("user/user_profile.html",
                        user=user_info,
                        activities=profile_data['activities'],
                        error_msg=error_msg,
                        success_msg="")

# 编辑评论
class CommentEditHandler(BaseHandler):
    @authenticated
    async def get(self, comment_id):
        # 使用BaseHandler提供的通用方法获取用户ID
        user_id = self.get_current_user_id()
        if not user_id:
            self.redirect('/login')
            return
        
        try:
            comment_id = int(comment_id)
        except ValueError:
            self.redirect("/user/comments")
            return
        
        # 获取评论信息
        comment = await PostService.get_comment_by_id(comment_id)
        if not comment:
            self.set_status(404)
            self.render("404.html")
            return
        
        # 检查权限
        if comment['user_id'] != user_id:
            self.set_status(403)
            self.render("403.html")
            return
        
        # 获取来源URL，用于取消按钮的返回
        referer = self.request.headers.get('Referer', '/user/comments')
        
        # 渲染编辑评论页面
        self.render("user/comment_edit.html", comment=comment, errors=[], content=comment['content'], referer=referer)
    
    @authenticated
    async def post(self, comment_id):
        # 使用BaseHandler提供的通用方法获取用户ID
        user_id = self.get_current_user_id()
        if not user_id:
            self.redirect('/login')
            return
        
        try:
            comment_id = int(comment_id)
        except ValueError:
            if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                self.set_status(400)
                self.write({"success": False, "message": "无效的评论ID"})
            else:
                self.redirect("/user/comments")
            return
        
        # 获取表单数据
        content = self.get_argument('content', '')
        
        # 验证数据
        if not content.strip():
            if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                self.set_status(400)
                self.write({"success": False, "message": "评论内容不能为空"})
            else:
                # 获取评论信息
                comment = await PostService.get_comment_by_id(comment_id)
                # 获取来源URL，用于取消按钮的返回
                referer = self.request.headers.get('Referer', '/user/comments')
                self.render("user/comment_edit.html", comment=comment, errors=["评论内容不能为空"], content=content, referer=referer)
            return
        
        # 更新评论
        success = await PostService.update_comment(comment_id, content, user_id)
        if success:
            if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                self.set_status(200)
                self.write({"success": True, "message": "评论保存成功"})
            else:
                self.redirect("/user/comments")
        else:
            if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                self.set_status(403)
                self.write({"success": False, "message": "没有权限修改此评论"})
            else:
                self.set_status(403)
                self.render("403.html")

# 删除评论
class CommentDeleteHandler(BaseHandler):
    @authenticated
    async def get(self, comment_id):
        # 使用BaseHandler提供的通用方法获取用户ID
        user_id = self.get_current_user_id()
        if not user_id:
            self.redirect('/login')
            return
        
        try:
            comment_id = int(comment_id)
        except ValueError:
            self.redirect("/user/comments")
            return
        
        # 执行删除操作
        success = await PostService.delete_comment(comment_id, user_id)
        if success:
            self.redirect("/user/comments")
        else:
            self.set_status(403)
            self.render("403.html")

# 关注/取消关注处理器
class FollowHandler(BaseHandler):
    async def post(self):
        # 使用BaseHandler提供的通用方法获取用户ID
        user_id = self.get_current_user_id()
        if not user_id:
            self.set_status(401)
            self.write({"success": False, "message": "用户未登录"})
            return
        
        # 尝试解析JSON请求体
        try:
            data = self.request.body.decode('utf-8')
            import json
            request_data = json.loads(data)
        except (json.JSONDecodeError, Exception):
            # 如果JSON解析失败，回退到传统的参数获取方式
            request_data = {}
        
        # 获取目标用户ID (兼容JSON请求体和传统参数)
        target_user_id = request_data.get('target_user_id', '')
        if not target_user_id:
            target_user_id = request_data.get('user_id', '')
        if not target_user_id:
            target_user_id = self.get_argument('target_user_id', '')
        if not target_user_id:
            target_user_id = self.get_argument('user_id', '')
        
        # 严格校验目标用户ID
        if not target_user_id:
            self.set_status(400)
            self.write({"success": False, "message": "目标用户ID不能为空"})
            return
        
        try:
            target_user_id = int(target_user_id)
        except ValueError:
            self.set_status(400)
            self.write({"success": False, "message": "无效的目标用户ID"})
            return
        
        # 根据URL路径确定操作类型
        if self.request.path == '/api/user/unfollow':
            action = 'unfollow'
        else:
            action = self.get_argument('action', 'follow')
        
        # 导入服务层
        from services.user_service import UserService
        
        if action == 'follow':
            # 执行关注操作
            success = await UserService.add_follow(user_id, target_user_id)
            if success:
                self.write({"success": True, "message": "关注成功", "action": "follow"})
            else:
                if user_id == target_user_id:
                    self.write({"success": False, "message": "不能关注自己"})
                else:
                    self.write({"success": False, "message": "关注失败，请稍后重试"})
        elif action == 'unfollow':
            # 执行取消关注操作
            success = await UserService.remove_follow(user_id, target_user_id)
            if success:
                self.write({"success": True, "message": "取消关注成功", "action": "unfollow"})
            else:
                self.write({"success": False, "message": "取消关注失败，请稍后重试"})
        else:
            self.set_status(400)
            self.write({"success": False, "message": "无效的操作类型"})
    
    async def get(self):
        # 使用BaseHandler提供的通用方法获取用户ID
        user_id = self.get_current_user_id()
        if not user_id:
            self.set_status(401)
            self.write({"success": False, "message": "用户未登录"})
            return
        
        # 获取目标用户ID
        target_user_id = self.get_argument('target_user_id', '')
        if not target_user_id:
            self.set_status(400)
            self.write({"success": False, "message": "目标用户ID不能为空"})
            return
        
        try:
            target_user_id = int(target_user_id)
        except ValueError:
            self.set_status(400)
            self.write({"success": False, "message": "无效的目标用户ID"})
            return
        
        # 检查关注状态
        from services.user_service import UserService
        is_following = await UserService.is_following(user_id, target_user_id)
        
        self.write({"success": True, "is_following": is_following})

# 获取用户资料API
class UserProfileAPIHandler(BaseHandler):
    @authenticated
    async def get(self, user_id):
        # 检查用户是否登录
        current_user_id = self.current_user
        if isinstance(current_user_id, bytes):
            current_user_id = current_user_id.decode()
        current_user_id = int(current_user_id)
        
        try:
            user_id = int(user_id)
        except ValueError:
            self.set_status(400)
            self.write({"success": False, "message": "无效的用户ID"})
            return
        
        # 获取用户信息
        from services.user_service import UserService
        user_info = await UserService.get_user_by_id(user_id)
        if not user_info:
            self.set_status(404)
            self.write({"success": False, "message": "用户不存在"})
            return
        
        # 获取用户统计数据
        profile_data = await UserService.get_user_profile_data(user_info['username'])
        
        # 返回用户资料数据
        self.write({
            "success": True,
            "data": {
                "id": user_info['id'],
                "username": user_info['username'],
                "avatar": user_info['avatar'],
                "bio": user_info['bio'],
                "post_count": user_info['post_count'],
                "comment_count": user_info['comment_count'],
                "follower_count": user_info['follower_count'],
                "following_count": user_info['following_count'] or 0,
                "score": user_info['score'],
                "level": user_info['level']
            }
        })