from config import logger
from driver.base_page import BasePage

class 商品编辑页(BasePage):
    """商品编辑页（也用于新增客户）"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        self.商品名称 = page.get_by_role("textbox", name="商品名称")
        # self.售价 = page.get_by_role("textbox", name="售价")

        self.保存按钮 = page.get_by_role("button", name="保存")

    def 点击保存(self):
        """点击保存按钮"""
        self.保存按钮.click()
        self.page.wait_for_load_state("networkidle")
