# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 店端登录页.py
@time: 2026-01-12 12:05
"""

from config import config
from driver.base_page import BasePage


class 店端登录页(BasePage):
    """店端登录页"""

    # 为了页面稳定性，可在需要的page重写goto方法，增加locator可见、或wait_for_response等待

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.page_url = config.env_data.店端数据.login_url

        # locator对象:不是实际的dom元素，而是元素查询的描述
        self.用户名 = page.get_by_role("textbox", name="账号")
        self.密码 = page.get_by_role("textbox", name="密码")
        self.同意隐私 = page.locator("label").filter(has_text="已阅读并同意").locator("span").nth(1)
        self.登录按钮 = page.get_by_role("button", name="登录")


    def 输入用户名(self, username):
        """输入用户名"""
        self.用户名.fill(username)

    def 输入密码(self, password):
        """输入密码"""
        self.密码.fill(password)

    def 选择同意隐私协议(self):
        """选择同意隐私协议"""
        self.同意隐私.check()

    def 点击登录按钮(self):
        """点击登录按钮"""
        self.登录按钮.click()

    def 登录店端(self, username, password):
        """登录"""
        self.goto(self.page_url)
        self.输入用户名(username)
        self.输入密码(password)
        self.选择同意隐私协议()
        self.点击登录按钮()
