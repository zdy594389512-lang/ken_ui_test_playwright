# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: conftest.py
@time: 2026-03-06 23:02
"""

import allure
import pytest

from config import config, logger


def _enter_module(base_manage_flow_fixture, module_name: str):
    """
    通用进入模块逻辑
    """
    with allure.step(f"【前置】进入 {module_name} 模块"):
        enter_result = base_manage_flow_fixture.enter_module(module_name)
        if not enter_result["success"]:
            pytest.skip(f"进入{module_name}模块失败: {enter_result.get('message', '')}")
        # 记录进入模块成功的日志
        logger.info(enter_result.get('message'))


# @pytest.fixture(scope="session")
@pytest.fixture
def base_manage_flow_fixture(pages_manager):
    """
    管理端基础Flow
    提供登录和导航功能
    """
    from flows.管理端.base_manage_flow import BaseManageFlow

    flow = BaseManageFlow(pages_manager.page)

    with allure.step("【前置】登录管理端"):
        result = flow.login(
            config.env_data.管理端数据.user,
            config.env_data.管理端数据.pwd
        )
        if not result["success"]:
            pytest.skip(f"登录失败，跳过所有测试: {result.get('message', '')}")

    with allure.step("【前置】验证进入主页"):
        is_on_home = flow.home_page.验证在主页()
        if not is_on_home:
            pytest.skip("登录后未进入主页，跳过所有测试")

    yield flow


@pytest.fixture
def customer_flow_fixture(base_manage_flow_fixture):
    """
    客户业务Flow
    依赖base_manage_flow_fixture，完成登录和进入客户模块
    """
    from flows.管理端.manage_customer_flow import CustomerFlow
    flow = CustomerFlow(base_manage_flow_fixture.page)

    enter_module_name = "客户"

    _enter_module(base_manage_flow_fixture, enter_module_name)

    # 验证在客户列表页
    is_on_list = flow.customer_list_page.验证在客户列表页()

    if not is_on_list:
        pytest.skip("未进入客户列表页，跳过客户模块的测试")

    yield flow

@pytest.fixture
def schedule_flow_fixture(base_manage_flow_fixture):
    """预约业务 Flow，依赖基础登录并进入设置模块"""
    from flows.管理端.manage_schedule_flow import ManageScheduleFlow

    flow = ManageScheduleFlow(base_manage_flow_fixture.page)
    _enter_module(base_manage_flow_fixture, "设置")
    yield flow
