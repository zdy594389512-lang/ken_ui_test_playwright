# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: conftest.py
@time: 2026-03-11
"""

import allure
import pytest

from config import config, logger


def _enter_module(base_shop_flow_fixture, module_name: str):
    """
    通用进入模块逻辑
    """
    with allure.step(f"【前置】进入 {module_name} 模块"):
        enter_result = base_shop_flow_fixture.enter_module(module_name)
        if not enter_result["success"]:
            pytest.skip(f"进入{module_name}模块失败: {enter_result.get('message', '')}")
        logger.info(enter_result.get('message'))


@pytest.fixture
def base_shop_flow_fixture(pages_manager):
    """
    店端基础Flow
    提供登录和导航功能
    """
    from flows.店端.base_shop_flow import BaseShopFlow

    flow = BaseShopFlow(pages_manager.page)

    with allure.step("【前置】登录店端"):
        result = flow.login(
            config.env_data.店端数据.user,
            config.env_data.店端数据.pwd
        )
        if not result["success"]:
            pytest.skip(f"登录失败，跳过所有测试: {result.get('message', '')}")

    with allure.step("【前置】验证进入主页"):
        is_on_home = flow.home_page.验证在主页()
        if not is_on_home:
            pytest.skip("登录后未进入主页，跳过所有测试")

    yield flow


@pytest.fixture
def customer_flow_fixture(base_shop_flow_fixture):
    """
    客户业务Flow
    依赖base_shop_flow_fixture，完成登录和进入客户模块
    """
    from flows.店端.shop_customer_flow import ShopCustomerFlow
    flow = ShopCustomerFlow(base_shop_flow_fixture.page)

    enter_module_name = "客户"

    _enter_module(base_shop_flow_fixture, enter_module_name)

    # 验证在客户列表页
    is_on_list = flow.customer_list_page.验证在客户列表页()

    if not is_on_list:
        pytest.skip("未进入客户列表页，跳过客户模块的测试")

    logger.info("客户模块初始化完成:进入客户")
    yield flow


@pytest.fixture
def order_flow_fixture(base_shop_flow_fixture):
    from flows.店端.shop_order_flow import ShopOrderFlow
    flow = ShopOrderFlow(base_shop_flow_fixture.page)

    enter_module_name = "查单"

    _enter_module(base_shop_flow_fixture, enter_module_name)

    # 验证在客户列表页
    is_on_list = flow.order_list_page.验证在订单列表页()

    if not is_on_list:
        pytest.skip("未进入查单列表页，跳过查单模块的测试")

    logger.info("查单模块初始化完成:进入查单")
    yield flow


@pytest.fixture
def module_flow_factory_fixture(base_shop_flow_fixture):
    """
    通用模块进入 fixture，通过参数指定模块名称
    """
    from flows.店端.shop_customer_flow import ShopCustomerFlow
    from flows.店端.shop_open_order_flow import ShopOpenOrderFlow
    from flows.店端.shop_schedule_flow import ShopScheduleFlow

    def _create_flow(module_name: str):
        # 进入指定模块
        _enter_module(base_shop_flow_fixture, module_name)

        # 根据模块名,初始化对应 Flow
        if module_name == "客户":
            flow = ShopCustomerFlow(base_shop_flow_fixture.page)
            is_on_page = flow.customer_list_page.验证在客户列表页()
        elif module_name == "开单":
            flow = ShopOpenOrderFlow(base_shop_flow_fixture.page)
            is_on_page = flow.open_order_main_page.验证在开单主页()
        elif module_name == "预约":
            flow = ShopScheduleFlow(base_shop_flow_fixture.page)
            is_on_page = flow.schedule_main_page.验证在预约主页()
        else:
            raise ValueError(f"不支持的模块: {module_name}")

        if not is_on_page:
            pytest.skip(f"未成功进入 {module_name} 列表页，跳过相关测试")

        logger.info(f"{module_name} 模块初始化完成")
        return flow

    return _create_flow