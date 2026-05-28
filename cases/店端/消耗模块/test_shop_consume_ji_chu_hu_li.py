# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: test_shop_consume_ji_chu_hu_li.py
@time: 2026-05-19
"""
import allure
import pytest

from config import config, logger


@allure.feature("店端 - 消耗模块")
@allure.story("消耗 - 基础护理")
class TestShopConsumeJiChuHuLi:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        logger.info("初始化消耗模块...")
        self.flow = module_flow_factory_fixture("开单")

    @allure.title("消耗页选择基础护理客户")
    def test_select_basic_care_customer_for_consume(self):
        basic_care_data = config.test_data_shop.开单测试数据.开卡.基础护理
        customer_name = basic_care_data["客户姓名"]

        with allure.step("切换到消耗类型"):
            self.flow.switch_open_order_type("消耗")

        with allure.step(f"搜索并选择客户【{customer_name}】"):
            self.flow.select_customer_for_open_order(customer_name)

    @allure.title("测试消耗 - 基础护理")
    def test_consume_basic_care(self):
        customer_name, product_name, order_remark = self._create_basic_care_consume_order()

        with allure.step("断言消耗订单明细页核心数据"):
            self.flow.assert_consume_order_detail(customer_name, product_name, order_remark)

    @allure.title("撤销消耗单 - 基础护理")
    def test_revoke_consume_basic_care_order(self):
        self._create_basic_care_consume_order()

        with allure.step("撤销消耗单并确认"):
            self.flow.revoke_consume_order()

    def _create_basic_care_consume_order(self):
        open_order_data = config.test_data_shop.开单测试数据
        basic_care_data = open_order_data.开卡.基础护理
        customer_name = basic_care_data["客户姓名"]
        product_name = basic_care_data["开卡商品"]
        ingredient_name = open_order_data["配料名称"]
        dosage = open_order_data["单次用量"]
        sales_employee = open_order_data["销售岗员工"]
        service_employee = open_order_data["服务岗员工"]
        order_remark = open_order_data["单据备注"]

        with allure.step("切换到消耗类型"):
            self.flow.switch_open_order_type("消耗")

        with allure.step(f"搜索并选择客户【{customer_name}】"):
            self.flow.select_customer_for_open_order(customer_name)

        with allure.step(f"搜索并添加消耗商品【{product_name}】"):
            self.flow.search_product_and_add_to_order(product_name)

        with allure.step(f"如有商品配料入口，则添加配料【{ingredient_name}】，单次用量填写【{dosage}】"):
            self.flow.add_product_ingredient_if_present(ingredient_name, dosage)

        with allure.step("添加员工业绩"):
            self.flow.add_consume_employee_performance(sales_employee, service_employee)

        with allure.step(f"填写单据备注【{order_remark}】"):
            self.flow.fill_consume_order_remark(order_remark)

        with allure.step("点击结算并进入订单明细页"):
            self.flow.consume_settle_and_wait_order_detail()

        return customer_name, product_name, order_remark
