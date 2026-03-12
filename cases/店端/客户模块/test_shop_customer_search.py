# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_shop_customer_search.py
@time: 2026-03-11
"""
import allure
import pytest

from config import config, logger


@allure.feature("店端 - 客户管理")
@allure.story("客户查询")
class TestShopCustomerSearch:

    @pytest.fixture(autouse=True)
    def setup_flow(self, customer_flow_fixture):
        """使用customer_flow_fixture，自动完成登录和进入客户模块"""
        self.flow = customer_flow_fixture

    @allure.title("验证客户列表页面加载")
    def test_customer_list_page_loaded(self):
        """
        测试场景: 验证客户列表页面正常加载
        验证点:
            1. 页面URL正确
            2. 关键按钮可见
        """
        page = self.flow.page

        with allure.step("验证页面元素"):
            # 验证新建客户按钮存在
            assert page.get_by_role("button", name="新建客户").is_visible(), "新建客户按钮不可见"

        with allure.step("验证页面URL"):
            assert "/customer" in page.url, f"当前URL不包含客户路径: {page.url}"

        logger.info(f"客户列表页面加载成功，当前URL: {page.url}")
        allure.attach(f"当前URL: {page.url}", "页面URL", allure.attachment_type.TEXT)

    @allure.title("关键字查询 - {keyword}")
    @pytest.mark.parametrize("keyword", [
        pytest.param("张", id="姓氏查询"),
        pytest.param("139", id="手机号查询"),
    ])
    def test_search_by_keyword(self, keyword):
        """
        测试场景: 客户查询 - 按关键字查询
        验证点:
            1. 查询流程执行成功
            2. 查询结果数量大于0
            3. 查询结果中包含关键字的客户
        """
        keyword = str(keyword).strip()
        with allure.step(f"使用关键字 '{keyword}' 查询"):
            search_result = self.flow.search_customer({"关键字": keyword})

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            # 业务断言：应该能查到数据
            assert search_result.customer_count > 0, f"关键字 '{keyword}' 查询结果为空，期望至少有一条记录, 实际结果数: {search_result.customer_count}"

            # 业务断言：结果应该匹配查询条件
            for customer in search_result.customer_list:
                found_match = False
                if (keyword in customer.get("姓名", "") or
                        keyword in customer.get("电话", "")):
                    found_match = True
                assert found_match, f"查询结果中未找到包含关键字 '{keyword}' 的客户, 实际结果: {customer}"

            allure.attach(
                f"查询关键字: {keyword}\n结果数量: {search_result.customer_count}",
                "查询结果",
                allure.attachment_type.TEXT
            )

