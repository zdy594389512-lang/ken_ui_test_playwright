# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_manage_login.py
@time: 2026-03-06 22:13
"""
import allure
import pytest

from config import config
from driver.asserts import 断言


@allure.feature("管理端 - 登录")
@allure.story("管理端登录")
class TestManageLogin:

    @pytest.fixture(autouse=True)
    def setup_flow(self, pages_manager):
        from flows.管理端.base_manage_flow import BaseManageFlow
        self.flow = BaseManageFlow(pages_manager.page)

    @allure.title("使用正确账号密码登录管理端")
    def test_login_with_valid_credentials(self):
        """
        测试场景: 管理端正常登录
        验证点:
            1. 登录成功
            2. 成功进入主页
        """
        with allure.step("执行登录"):
            result = self.flow.login(
                config.env_data.管理端数据.user,
                config.env_data.管理端数据.pwd
            )

        with allure.step("验证登录成功"):
            # 断言1: 登录流程执行成功
            assert result["success"], f"登录失败: {result.get('message', '')}"

            # 断言2: 页面状态 - 成功进入主页
            is_on_home = self.flow.home_page.验证在主页()
            assert is_on_home, "登录后未成功进入主页"

            # 断言3: 验证主页关键元素可见
            断言.元素可见(self.flow.home_page.客户菜单)

            allure.attach(
                f"登录账号: {config.env_data.管理端数据.user}\n"
                f"登录结果: {result.get('message')}",
                "登录信息",
                allure.attachment_type.TEXT
            )

    @allure.title("使用错误密码登录失败")
    def test_login_with_invalid_password(self):
        """
        测试场景: 使用错误密码登录
        验证点:
            1. 登录失败
            2. 显示错误提示
        """
        with allure.step("使用错误密码执行登录"):
            result = self.flow.login(
                config.env_data.管理端数据.user,
                "WrongPassword123"
            )

        with allure.step("验证登录失败及错误提示"):
            # 断言: 登录应该失败
            assert not result["success"], "使用错误密码登录应该失败，怎么返回登录成功了？"

            # 断言: 错误类型应该是 login_error
            assert result.get("error_type") == "login_error", (
                f"错误类型不匹配，期望 'login_error'，实际 '{result.get('error_type')}'"
            )

            # 断言: 验证错误提示内容包含"密码错误"
            error_message = result.get("message", "")
            assert "密码错误" in error_message, f"错误提示不匹配，期望包含 '密码错误'，实际: '{error_message}'"

            allure.attach(
                f"登录账号: {config.env_data.管理端数据.user}\n"
                f"错误类型: {result.get('error_type')}\n"
                f"错误信息: {error_message}",
                "登录失败验证",
                allure.attachment_type.TEXT
            )
