# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: test_shop_open_order_cu_xiao__fen_zu_ren_xuan_ka.py
@time: 2026-05-06
"""
import time
import allure
import pytest

from config import config, logger


@allure.feature("店端 - 开卡模块")
@allure.story("开卡-促销卡_分组任选卡")
class TestShopOpenOrderCuXiaoFenZuRenXuanKa:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        logger.info("初始化开单模块...")
        self.flow = module_flow_factory_fixture("开单")

    @pytest.fixture
    def check_and_cleanup(self):
        """
        测试前置：检查开单是否已存在
        测试后置：删除测试创建的开单
        """
        yield

    @allure.title("开单页选择促销卡_分组任选卡客户")
    def test_check_and_cleanup(self, check_and_cleanup):
        open_order_data = config.test_data_shop.开单测试数据.开卡.促销卡_分组任选卡
        customer_name = open_order_data["客户姓名"]

        with allure.step("切换到开卡类型"):
            self.flow.switch_open_order_type("开卡")

        with allure.step(f"搜索并选择客户【{customer_name}】"):
            self.flow.select_customer_for_open_order(customer_name)

    @allure.title("测试开卡 - 促销卡_分组任选卡")
    def test_open_card_promotion_group_optional_card(self, check_and_cleanup):
        open_order_common_data = config.test_data_shop.开单测试数据
        open_order_data = open_order_common_data.开卡.促销卡_分组任选卡
        customer_name = open_order_data["客户姓名"]
        product_name = open_order_data["开卡商品"]
        sales_employee = open_order_common_data["销售岗员工"]
        service_employee = open_order_common_data["服务岗员工"]
        order_remark = open_order_common_data["单据备注"]

        with allure.step("切换到开卡类型"):
            self.flow.switch_open_order_type("开卡")

        with allure.step(f"搜索并选择客户【{customer_name}】"):
            self.flow.select_customer_for_open_order(customer_name)

        with allure.step(f"搜索并添加开卡商品【{product_name}】后进入结算页"):
            self.flow.search_product_add_and_settle(product_name)

        with allure.step("整单支付选择微信支付并确认"):
            self.flow.whole_order_pay_by_wechat()
            time.sleep(3)

        with allure.step("添加员工业绩"):
            self.flow.add_employee_performance(sales_employee, service_employee)

        with allure.step(f"填写单据备注【{order_remark}】"):
            self.flow.fill_order_remark(order_remark)

        with allure.step("点击确认收银并断言订单明细"):
            self.flow.confirm_cashier_and_assert_order_detail(customer_name, product_name, order_remark)

    @allure.title("撤销开卡单 - 促销卡_分组任选卡")
    def test_revoke_open_card_promotion_group_optional_card_order(self, check_and_cleanup):
        open_order_common_data = config.test_data_shop.开单测试数据
        open_order_data = open_order_common_data.开卡.促销卡_分组任选卡
        customer_name = open_order_data["客户姓名"]
        product_name = open_order_data["开卡商品"]
        sales_employee = open_order_common_data["销售岗员工"]
        service_employee = open_order_common_data["服务岗员工"]
        order_remark = open_order_common_data["单据备注"]

        with allure.step("切换到开卡类型"):
            self.flow.switch_open_order_type("开卡")

        with allure.step(f"搜索并选择客户【{customer_name}】"):
            self.flow.select_customer_for_open_order(customer_name)

        with allure.step(f"搜索并添加开卡商品【{product_name}】后进入结算页"):
            self.flow.search_product_add_and_settle(product_name)

        with allure.step("整单支付选择微信支付并确认"):
            self.flow.whole_order_pay_by_wechat()
            time.sleep(3)

        with allure.step("添加员工业绩"):
            self.flow.add_employee_performance(sales_employee, service_employee)

        with allure.step(f"填写单据备注【{order_remark}】"):
            self.flow.fill_order_remark(order_remark)

        with allure.step("点击确认收银并断言订单明细"):
            self.flow.confirm_cashier_and_assert_order_detail(customer_name, product_name, order_remark)

        with allure.step("撤销开卡单并确认"):
            self.flow.revoke_open_card_order()
