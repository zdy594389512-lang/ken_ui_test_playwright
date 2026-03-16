import re
import time

from config import logger
from driver.base_page import BasePage

class 商品编辑页(BasePage):
    """商品编辑页（也用于新增客户）"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        self.商品名称输入 = page.get_by_role("textbox", name="商品名称")
        self.商品编号输入 = page.get_by_role("textbox", name="商品编号")

        self.保存按钮 = page.get_by_role("button", name="保存")

    def 点击保存(self):
        """点击保存按钮"""
        self.保存按钮.click()
        self.page.wait_for_load_state("networkidle")

    def 点击删除按钮(self, row_index: int = 0):
        """
        点击指定行的删除按钮
        :param row_index: 行索引，默认第一行
        """
        self.page.get_by_text("测试新增产品-自动化").click()

        self.page.get_by_role("button", name="删除").click()
        self.page.get_by_role("button", name="确定").click()


    def 确认删除对话框(self):
        """在删除确认对话框中点击确定"""
        logger.info("确认删除对话框")

        # 等待对话框出现
        dialog = self.page.locator(".el-message-box, .el-dialog").filter(has_text="确定")

        # 点击确定按钮
        confirm_button = self.page.get_by_role("button", name="确定")
        confirm_button.click()

        # 等待对话框消失
        self.page.wait_for_timeout(1000)

        # 等待页面稳定
        self.等待页面稳定()

    def 填写商品基本信息(self, 商品名称, 商品编号, 商品分类, 业务类型,售价,商品品牌,手工,赠送手工,item):
        """填写商品基本信息"""
        self.商品名称输入.fill(商品名称)
        self.商品编号输入.fill(商品编号)
        self.page.get_by_role("textbox", name="*商品分类").click()
        self.page.get_by_role("menuitem", name="面部").locator("span").click()
        self.page.get_by_text(商品分类).click()
        self.page.locator("div").filter(has_text=re.compile(r"^美容$")).nth(2).click()
        self.page.get_by_role("option", name=业务类型).click()
        self.page.locator("div").filter(has_text=re.compile(r"^商品品牌请选择产品品牌$")).get_by_role("img").click()
        self.page.get_by_role("option", name=商品品牌).click()
        self.page.locator(".el-input-number > .el-input > .el-input__wrapper").nth(0).locator("input").fill("199", force=True)
        if item=="基础护理":
            self.page.get_by_role("textbox", name="*手工（无手工可输入0）").click()
            self.page.get_by_role("textbox", name="*手工（无手工可输入0）").fill("11")
            self.page.get_by_role("textbox", name="*赠送手工（0实收手工消耗手工，可输入0）").click()
            self.page.get_by_role("textbox", name="*赠送手工（0实收手工消耗手工，可输入0）").fill("22")

        self.等待页面稳定()

    def 点击编辑按钮(self, row_index: int = 0):
        """
        点击指定行的编辑按钮
        :param row_index: 行索引，默认第一行
        """
        logger.info(f"点击第 {row_index + 1} 行的编辑按钮")

        # 获取指定行的编辑按钮
        edite_button = self.page.locator("tbody tr").nth(row_index).locator("td").nth(-1).locator("text=编辑")

        edite_button.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 保存并上架(self):
        self.page.get_by_role("button", name="保存并上架").click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 下架(self, row_index: int = 0):
        """
               点击指定行的编辑按钮
               :param row_index: 行索引，默认第一行
               """
        logger.info(f"点击第 {row_index + 1} 行的编辑按钮")


        self.page.get_by_role("button", name="下架").click()
        self.page.get_by_role("button", name="确定").click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 删除(self):
        self.page.get_by_role("button", name="删除").click()
        self.page.get_by_role("button", name="确定").click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)