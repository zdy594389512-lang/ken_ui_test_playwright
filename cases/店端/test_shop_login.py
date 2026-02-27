# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_shop_login.py
@time: 2026-01-12 14:27
"""

import allure

from config import config
from driver.asserts import 断言


@allure.feature("店端-登录模块")
class TestShopLogin:

    @allure.title("输入正确用户名密码,店端登录成功")
    def test_dian_login_success(self, pages_manager):
        # 加载数据
        user = config.env_data.店端数据.user
        pwd = config.env_data.店端数据.pwd

        # 开始测试
        店端登录页 = pages_manager.店端登录页
        店端登录页.登录店端(user, pwd)

        店端主页 = pages_manager.店端主页
        # 断言
        断言.元素可见(店端主页.总览菜单)
        断言.元素包含文本(店端主页.营业概况文字, "营业概况1")

    @allure.title("输入空用户名密码，店端登录失败")
    def test_dian_login_fail(self, pages_manager):
        店端登录页 = pages_manager.店端登录页
        店端登录页.登录店端("", "")
        断言.元素可见(店端登录页.登录失败提示)
