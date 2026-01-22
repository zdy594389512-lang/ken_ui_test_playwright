# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 主页.py
@time: 2026-01-12 18:15
"""


from driver.base_page import BasePage


class 店端主页(BasePage):
    """店端登录页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.营业概况文字 = page.get_by_role("main")
        self.总览菜单 = page.get_by_text("总览")
