# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_emp_login.py
@time: 2026-03-18
"""
import allure
import pytest

from config import config


@allure.feature("人端 - 登录模块")
@allure.story("人端登录")
class TestEmpLogin:

    @pytest.fixture(autouse=True)
    def setup_flow(self, pages_manager):
        """初始化人端基础流程"""
        from flows.人端.base_emp_flow import BaseEmpFlow
        self.flow = BaseEmpFlow(pages_manager.page)

    @allure.title("使用正确账号密码登录人端")
    def test_emp_login_success(self):
        """
        测试场景: 人端正常登录
        验证点:
            1. 登录成功
            2. 成功进入主页
            3. 主页关键元素可见
        """
        with allure.step("执行登录"):
            result = self.flow.login(
                config.env_data.人端数据.user,
                config.env_data.人端数据.pwd
            )

        with allure.step("验证登录成功"):
            # 断言1: 登录流程执行成功
            assert result["success"], f"登录失败: {result.get('message', '')}"

            # 断言2: 页面状态 - 成功进入主页
            is_on_home = self.flow.home_page.验证在主页()
            assert is_on_home, "登录后未成功进入主页"

            allure.attach(
                f"登录账号: {config.env_data.人端数据.user}\n"
                f"登录结果: {result.get('message')}",
                "登录信息",
                allure.attachment_type.TEXT
            )

    @allure.title("使用空密码登录失败")
    def test_emp_login_with_empty_password(self):
        """
        测试场景: 使用空密码登录
        验证点:
            1. 登录失败
            2. 显示错误提示
        """
        with allure.step("使用空密码执行登录"):
            result = self.flow.login(
                config.env_data.人端数据.user,
                ""
            )

        with allure.step("验证登录失败及错误提示"):
            # 断言1: 登录应该失败
            assert not result["success"], "使用空密码登录应该失败"

            # 断言2: 验证错误提示
            error_message = result.get("message", "")
            assert "密码" in error_message or "不能为空" in error_message or "错误" in error_message, (
                f"错误提示不匹配，期望包含密码相关提示，实际: '{error_message}'"
            )

            allure.attach(
                f"登录账号: {config.env_data.人端数据.user}\n"
                f"错误信息: {error_message}",
                "登录失败验证",
                allure.attachment_type.TEXT
            )

    @allure.title("使用错误密码登录失败")
    def test_emp_login_with_invalid_password(self):
        """
        测试场景: 使用错误密码登录
        验证点:
            1. 登录失败
            2. 显示错误提示
        """
        with allure.step("使用错误密码执行登录"):
            result = self.flow.login(
                config.env_data.人端数据.user,
                "WrongPassword123"
            )

        with allure.step("验证登录失败及错误提示"):
            # 断言1: 登录应该失败
            assert not result["success"], "使用错误密码登录应该失败"

            # 断言2: 验证错误提示
            error_message = result.get("message", "")
            assert "密码" in error_message or "错误" in error_message or "失败" in error_message, (
                f"错误提示不匹配，期望包含密码错误相关提示，实际: '{error_message}'"
            )

            allure.attach(
                f"登录账号: {config.env_data.人端数据.user}\n"
                f"错误信息: {error_message}",
                "登录失败验证",
                allure.attachment_type.TEXT
            )
