# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: conftest.py
@time: 2026-03-12
"""
import os
from typing import Dict, Any

import allure
import pytest

from config import config, logger, playwright_videos_dir
from flows.人端.emp_appointment_management_fow import EmpAppointmentManagementFlow
from flows.人端.emp_home_flow import EmpHomeFlow

# iPhone 12 配置
IPHONE_12_CONFIG = {
    "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1",
    "viewport": {"width": 390, "height": 664},
    "device_scale_factor": 3,
    "is_mobile": True,
    "has_touch": True,
}

# iPhone 11 Pro 配置（刘海屏）
IPHONE_11_PRO_CONFIG = {
    "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1",
    "viewport": {"width": 375, "height": 812},
    "device_scale_factor": 3,
    "is_mobile": True,
    "has_touch": True,
}

# iPhone SE 配置（传统小屏）
IPHONE_SE_CONFIG = {
    "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1",
    "viewport": {"width": 375, "height": 667},
    "device_scale_factor": 2,
    "is_mobile": True,
    "has_touch": True,
}

# Pixel 5 配置（Android）
PIXEL_5_CONFIG = {
    "user_agent": "Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.77 Mobile Safari/537.36",
    "viewport": {"width": 393, "height": 851},
    "device_scale_factor": 2.75,
    "is_mobile": True,
    "has_touch": True,
}


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: Dict[str, Any]) -> Dict[str, Any]:
    """
    人端：继承基础配置，覆盖移动端特有参数
    """
    default_device = "iPhone 12"
    # 从环境变量选择设备
    device_name = os.getenv("MOBILE_DEVICE", default_device)

    # 选择设备配置
    device_configs = {
        "iPhone 12": IPHONE_12_CONFIG,
        "iPhone 11 Pro": IPHONE_11_PRO_CONFIG,
        "iPhone SE": IPHONE_SE_CONFIG,
        "Pixel 5": PIXEL_5_CONFIG,
    }

    if device_name not in device_configs:
        logger.warning(f"设备 {device_name} 未定义，使用默认 {default_device}")
        device_name = default_device

    device = device_configs.get(device_name, IPHONE_12_CONFIG)

    viewport = device["viewport"]
    logger.info(f"人端测试：使用设备 {device_name}，视口 {viewport}")

    return {
        **browser_context_args,
        **device,
        "locale": "zh-CN",
        "timezone_id": "Asia/Shanghai",
        "permissions": ["clipboard-read", "clipboard-write", "microphone", "geolocation"],
        "record_video_dir": str(playwright_videos_dir),
        "record_video_size": viewport,
    }


def _enter_module(base_emp_flow_fixture, module_name: str):
    """
    通用进入模块逻辑
    """
    with allure.step(f"【前置】进入 {module_name} 模块"):
        enter_result = base_emp_flow_fixture.enter_module(module_name)
        if not enter_result["success"]:
            pytest.skip(f"进入{module_name}模块失败: {enter_result.get('message', '')}")
        logger.info(enter_result.get('message'))


@pytest.fixture
def base_emp_flow_fixture(pages_manager):
    """
    人端基础Flow
    提供登录和导航功能
    """
    from flows.人端.base_emp_flow import BaseEmpFlow

    flow = BaseEmpFlow(pages_manager.page)

    with allure.step("【前置】登录人端"):
        result = flow.login(
            config.env_data.人端数据.user,
            config.env_data.人端数据.pwd
        )
        if not result["success"]:
            pytest.skip(f"登录失败，跳过所有测试: {result.get('message', '')}")

    with allure.step("【前置】验证进入主页"):
        is_on_home = flow.home_page.验证在主页()
        if not is_on_home:
            pytest.skip("登录后未进入主页，跳过所有测试")

    yield flow


@pytest.fixture
def customer_flow_fixture(base_emp_flow_fixture):
    """
    客户业务Flow
    依赖base_emp_flow_fixture，完成登录和进入客户宝模块
    """
    from flows.人端.emp_customer_flow import EmpCustomerFlow
    flow = EmpCustomerFlow(base_emp_flow_fixture.page)

    enter_module_name = "客户宝"

    _enter_module(base_emp_flow_fixture, enter_module_name)

    # 验证在客户宝页面
    is_on_bao = flow.customer_bao_page.验证在客户宝页()

    if not is_on_bao:
        pytest.skip("未进入客户宝页面，跳过客户模块的测试")

    logger.info("客户模块初始化完成:进入客户宝")
    yield flow



@pytest.fixture
def module_flow_factory_fixture(base_emp_flow_fixture):
    """
    通用模块进入 fixture，通过参数指定模块名称
    """
    from flows.人端.emp_customer_flow import EmpCustomerFlow

    def _create_flow(module_name: str):
        # 进入指定模块
        _enter_module(base_emp_flow_fixture, module_name)

        # 根据模块名,初始化对应 Flow
        if module_name == "客户宝":
            flow = EmpCustomerFlow(base_emp_flow_fixture.page)
            is_on_page = flow.customer_bao_page.验证在客户宝页()
        elif module_name == "运营宝":
            # todo: 实现运营宝模块
            pass
            is_on_page = True
        elif module_name == "首页":
            flow = EmpHomeFlow(base_emp_flow_fixture.page)
            is_on_page = flow.home_page.验证在主页()
        else:
            raise ValueError(f"不支持的模块: {module_name}")

        if not is_on_page:
            pytest.skip(f"未成功进入 {module_name} 模块，跳过相关测试")

        logger.info(f"{module_name} 模块初始化完成")
        return flow

    return _create_flow