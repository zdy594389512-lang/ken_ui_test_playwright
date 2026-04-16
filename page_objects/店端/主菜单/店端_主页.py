# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 店端_主页.py
@time: 2026-01-12 18:15
"""

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from config import config
from driver.base_page import BasePage


class 店端主页(BasePage):
    """店端主页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.营业概况文字 = page.get_by_role("main")
        self.总览菜单 = page.get_by_role("menuitem", name="总览")
        self.客户菜单 = page.get_by_role("menuitem", name="客户")
        self.预约菜单 = page.get_by_role("menuitem", name="预约")
        self.开单菜单 = page.get_by_role("menuitem", name="开单")
        self.查单菜单 = page.get_by_role("menuitem", name="查单")
        self.库存菜单 = page.get_by_role("menuitem", name="库存")
        self.财务菜单 = page.get_by_role("menuitem", name="财务")
        self.展厅菜单 = page.get_by_role("menuitem", name="展厅")
        self.观星台菜单 = page.get_by_role("menuitem", name="观星台")
        self.帮助菜单 = page.get_by_role("menuitem", name="帮助")

    def 验证在主页(self) -> bool:
        """验证当前在主页"""
        try:
            # 验证URL包含home/index
            if "/home/index" not in self.page.url:
                return False
            # 验证总览菜单可见
            return self.总览菜单.is_visible()
        except Exception:
            return False

    def 点击总览菜单(self):
        """点击总览菜单"""
        self.总览菜单.click()
        self.等待页面稳定()

    def 点击客户菜单(self):
        """点击客户菜单"""
        self.客户菜单.click()
        self.等待页面稳定()


    def 点击预约菜单(self):
        """点击预约菜单"""
        appointment_url = f"{config.env_data.base.base_url}/dianwu/#/appointment/index"

        for attempt in range(2):
            self.预约菜单.click()
            self.等待页面稳定()
            try:
                self.page.wait_for_url("**/appointment/index", timeout=3000)
                return
            except PlaywrightTimeoutError:
                if attempt == 0:
                    self.page.wait_for_timeout(500)

        self.goto(appointment_url)
        self.page.wait_for_url("**/appointment/index", timeout=5000)

    def 点击开单菜单(self):
        """点击开单菜单"""
        self.开单菜单.click()
        self.等待页面稳定()

    def 点击查单菜单(self):
        """点击查单菜单"""
        self.查单菜单.click()
        self.等待页面稳定()

    def 点击库存菜单(self):
        """点击库存菜单"""
        self.库存菜单.click()
        self.等待页面稳定()

    def 点击财务菜单(self):
        """点击财务菜单"""
        self.财务菜单.click()
        self.等待页面稳定()

    def 点击展厅菜单(self):
        """点击展厅菜单"""
        self.展厅菜单.click()
        self.等待页面稳定()

    def 点击观星台菜单(self):
        """点击观星台菜单"""
        self.观星台菜单.click()
        self.等待页面稳定()
