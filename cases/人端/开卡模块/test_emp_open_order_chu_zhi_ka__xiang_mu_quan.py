# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_emp_open_order_chu_zhi_ka__xiang_mu_quan.py
@time: 2026-04-29 22:29
"""


import re

import allure
import pytest

from config import config, logger
from flows.人端.emp_open_order_flow import EmpOpenOrderFlow

# 测试数据
open_order_data = config.test_data_emp.开单测试数据.开卡.储值卡_项目券


@allure.feature("人端 - 开卡模块")
@allure.story("开卡 - 储值卡-项目券")
class TestEmpOpenOrderChuZhiKa__XiangMuQuan:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        global open_order_data

        # 进入客户宝
        customer_name = open_order_data['客户姓名']
        self.flow_ke_hu_bao = module_flow_factory_fixture("客户宝")
        result_customer_detail = self.flow_ke_hu_bao.view_customer_detail(customer_name)
        if not result_customer_detail.success:
            pytest.skip(f"进入客户详情页失败：{result_customer_detail.message}")

        # 从客户宝 进入 开卡起始页
        result_open_order = self.flow_ke_hu_bao.enter_customer_order_menu('开卡')
        if not result_open_order['success']:
            pytest.skip(f"进入开卡页失败：{result_open_order['message']}")

        self.flow_emp_open_order = EmpOpenOrderFlow(result_open_order['page'])

        # 验证处于开卡-起始页
        result_order_init_page = self.flow_emp_open_order.open_order_init_page.验证在人端_开卡_起始页()
        if not result_order_init_page["success"]:
            pytest.skip(f"未进入开卡-起始页：{result_order_init_page['message']}")

    @pytest.fixture
    def check_and_cleanup(self):
        """
        测试前置：检查开单是否已存在
        测试后置：删除测试创建的开单
        """
        pass

    def normalize_price(self, price_str):
        """
        去除货币符号、千分位逗号和空格，提取纯数字部分
        例如: '¥1,000.00' -> '1000.00'
              '1,000.00'   -> '1000.00'
        """
        if not price_str:
            return ""
        # 移除常见货币符号和千分位逗号
        cleaned = re.sub(r'[¥$,\s]', '', str(price_str))
        return cleaned

    @allure.title("测试人端-开卡订单（储值卡-项目券）")
    def test_open_order_chu_zhi_ka__xiang_mu_quan(self, check_and_cleanup):
        """测试开卡 - 储值卡-充值卡"""
        global open_order_data
        product_name = open_order_data['开卡商品']
        customer_name = open_order_data['客户姓名']

        with allure.step("添加待开单商品"):
            res_add_product = self.flow_emp_open_order.select_product_to_order(product_name)
            assert res_add_product['success'], f"添加商品[{product_name}]失败：{res_add_product['message']}"
            assert int(res_add_product[
                           'selected_product_num']) >= 1, f"待开单商品[{product_name}]添加失败：商品条数为{res_add_product['selected_product_num']}"

        with allure.step("提交开卡订单"):
            res_submit_order = self.flow_emp_open_order.submit_from_order_init_page()
            assert res_submit_order['success'], f"提交开卡订单失败：{res_submit_order['message']}"

            logger.info(f"提交订单结果：{res_submit_order}")
            total_price = res_submit_order['total_price']

        with allure.step("分配业绩"):
            res_assign_achievement = self.flow_emp_open_order.assign_achievement()
            assert res_assign_achievement['success'], f"分配业绩失败：{res_assign_achievement['message']}"

        with allure.step("支付订单"):
            res_pay_order = self.flow_emp_open_order.pay_order()
            assert res_pay_order['success'], f"支付订单失败：{res_pay_order['message']}"

        with allure.step("确认开卡并提交"):
            res_confirm_order = self.flow_emp_open_order.confirm_order()
            assert res_confirm_order['success'], f"确认开卡并提交失败：{res_confirm_order['message']}"

        with allure.step("验证开卡后跳转到：订单详情页"):
            res_verify_order = self.flow_emp_open_order.open_order_detail_page.验证在人端_开卡_订单详情页()
            assert res_verify_order['success'], f"验证开卡后跳转订单详情页失败：{res_verify_order['message']}"

        with allure.step("验证开卡后，订单详情页客户信息正确"):
            res_customer_info = self.flow_emp_open_order.open_order_detail_page.获取开单客户信息()
            allure.attach(res_customer_info, name="订单详情页客户信息", attachment_type=allure.attachment_type.TEXT)
            assert customer_name in res_customer_info, f"订单详情页未包含客户[{customer_name}]，实际内容：{res_customer_info}"

        with allure.step("验证开卡后，订单状态：已完成"):
            res_order_status = self.flow_emp_open_order.open_order_detail_page.获取开单状态行信息()
            assert "已完成" in res_order_status, f"订单状态未包含已完成，实际内容：{res_order_status}"



        with allure.step("验证开卡后，订单详情各字段正确"):
            res_order_content = self.flow_emp_open_order.open_order_detail_page.获取开单内容()
            allure.attach(res_order_content, name="订单详情页商品信息", attachment_type=allure.attachment_type.TEXT)

            # 1. 标准化期望值
            expected_total_price_normalized = self.normalize_price(total_price)
            actual_normalized = self.normalize_price(res_order_content)

            assert product_name in res_order_content, f"订单详情页未包含商品[{product_name}]，实际内容：{res_order_content}"
            assert expected_total_price_normalized in res_order_content, f"订单详情页未包含总金额[{total_price}]，实际内容：{res_order_content}"

        with allure.step("订单详情展示"):
            res_order_info = self.flow_emp_open_order.open_order_detail_page.获取订单信息()
            allure.attach(str(res_order_info), name="订单详情页订单信息", attachment_type=allure.attachment_type.TEXT)

