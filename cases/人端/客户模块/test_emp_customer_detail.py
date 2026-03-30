# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_emp_customer_detail.py
@time: 2026-03-12
"""
import allure
import pytest

from config import config, logger
from driver.asserts import 断言


@allure.feature("人端 - 客户宝")
@allure.story("客户详情查看")
class TestEmpCustomerDetail:
    """人端客户详情测试类"""

    @pytest.fixture(autouse=True)
    def setup_flow(self, customer_flow_fixture):
        """使用customer_flow_fixture，自动完成登录和进入客户宝模块"""
        self.flow = customer_flow_fixture

    @allure.title("查看客户信息")
    def test_view_customer_info(self):
        """
        测试场景: 客户详情 - 查看客户信息
        验证点:
            1. 能够进入客户详情页
            2. 客户基本信息显示正确（姓名、会员级别、状态）
            3. 客户资产信息显示正确（余额、积分、优惠券、卡项）
        """
        # 获取测试数据
        customer_data = config.test_data_emp.客户测试数据.客户详情
        customer_name = customer_data["姓名"]
        expected_phone = customer_data.get("手机号", "")

        with allure.step(f"进入客户详情页: {customer_name}"):
            result = self.flow.view_customer_detail(customer_name)
            assert result.success, f"进入客户详情页失败: {result.message}"

            # 验证客户姓名
            assert result.customer_name == customer_name, (
                f"客户姓名不匹配: 期望 '{customer_name}', 实际 '{result.customer_name}'"
            )

            # 验证会员级别存在
            assert result.member_level, "会员级别为空"

            allure.attach(
                f"客户姓名: {result.customer_name}\n"
                f"会员级别: {result.member_level}",
                "客户基本信息验证",
                allure.attachment_type.TEXT
            )

        with allure.step("查看客户资产信息"):
            # 验证客户资产模块存在
            assert self.flow.customer_detail_page.客户资产标题.is_visible(), "客户资产标题未显示"

            # 验证资产要素可见
            assert self.flow.customer_detail_page.余额.is_visible(), "余额未显示"
            assert self.flow.customer_detail_page.积分.is_visible(), "积分未显示"
            assert self.flow.customer_detail_page.优惠券.is_visible(), "优惠券未显示"
            assert self.flow.customer_detail_page.卡项.is_visible(), "卡项未显示"

            allure.attach(
                "客户资产要素验证通过",
                "客户资产信息验证",
                allure.attachment_type.TEXT
            )

        with allure.step("验证页面元素可见"):
            # 验证快捷操作按钮存在
            assert self.flow.customer_detail_page.预约按钮.is_visible(), "预约按钮未显示"
            assert self.flow.customer_detail_page.收银按钮.is_visible(), "收银按钮未显示"
            assert self.flow.customer_detail_page.开卡按钮.is_visible(), "开卡按钮未显示"

