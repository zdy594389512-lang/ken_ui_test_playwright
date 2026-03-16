import time

import allure
import pytest

from config import config, logger
from flows.管理端.product_flow import  ProductFlow


@allure.feature("管理端 - 商品管理")
@allure.story("商品查询")
class TestProductSearch:

    @pytest.fixture(autouse=True)
    def setup_flow(self, pages_manager):
        """初始化流程，登录并进入商品模块"""
        self.flow = ProductFlow(pages_manager.page)

        with allure.step("登录管理端"):
            self.flow.login(
                config.env_data.管理端数据.user,
                config.env_data.管理端数据.pwd
            )

        with allure.step("进入商品模块"):
            self.flow.enter_product_module()

    def test_create_product(self):
        """
        测试场景: 产品类型切换
        """
        items = ['产品']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.create_product("新建商品")

            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"客户姓名: {customer_info['姓名']}\n"
                f"客户手机号: {customer_info['手机号']}\n"
                f"创建结果: {result.message}",
                "客户创建信息",
                allure.attachment_type.TEXT
            )