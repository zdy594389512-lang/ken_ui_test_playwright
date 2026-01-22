# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 店端登录页.py
@time: 2026-01-12 12:05
"""

from config import settings
from driver.base_page import BasePage


class 店端登录页(BasePage):
    """店端登录页"""

    # 为了页面稳定性，可在需要的page重写goto方法，增加locator可见、或wait_for_response等待

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.page_url = settings.biz_info("店端").login_url

        # locator对象:不是实际的dom元素，而是元素查询的描述
        self.用户名 = page.get_by_role("textbox", name="账号")
        self.密码 = page.get_by_role("textbox", name="密码")
        self.同意隐私 = page.locator("label").filter(has_text="已阅读并同意").locator("span").nth(1)
        self.登录按钮 = page.get_by_role("button", name="登录")

    def 登录店端(self, username, password):
        """登录"""
        self.goto(self.page_url)
        self.用户名.fill(username)
        self.密码.fill(password)
        self.同意隐私.check()
        self.登录按钮.click()
