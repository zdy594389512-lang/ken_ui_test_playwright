# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_with_pom.py
@time: 2026-01-12 14:27
"""

import allure

from config import settings
from driver.asserts import 断言


@allure.feature("店端登录")
class TestDianLogin:

    @allure.step("店端登录成功")
    def test_dian_login_success(self, playwright_pages):
        # 加载数据
        user = settings.biz_info("店端").user
        pwd = settings.biz_info("店端").pwd

        # 开始测试
        店端登录页 = playwright_pages.店端登录页
        店端登录页.登录店端(user, pwd)

        店端主页 = playwright_pages.店端主页
        # 断言
        断言.元素可见(店端主页.总览菜单)
        断言.元素包含文本(店端主页.营业概况文字, "营业概况")

    def test_dian_login_fail(self, playwright_pages):
        店端登录页 = playwright_pages.店端登录页
        店端登录页.登录店端("", "")
        断言.元素可见(店端登录页.登录失败提示)