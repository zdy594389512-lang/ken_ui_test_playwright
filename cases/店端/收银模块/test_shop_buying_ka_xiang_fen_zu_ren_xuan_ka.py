# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: test_shop_buying_ka_xiang_fen_zu_ren_xuan_ka.py
@time: 2026-06-02
"""
import time
import allure
import pytest

from config import config, logger


@allure.feature("店端 - 收银模块")
@allure.story("收银-卡项-促销卡_分组任选卡")
class TestShopBuyingKaXiangFenZuRenXuanKa:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        logger.info("初始化收银模块...")
        self.flow = module_flow_factory_fixture("开单")
        self.flow.switch_open_order_type("收银")

    @pytest.fixture
    def check_and_cleanup(self):
        """
        测试前置：检查收银单是否已存在
        测试后置：删除测试创建的收银单
        """
        yield

    @allure.title("测试收银 - 卡项 - 促销卡_分组任选卡")
    def test_buying_card_item_group_optional_card(self, check_and_cleanup):
        self._create_group_optional_card_card_item_cashier_order()

    @allure.title("撤销收银单 - 卡项 - 促销卡_分组任选卡")
    def test_revoke_buying_card_item_group_optional_card_order(self, check_and_cleanup):
        self._create_group_optional_card_card_item_cashier_order()

        with allure.step("撤销收银单并确认"):
            self.flow.revoke_open_card_order()

    def _create_group_optional_card_card_item_cashier_order(self):
        open_order_common_data = config.test_data_shop.开单测试数据
        group_optional_card_data = open_order_common_data.开卡.促销卡_分组任选卡
        customer_name = group_optional_card_data["客户姓名"]
        card_item_name = group_optional_card_data["开卡商品"]
        order_detail_payment_text = "疗程卡支付:"
        sales_employee = open_order_common_data["销售岗员工"]
        service_employee = open_order_common_data["服务岗员工"]
        order_remark = open_order_common_data["单据备注"]

        with allure.step(f"搜索并选择客户【{customer_name}】"):
            self.flow.select_customer_for_open_order(customer_name)

        with allure.step("切换到卡项页签"):
            content_area = self.flow.page.locator("div.right").first
            content_area.wait_for(state="visible")
            content_area.get_by_text("卡项", exact=True).click()
            self.flow.page.wait_for_timeout(500)

        with allure.step(f"搜索并添加收银卡项【{card_item_name}】后进入结算页"):
            self.flow.search_product_add_and_settle(card_item_name)

        with allure.step("如有欠款，则整单支付选择微信支付并确认"):
            if self.flow.has_cashier_unpaid_amount():
                self.flow.whole_order_pay_by_wechat()
                time.sleep(3)
            else:
                logger.info("卡项收银结算页欠款为 0，跳过微信支付")

        with allure.step("添加员工业绩"):
            self.flow.add_cashier_employee_performance(sales_employee, service_employee)

        with allure.step(f"填写单据备注【{order_remark}】"):
            self.flow.fill_order_remark(order_remark)

        with allure.step("点击确认收银并断言订单明细"):
            self.flow.confirm_cashier_and_assert_card_item_order_detail(
                customer_name, order_detail_payment_text, order_remark
            )

        return customer_name, card_item_name, order_remark
