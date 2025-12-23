from handlers.base import BaseHandler
from tornado.web import authenticated
from tornado import escape
from services.post_service import PostService


# 文章详情页
class PostDetailHandler(BaseHandler):
    async def get(self, post_id=None):
        # 支持两种URL格式：/post?id=123 和 /post/123
        if not post_id:
            post_id = self.get_argument('id', None)

        if not post_id:
            self.redirect(self.reverse_url('index'))
            return

        try:
            post_id = int(post_id)
        except ValueError:
            self.redirect(self.reverse_url('index'))
            return

        # 从服务层获取文章详情
        article = await PostService.get_post_by_id(post_id)
        if not article:
            self.set_status(404)
            self.render("404.html")
            return
        
        # 增加浏览量
        await PostService.increment_post_view_count(post_id)

        # 注释掉临时测试代码，不再覆盖用户的真实登录状态
        # self.set_secure_cookie("user_id", str(article['user_id']))
        
        # 获取来源URL，用于返回按钮
        referer = self.request.headers.get('Referer', '/')
        
        # 获取当前用户是否已点赞该帖子
        is_liked = False
        is_following = False
        is_favorited = False
        user_id = self.get_current_user()
        if user_id:
            try:
                is_liked = await PostService.is_post_liked(int(user_id), post_id)
                
                # 检查是否关注了帖子作者
                from services.user_service import UserService
                is_following = await UserService.is_following(int(user_id), article['user_id'])
                
                # 检查是否收藏了该帖子
                from database import db
                is_favorited = await db.query.favorite.is_post_favorited(int(user_id), post_id)
            except:
                is_liked = False
                is_following = False
                is_favorited = False
        
        # 获取帖子的评论列表
        comments_data = await PostService.get_post_comments(post_id)
        comments = comments_data.get('comments', [])
        
        # 渲染文章详情页
        self.render("post/post_detail.html", article=article, referer=referer, 
                   is_liked=is_liked, is_following=is_following, is_favorited=is_favorited, comments=comments)


# 创建帖子
class PostCreateHandler(BaseHandler):
    async def get(self):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return

        # 获取所有标签
        tags = await PostService.get_hot_tags(limit=20)
        
        # 获取来源URL，用于取消按钮的返回
        referer = self.request.headers.get('Referer', '/user')
        
        # 渲染创建帖子页面
        self.render("post/post_create.html", tags=tags, errors=[], title='', content='', referer=referer)

    async def post(self):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return
        
        if isinstance(user_id, bytes):
            user_id = user_id.decode()
        user_id = int(user_id)

        # 获取表单数据
        title = self.get_argument('title', '')
        content = self.get_argument('content', '')
        tags = self.get_arguments('tags')

        # 验证数据
        errors = []
        if not title:
            errors.append("标题不能为空")
        if len(title) < 5 or len(title) > 100:
            errors.append("标题长度必须在5-100个字符之间")
        if not content:
            errors.append("内容不能为空")

        if errors:
            # 获取所有标签
            tags = await PostService.get_hot_tags(limit=20)
            # 获取来源URL，用于取消按钮的返回
            referer = self.request.headers.get('Referer', '/user')
            self.render("post/post_create.html", tags=tags, errors=errors, title=title, content=content, referer=referer)
            return

        # 处理标签
        tag_ids = []
        for tag in tags:
            try:
                tag_ids.append(int(tag))
            except ValueError:
                pass

        # 创建帖子
        post = await PostService.create_post(user_id, title, content, tag_ids)
        if post:
            self.redirect("/user")
        else:
            # 创建失败
            tags = await PostService.get_hot_tags(limit=20)
            # 获取来源URL，用于取消按钮的返回
            referer = self.request.headers.get('Referer', '/user')
            errors.append("创建帖子失败，请重试")
            self.render("post/post_create.html", tags=tags, errors=errors, title=title, content=content, referer=referer)


