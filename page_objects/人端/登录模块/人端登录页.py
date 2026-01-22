# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端登录页.py
@time: 2026-01-12 14:55
"""
from config import settings
from driver.base_page import BasePage


class 人端登录(BasePage):

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.page_url = settings.biz_info("人端").login_url

        self.用户名 = page.get_by_role("textbox", name="账号")
        self.密码 = page.get_by_role("textbox", name="密码")
        self.登录按钮 = page.get_by_role("button", name="登录")
