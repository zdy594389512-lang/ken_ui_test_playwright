# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_manage_customer_detail.py
@time: 2026-03-07 17:03
"""

import allure
import pytest

from config import config
from driver.asserts import 断言


@allure.feature("管理端 - 客户管理")
@allure.story("客户详情查看")
@pytest.mark.p1
class TestCustomerDetail:

    @pytest.fixture(autouse=True)
    def setup_flow(self, customer_flow_fixture):
        """使用customer_flow_fixture，自动完成登录和进入客户模块"""
        self.flow = customer_flow_fixture
        # 初始化客户详情flow
        from flows.管理端.manage_customer_detail_flow import CustomerDetailFlow
        self.detail_flow = CustomerDetailFlow(self.flow.page)

    @allure.title("查看客户信息")
    def test_view_customer_info(self):
        """
        测试场景: 客户详情 - 查看客户信息
        验证点:
            1. 能够进入客户详情页
            2. 客户基本信息显示正确（姓名、会员级别、状态）
            3. 能够点击眼睛图标显示余额
            4. 余额信息显示正确（卡项余额、充值余额、赠送余额、积分、优惠券）
        """
        # 获取测试数据
        customer_data = config.test_data_manage.客户测试数据.客户详情
        customer_name = customer_data["姓名"]
        expected_phone = customer_data.get("手机号", "")

        with allure.step(f"进入客户详情页: {customer_name}"):
            result = self.detail_flow.view_customer_detail(customer_name)
            assert result.success, f"进入客户详情页失败: {result.message}"

            # 验证客户基本信息
            assert result.customer_name == customer_name, (
                f"客户姓名不匹配: 期望 '{customer_name}', 实际 '{result.customer_name}'"
            )
            assert result.member_level, "会员级别为空"
            assert result.customer_status, "客户状态为空"

            allure.attach(
                f"客户姓名: {result.customer_name}\n"
                f"会员级别: {result.member_level}\n"
                f"客户状态: {result.customer_status}",
                "客户基本信息验证",
                allure.attachment_type.TEXT
            )

        with allure.step("查看客户余额信息"):
            balance_result = self.detail_flow.view_customer_balance()
            assert balance_result.success, f"查看余额失败: {balance_result.message}"

            # 验证余额信息不为空且格式正确
            assert balance_result.card_balance, "卡项余额为空"
            assert balance_result.recharge_balance, "充值余额为空"
            assert balance_result.gift_balance, "赠送余额为空"
            assert balance_result.points, "积分为空"
            assert balance_result.coupons, "优惠券数量为空"

            # 验证余额是数字格式（去除￥和,后应为数字）
            for balance_name, balance_value in [
                ("卡项余额", balance_result.card_balance),
                ("充值余额", balance_result.recharge_balance),
                ("赠送余额", balance_result.gift_balance),
            ]:
                clean_value = balance_value.replace("￥", "").replace(",", "").strip()
                try:
                    float(clean_value)
                except ValueError:
                    assert False, f"{balance_name} '{balance_value}' 不是有效的金额格式"

            allure.attach(
                f"卡项余额: {balance_result.card_balance}\n"
                f"充值余额: {balance_result.recharge_balance}\n"
                f"赠送余额: {balance_result.gift_balance}\n"
                f"积分: {balance_result.points}\n"
                f"优惠券: {balance_result.coupons}",
                "客户余额信息验证",
                allure.attachment_type.TEXT
            )

        with allure.step("验证页面元素可见"):
            # 验证客户信息页签的关键元素可见
            断言.元素可见(self.detail_flow.customer_detail_page.客户信息页签)
            断言.元素可见(self.detail_flow.customer_detail_page.基础信息区域)
            断言.元素可见(self.detail_flow.customer_detail_page.消费信息区域)

    @allure.title("查看客户资产")
    def test_view_customer_assets(self):
        """
        测试场景: 客户详情 - 查看客户资产
        验证点:
            1. 能够切换到客户资产页签
            2. 卡项剩余列表显示正确
            3. 账户剩余列表显示正确
            4. 列表数据格式正确
        """
        # 获取测试数据
        customer_data = config.test_data_manage.客户测试数据.客户详情
        customer_name = customer_data["姓名"]

        with allure.step(f"进入客户详情页: {customer_name}"):
            result = self.detail_flow.view_customer_detail(customer_name)
            assert result.success, f"进入客户详情页失败: {result.message}"

        with allure.step("查看客户资产"):
            asset_result = self.detail_flow.view_customer_assets()
            assert asset_result.success, f"查看客户资产失败: {asset_result.message}"

            # 验证资产数据
            assert asset_result.card_count >= 0, "卡项数量不应为负数"
            assert asset_result.account_count >= 0, "账户数量不应为负数"

            allure.attach(
                f"卡项数量: {asset_result.card_count}\n"
                f"账户数量: {asset_result.account_count}\n"
                f"卡项列表前3条: {asset_result.card_list[:3] if asset_result.card_list else '无'}\n"
                f"账户列表前3条: {asset_result.account_list[:3] if asset_result.account_list else '无'}",
                "客户资产信息验证",
                allure.attachment_type.TEXT
            )

        with allure.step("验证卡项列表数据格式"):
            if asset_result.card_list:
                first_card = asset_result.card_list[0]
                required_fields = ["卡项名称", "类型", "订单编号", "总次数", "剩余次数", "购买时间", "有效期",
                                   "欠款金额", "状态"]
                for field in required_fields:
                    assert field in first_card, f"卡项数据缺少字段: {field}"
                    assert first_card[field] is not None, f"卡项字段 '{field}' 值为空"

        with allure.step("验证账户列表数据格式"):
            if asset_result.account_list:
                first_account = asset_result.account_list[0]
                required_fields = ["账户名称", "订单编号", "充值余额", "赠送余额", "充值总额", "赠送总额", "已耗金额",
                                   "购买时间", "有效期"]
                for field in required_fields:
                    assert field in first_account, f"账户数据缺少字段: {field}"
                    assert first_account[field] is not None, f"账户字段 '{field}' 值为空"

        with allure.step("验证页面元素可见"):
            # 验证客户资产页签的关键元素可见
            断言.元素可见(self.detail_flow.customer_detail_page.客户资产页签)
            断言.元素可见(self.detail_flow.customer_detail_page.卡项剩余子页签)
            断言.元素可见(self.detail_flow.customer_detail_page.账户剩余子页签)
