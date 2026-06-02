# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: shop_open_order_flow.py
@time: 2026-04-03
"""
from page_objects.店端.主菜单.店端_主页 import 店端主页
from page_objects.店端.开单模块.店端_开单主页 import 店端_开单主页


class ShopOpenOrderFlow:
    """店端开单业务流程封装"""

    def __init__(self, page):
        self.page = page
        self.shop_main_page = 店端主页(page)
        self.open_order_main_page = 店端_开单主页(page)
        self._manage_api_biz_utils = None

    def switch_open_order_type(self, order_type: str):
        """切换开单类型"""
        self.open_order_main_page.切换开单类型(order_type)

    def select_customer_for_open_order(self, customer_keyword: str):
        """在开单页搜索并选择客户。"""
        self.open_order_main_page.search_and_select_customer(customer_keyword)

    def search_product_add_and_settle(self, product_name: str):
        """搜索开卡商品，添加后进入开卡结算页。"""
        self.open_order_main_page.search_product_add_and_settle(product_name)

    def search_product_and_add_to_order(self, product_name: str):
        """消耗页搜索开单商品并添加到订单，不进入结算页。"""
        self.open_order_main_page.search_product_and_add_to_order(product_name)

    def add_product_ingredient(self, ingredient_name: str, dosage: str = "1"):
        """消耗页添加商品配料。"""
        self.open_order_main_page.add_product_ingredient(ingredient_name, dosage)

    def add_product_ingredient_if_present(self, ingredient_name: str, dosage: str = "1") -> bool:
        """消耗页有配料入口时添加商品配料，否则跳过。"""
        return self.open_order_main_page.add_product_ingredient_if_present(ingredient_name, dosage)

    def add_consume_employee_performance(self, sales_employee: str = None, service_employee: str = None):
        """消耗页添加员工业绩。"""
        self.open_order_main_page.add_consume_employee_performance(sales_employee, service_employee)

    def fill_consume_order_remark(self, order_remark: str):
        """消耗页填写单据备注。"""
        self.open_order_main_page.fill_consume_order_remark(order_remark)

    def consume_settle_and_wait_order_detail(self):
        """消耗页点击结算并等待订单明细页。"""
        self.open_order_main_page.consume_settle_and_wait_order_detail()

    def assert_consume_order_detail(
            self,
            customer_name: str,
            product_name: str,
            order_remark: str,
    ):
        """消耗订单明细页核心数据断言。"""
        self.open_order_main_page.assert_consume_order_detail(
            customer_name, product_name, order_remark
        )

    def whole_order_pay_by_wechat(self):
        """开卡结算页整单微信支付。"""
        self.open_order_main_page.whole_order_pay_by_wechat()

    def add_employee_performance(self, sales_employee: str = None, service_employee: str = None):
        """开卡结算页添加员工业绩。"""
        self.open_order_main_page.add_employee_performance(sales_employee, service_employee)

    def add_cashier_employee_performance(self, sales_employee: str = None, service_employee: str = None):
        """收银结算页添加员工业绩。"""
        self.open_order_main_page.add_cashier_employee_performance(sales_employee, service_employee)

    def has_cashier_unpaid_amount(self) -> bool:
        """收银结算页判断当前单据是否仍有欠款。"""
        return self.open_order_main_page.has_cashier_unpaid_amount()

    def fill_order_remark(self, order_remark: str):
        """开卡结算页填写单据备注。"""
        self.open_order_main_page.fill_order_remark(order_remark)

    def confirm_cashier_and_assert_card_item_order_detail(
            self,
            customer_name: str,
            card_item_name: str,
            order_remark: str,
    ):
        """收银结算页确认收银并断言卡项订单明细。"""
        self.open_order_main_page.confirm_cashier_and_assert_card_item_order_detail(
            customer_name, card_item_name, order_remark
        )

    def confirm_cashier_and_assert_order_detail(
            self,
            customer_name: str = None,
            product_name: str = None,
            order_remark: str = None,
    ):
        """开卡结算页确认收银并断言订单明细。"""
        self.open_order_main_page.confirm_cashier_and_assert_order_detail(customer_name, product_name, order_remark)

    def revoke_open_card_order(self):
        """订单明细页撤销开卡单。"""
        self.open_order_main_page.revoke_open_card_order()

    def revoke_consume_order(self):
        """订单明细页撤销消耗单。"""
        self.open_order_main_page.revoke_consume_order()
