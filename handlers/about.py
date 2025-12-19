from handlers.base import BaseHandler

# 关于我们
class ProfileHandler(BaseHandler):
    def get(self):
        stats = {
            "total_users": 5678,
            "total_posts": 12345,
            "total_comments": 78901,
            "online_users": 156
        }
        self.render("about/about.html", stats=stats)

# 联系我们
class ContactHandler(BaseHandler):
    def get(self):
        self.render("about/contact.html")