# 编辑帖子
class PostEditHandler(BaseHandler):
    async def get(self, post_id):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return

        try:
            post_id = int(post_id)
        except ValueError:
            self.redirect("/index")
            return

        # 获取帖子信息
        post = await PostService.get_post_for_edit(post_id)
        if not post:
            self.set_status(404)
            self.render("404.html")
            return

        # 检查权限
        if int(post['user_id']) != int(user_id):
            self.set_status(403)
            self.render("403.html")
            return

        # 获取所有标签
        tags = await PostService.get_hot_tags(limit=20)

        # 获取来源URL，用于取消按钮的返回
        referer = self.request.headers.get('Referer', '/user')
        
        # 渲染编辑帖子页面
        self.render("post/post_edit.html", post=post, tags=tags, errors=[], title=post['title'], content=post['content'], referer=referer)

    async def post(self, post_id):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return

        try:
            post_id = int(post_id)
        except ValueError:
            self.redirect("/index")
            return

        # 获取表单数据
        title = self.get_argument('title', '')
        content = self.get_argument('content', '')
        tags = self.get_arguments('tags')

        # 验证数据
        errors = []
        if not title:
            errors.append("标题不能为空")
        if len(title) < 5 or len(title) > 100:
            errors.append("标题长度必须在5-100个字符之间")
        if not content:
            errors.append("内容不能为空")

        if errors:
            # 获取帖子信息
            post = await PostService.get_post_for_edit(post_id)
            # 获取所有标签
            tags = await PostService.get_hot_tags(limit=20)
            # 获取来源URL，用于取消按钮的返回
            referer = self.request.headers.get('Referer', '/user')
            self.render("post/post_edit.html", post=post, tags=tags, errors=errors, title=title, content=content, referer=referer)
            return

        # 处理标签
        tag_ids = []
        for tag in tags:
            try:
                tag_ids.append(int(tag))
            except ValueError:
                pass

        # 更新帖子
        post = await PostService.update_post(post_id, title, content, tag_ids)
        if post:
            self.redirect("/user")
        else:
            # 更新失败
            post = await PostService.get_post_for_edit(post_id)
            tags = await PostService.get_hot_tags(limit=20)
            # 获取来源URL，用于取消按钮的返回
            referer = self.request.headers.get('Referer', '/user')
            errors.append("更新帖子失败，请重试")
            self.render("post/post_edit.html", post=post, tags=tags, errors=errors, title=title, content=content, referer=referer)


# 删除帖子
class PostDeleteHandler(BaseHandler):
    async def get(self, post_id):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.redirect("/login")
            return

        try:
            post_id = int(post_id)
        except ValueError:
            self.redirect("/index")
            return

        # 执行删除操作
        success = await PostService.delete_post(post_id, user_id)
        if success:
            self.redirect("/user")
        else:
            self.set_status(403)
            self.render("403.html")


# 点赞/取消点赞帖子
class PostLikeHandler(BaseHandler):
    async def post(self):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.write({"success": False, "message": "用户未登录"})
            return

        try:
            user_id = int(user_id)
            # 尝试从JSON请求体获取参数
            data = None
            if self.request.body:
                try:
                    data = escape.json_decode(self.request.body)
                except:
                    pass
                    
            if data and "post_id" in data:
                post_id = int(data["post_id"])
            else:
                post_id = int(self.get_argument("post_id"))
        except (ValueError, TypeError) as e:
            self.write({"success": False, "message": "参数错误"})
            return
        except Exception as e:
            self.write({"success": False, "message": "服务器错误"})
            return

        # 调用服务层切换点赞状态
        try:
            result = await PostService.toggle_post_like(user_id, post_id)
            self.write(result)
        except Exception as e:
            self.write({"success": False, "message": "服务器错误"})

# 收藏/取消收藏帖子
class PostFavoriteHandler(BaseHandler):
    async def post(self):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.write({"success": False, "message": "用户未登录"})
            return

        try:
            user_id = int(user_id)
            # 尝试从JSON请求体获取参数
            data = None
            if self.request.body:
                try:
                    data = escape.json_decode(self.request.body)
                except:
                    pass
                    
            if data and "post_id" in data:
                post_id = int(data["post_id"])
            else:
                post_id = int(self.get_argument("post_id"))
        except (ValueError, TypeError) as e:
            self.write({"success": False, "message": "参数错误"})
            return
        except Exception as e:
            self.write({"success": False, "message": "服务器错误"})
            return

        # 调用服务层切换收藏状态
        try:
            from database import db
            is_favorited = await db.query.favorite.is_post_favorited(user_id, post_id)
            
            if is_favorited:
                # 取消收藏
                result = await db.query.favorite.remove_favorite(user_id, post_id)
                self.write({"success": result, "favorited": False})
            else:
                # 添加收藏
                result = await db.query.favorite.add_favorite(user_id, post_id)
                self.write({"success": result, "favorited": True})
        except Exception as e:
            self.write({"success": False, "message": "服务器错误"})


