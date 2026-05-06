# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 人端_主页.py
@time: 2026-03-12
"""
from driver.base_page import BasePage


class 人端主页(BasePage):
    """人端主页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 底部导航栏
        self.首页按钮 = page.get_by_role("button", name="首页")
        self.客户宝按钮 = page.get_by_role("button", name="客户宝")
        self.运营宝按钮 = page.get_by_role("button", name="运营宝")
        self.我的按钮 = page.get_by_role("button", name="我的")

        # 顶部信息
        self.用户信息 = page.locator("text=戴玉娟 Z008")
        self.消息图标 = page.locator("img[src*='message.svg']")

        # 业绩数据
        self.消费业绩 = page.locator("text=消费业绩（元）")
        self.消耗业绩 = page.locator("text=消耗业绩（元）")

        # 主页功能区域
        self.预约管理按钮 = page.get_by_text("预约管理",exact=True)

    def 验证在主页(self) -> bool:
        """验证当前在主页"""
        self.等待页面稳定()
        try:
            self.首页按钮.wait_for(state="visible")
            self.客户宝按钮.wait_for(state="visible")
            return True
        except:
            return False

    def 点击客户宝(self):
        """点击客户宝进入客户模块"""
        self.客户宝按钮.click()
        self.等待页面稳定()

    def 点击首页(self):
        """点击首页"""
        self.首页按钮.click()
        self.等待页面稳定()

    def 点击运营宝(self):
        """点击运营宝"""
        self.运营宝按钮.click()
        self.等待页面稳定()

    def 点击我的(self):
        """点击我的"""
        self.我的按钮.click()
        self.等待页面稳定()

    def 点击预约管理(self):
        """点击预约管理"""
        self.预约管理按钮.click()
        self.等待页面稳定()
