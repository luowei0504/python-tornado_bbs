from handlers.base import BaseHandler

# 关于我们
class ProfileHandler(BaseHandler):
    def get(self):
        self.render("about/about.html",)

# 联系我们
class ContactHandler(BaseHandler):
    def get(self):
        self.render("about/contact.html")
    def post(self):
        pass
