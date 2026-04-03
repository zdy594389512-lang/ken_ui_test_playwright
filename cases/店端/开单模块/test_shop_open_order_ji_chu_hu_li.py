# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_shop_open_order_ji_chu_hu_li.py
@time: 2026-04-03 12:46
"""
import allure
import pytest

from config import logger


@allure.feature("店端 - 开单模块")
@allure.story("开卡-基础护理")
class TestShopOpenOrderJiChuHuLi:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        logger.info("初始化开单模块...")
        # 初始化开单flow
        self.flow = module_flow_factory_fixture("开单")

    @pytest.fixture
    def check_and_cleanup(self):
        """
        测试前置：检查开单是否已存在
        测试后置：删除测试创建的开单
        """

    def test_check_and_cleanup(self, check_and_cleanup):
        self.flow.switch_open_order_type("收银")
        self.flow.switch_open_order_type("开卡")
