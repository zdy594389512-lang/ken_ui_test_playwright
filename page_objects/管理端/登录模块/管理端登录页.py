# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 管理端登录页.py
@time: 2026-03-04
"""
from config import config
from driver.base_page import BasePage


class 管理端登录页(BasePage):
    """管理端登录页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.page_url = config.env_data.管理端数据.login_url

        self.用户名 = page.get_by_role("textbox", name="账号")
        self.密码 = page.get_by_role("textbox", name="密码")
        self.同意隐私 = page.locator("label").filter(has_text="已阅读并同意").locator("span").first
        self.记住密码 = page.locator("label").filter(has_text="记住密码").locator("span").first
        self.登录按钮 = page.get_by_role("button", name="登录")

    def 输入用户名(self, username):
        """输入用户名"""
        self.用户名.fill(username)

    def 输入密码(self, password):
        """输入密码"""
        self.密码.fill(password)

    def 选择同意隐私协议(self):
        """选择同意隐私协议"""
        self.同意隐私.click()

    def 选择记住密码(self):
        """选择记住密码"""
        self.记住密码.click()

    def 点击登录按钮(self):
        """点击登录按钮"""
        self.登录按钮.click()

    def 登录管理端(self, username, password):
        """登录管理端"""
        self.goto(self.page_url)
        self.输入用户名(username)
        self.输入密码(password)
        self.选择同意隐私协议()
        self.点击登录按钮()
        self.等待页面稳定()
