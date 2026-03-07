# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_shop_login.py
@time: 2026-01-12 14:27
"""

import allure
import pytest

from config import config
from driver.asserts import 断言


@allure.feature("店端 - 登录模块")
@allure.story("店端登录")
class TestShopLogin:

    @pytest.fixture(autouse=True)
    def setup_flow(self, pages_manager):
        """初始化店端基础流程"""
        from flows.店端.base_shop_flow import BaseShopFlow
        self.flow = BaseShopFlow(pages_manager.page)

    @allure.title("使用正确账号密码登录店端")
    def test_shop_login_success(self):
        """
        测试场景: 店端正常登录
        验证点:
            1. 登录成功
            2. 成功进入主页
            3. 主页关键元素可见
        """
        with allure.step("执行登录"):
            result = self.flow.login(
                config.env_data.店端数据.user,
                config.env_data.店端数据.pwd
            )

        with allure.step("验证登录成功"):
            # 断言1: 登录流程执行成功
            assert result["success"], f"登录失败: {result.get('message', '')}"

            # 断言2: 页面状态 - 成功进入主页
            is_on_home = self.flow.验证在主页()
            assert is_on_home, "登录后未成功进入主页"

            # 断言3: 验证主页关键元素可见
            断言.元素可见(self.flow.home_page.总览菜单)

            allure.attach(
                f"登录账号: {config.env_data.店端数据.user}\n"
                f"登录结果: {result.get('message')}",
                "登录信息",
                allure.attachment_type.TEXT
            )

    @allure.title("使用空密码登录失败")
    def test_shop_login_with_empty_password(self):
        """
        测试场景: 使用空密码登录
        验证点:
            1. 登录失败
            2. 显示"密码或验证码不能为空"错误提示
            3. 错误类型为 empty_password
        """
        with allure.step("使用空密码执行登录"):
            result = self.flow.login(
                config.env_data.店端数据.user,
                ""
            )

        with allure.step("验证登录失败及错误提示"):
            # 断言1: 登录应该失败
            assert not result["success"], "使用空密码登录应该失败"

            # 断言2: 错误类型应该是 empty_password
            assert result.get("error_type") == "empty_password", (
                f"错误类型不匹配，期望 'empty_password'，实际 '{result.get('error_type')}'"
            )

            # 断言3: 验证错误提示内容包含"密码或验证码不能为空"
            error_message = result.get("message", "")
            assert "密码或验证码不能为空" in error_message, (
                f"错误提示不匹配，期望包含 '密码或验证码不能为空'，实际: '{error_message}'"
            )

            # 断言4: 验证错误提示元素可见
            断言.元素可见(self.flow.login_page.密码为空提示)

            allure.attach(
                f"登录账号: {config.env_data.店端数据.user}\n"
                f"错误类型: {result.get('error_type')}\n"
                f"错误信息: {error_message}",
                "登录失败验证",
                allure.attachment_type.TEXT
            )

    @allure.title("使用错误密码登录失败")
    def test_shop_login_with_invalid_password(self):
        """
        测试场景: 使用错误密码登录
        验证点:
            1. 登录失败
            2. 显示"密码错误"错误提示
            3. 错误类型为 wrong_password
        """
        with allure.step("使用错误密码执行登录"):
            result = self.flow.login(
                config.env_data.店端数据.user,
                "WrongPassword123"
            )

        with allure.step("验证登录失败及错误提示"):
            # 断言1: 登录应该失败
            assert not result["success"], "使用错误密码登录应该失败"

            # 断言2: 错误类型应该是 wrong_password
            assert result.get("error_type") == "wrong_password", (
                f"错误类型不匹配，期望 'wrong_password'，实际 '{result.get('error_type')}'"
            )

            # 断言3: 验证错误提示内容包含"密码错误"
            error_message = result.get("message", "")
            assert "密码错误" in error_message, (
                f"错误提示不匹配，期望包含 '密码错误'，实际: '{error_message}'"
            )

            # 断言4: 验证错误提示元素可见
            断言.元素可见(self.flow.login_page.密码错误提示)

            allure.attach(
                f"登录账号: {config.env_data.店端数据.user}\n"
                f"错误类型: {result.get('error_type')}\n"
                f"错误信息: {error_message}",
                "登录失败验证",
                allure.attachment_type.TEXT
            )
