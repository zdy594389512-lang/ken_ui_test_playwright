# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 管理端主页.py
@time: 2026-03-04
"""
from driver.base_page import BasePage


class 管理端主页(BasePage):
    """管理端主页 - 总览仪表盘"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        self.总览菜单 = page.get_by_role("menuitem", name="总览")
        self.客户菜单 = page.get_by_role("menuitem", name="客户")
        self.预约菜单 = page.get_by_role("menuitem", name="预约")
        self.查单菜单 = page.get_by_role("menuitem", name="查单")
        self.商品菜单 = page.get_by_role("menuitem", name="商品")
        self.营销菜单 = page.get_by_role("menuitem", name="营销")
        self.库存菜单 = page.get_by_role("menuitem", name="库存")
        self.财务菜单 = page.get_by_role("menuitem", name="财务")
        self.审批菜单 = page.get_by_role("menuitem", name="审批")
        self.观星台菜单 = page.get_by_role("menuitem", name="观星台")
        self.设置菜单 = page.get_by_role("menuitem", name="设置")
        self.知识库菜单 = page.get_by_role("menuitem", name="知识库")

    def 点击客户菜单(self):
        """点击客户菜单，进入客户模块"""
        self.客户菜单.click()
        self.等待页面稳定()

    def 点击总览菜单(self):
        """点击总览菜单"""
        self.总览菜单.click()
        self.page.wait_for_load_state("networkidle")

    def 验证在主页(self):
        """验证当前在主页"""
        self.page.wait_for_url("**/dashboard/*")
        return True

    def 点击商品菜单(self):
        """点击商品菜单，进入商品模块"""
        self.商品菜单.click()
        self.等待页面稳定()
        self.page.get_by_role("tab", name="产品").click()