# 点赞/取消点赞评论
class CommentLikeHandler(BaseHandler):
    async def post(self):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.write({"success": False, "message": "用户未登录"})
            return

        try:
            user_id = int(user_id)
            # 尝试从JSON请求体获取参数
            data = None
            if self.request.body:
                try:
                    data = escape.json_decode(self.request.body)
                except:
                    pass
                    
            if data and "comment_id" in data:
                comment_id = int(data["comment_id"])
            else:
                comment_id = int(self.get_argument("comment_id"))
        except (ValueError, TypeError) as e:
            self.write({"success": False, "message": "参数错误"})
            return
        except Exception as e:
            self.write({"success": False, "message": "服务器错误"})
            return

        # 调用服务层切换点赞状态
        try:
            result = await PostService.toggle_comment_like(user_id, comment_id)
            self.write(result)
        except Exception as e:
            self.write({"success": False, "message": "服务器错误"})


# 提交评论
class PostCommentHandler(BaseHandler):
    async def post(self):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.write({"success": False, "message": "用户未登录"})
            return

        try:
            user_id = int(user_id)
            # 尝试从JSON请求体获取参数
            data = None
            if self.request.body:
                try:
                    data = escape.json_decode(self.request.body)
                except:
                    pass
                    
            if data:
                post_id = int(data.get("post_id", 0))
                content = data.get("content", "").strip()
                parent_id = data.get("parent_id")
                if parent_id:
                    parent_id = int(parent_id)
            else:
                post_id = int(self.get_argument("post_id"))
                content = self.get_argument("content", "").strip()
                parent_id = self.get_argument("parent_id", None)
                if parent_id:
                    parent_id = int(parent_id)
        except (ValueError, TypeError) as e:
            self.write({"success": False, "message": "参数错误"})
            return
        except Exception as e:
            self.write({"success": False, "message": "服务器错误"})
            return

        # 验证评论内容
        if not content:
            self.write({"success": False, "message": "评论内容不能为空"})
            return

        # 调用服务层创建评论
        try:
            comment = await PostService.create_comment(user_id, post_id, content, parent_id)
            if comment:
                self.write({
                    "success": True,
                    "comment": comment
                })
            else:
                self.write({"success": False, "message": "评论创建失败"})
        except Exception as e:
            import logging
            import traceback
            logging.error(f"PostCommentHandler创建评论异常: {e}")
            logging.error(f"异常堆栈信息: {traceback.format_exc()}")
            self.write({"success": False, "message": "服务器错误"})


# 删除评论
class CommentDeleteHandler(BaseHandler):
    async def post(self, comment_id=None):
        # 检查用户是否登录
        user_id = self.get_current_user()
        if not user_id:
            self.write({"success": False, "message": "用户未登录"})
            return

        try:
            user_id = int(user_id)
            if not comment_id:
                # 尝试从JSON请求体获取参数
                data = None
                if self.request.body:
                    try:
                        data = escape.json_decode(self.request.body)
                    except:
                        pass
                if data and "comment_id" in data:
                    comment_id = int(data["comment_id"])
                else:
                    self.write({"success": False, "message": "参数错误"})
                    return
            else:
                comment_id = int(comment_id)
        except (ValueError, TypeError) as e:
            self.write({"success": False, "message": "参数错误"})
            return
        except Exception as e:
            self.write({"success": False, "message": "服务器错误"})
            return

        # 调用服务层删除评论
        try:
            success = await PostService.delete_comment(comment_id, user_id)
            if success:
                self.write({"success": True, "message": "评论删除成功"})
            else:
                self.write({"success": False, "message": "评论删除失败"})
        except Exception as e:
            import logging
            import traceback
            logging.error(f"CommentDeleteHandler删除评论异常: {e}")
            logging.error(f"异常堆栈信息: {traceback.format_exc()}")
            self.write({"success": False, "message": "服务器错误"})
