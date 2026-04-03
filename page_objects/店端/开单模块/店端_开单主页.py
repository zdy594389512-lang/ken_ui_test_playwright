# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 店端_开单主页.py
@time: 2026-04-03 11:02
"""
from playwright.sync_api import expect

from config import logger
from driver.base_page import BasePage


class 店端_开单主页(BasePage):
    """店端开单主页 """

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.客户选择输入框 = self.page.locator("div.customer-select")

    def 验证在开单主页(self):
        """验证是否在开单主页"""
        try:
            self.客户选择输入框.wait_for(state="visible")
            self.page.locator("div.right").locator("div.title").wait_for(state="visible")
            expect(self.page.locator("div.right").locator("div.title")).to_have_text("请选择开单内容")
            return True
        except:
            return False

    def 切换开单类型(self, order_type: str):
        """
        切换开单类型
        :param order_type: 开单类型:消耗、开卡、收银、充值、核销
        """
        开单类型按钮 = self.page.get_by_role("tab", name=order_type)
        开单类型按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(200)
        expect(开单类型按钮).to_have_attribute("aria-selected", "true")
        logger.info(f"已切换到开 【{order_type}】 单")
