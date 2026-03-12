# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: page_manager.py
@time: 2026-01-12 14:09
"""
from playwright.sync_api import Page

from driver.base_page import BasePage
from page_objects.人端.登录模块.人端登录页 import 人端登录
from page_objects.店端.主菜单.店端_主页 import 店端主页
from page_objects.店端.登录模块.店端登录页 import 店端登录页
from page_objects.saas_pc.pc_login.pcLoginPage import pc_login_class
from page_objects.saas_pc.pc_login.mainPage import pc_main_page


class PageManager:
    # 依赖注入
    店端登录页: 店端登录页 = 店端登录页
    人端登录页: 人端登录 = 人端登录
    店端主页: 店端主页 = 店端主页
    PcLoginPage: pc_login_class = pc_login_class
    PcMainPage: pc_main_page = pc_main_page

    def __init__(self, page: Page):
        self.page = page

    def __getattribute__(self, item):
        attr = object.__getattribute__(self, item)
        if isinstance(attr, type) and issubclass(attr, BasePage):
            instance = attr(self.page)
            setattr(self, item, instance)
            return instance
        return attr
