from config import config
from driver.base_page import BasePage
class pc_login_class(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.page_url = config.env_data.SAAS_PC_LOGIN.login_url
        self.error=page.get_by_text("密码错误")

        # locator对象:不是实际的dom元素，而是元素查询的描述
        self.用户名 = page.get_by_role("textbox", name="账号")
        self.密码 = page.get_by_role("textbox", name="密码")
        self.同意隐私 = page.locator("label").filter(has_text="已阅读并同意").locator("span").nth(1)
        self.登录按钮 = page.get_by_role("button", name="登录")

    def PcLogin(self, username, password):
        """登录"""
        self.goto(self.page_url)
        self.用户名.fill(username)
        self.密码.fill(password)
        self.同意隐私.check()
        self.登录按钮.click()