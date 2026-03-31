# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_emp_customer_search.py
@time: 2026-03-12
"""
import allure
import pytest

from config import config, logger


@allure.feature("人端 - 客户宝")
@allure.story("客户查询")
class TestEmpCustomerSearch:
    """人端客户查询测试类"""

    @pytest.fixture(autouse=True)
    def setup_flow(self, customer_flow_fixture):
        """使用customer_flow_fixture，自动完成登录和进入客户宝模块"""
        self.flow = customer_flow_fixture

    @allure.title("关键字查询 - {keyword}")
    @pytest.mark.parametrize("keyword", [
        pytest.param("李", id="姓氏查询"),
        pytest.param("138", id="手机号查询"),
    ])
    def test_search_by_keyword(self, keyword):
        """
        测试场景: 客户查询 - 按关键字查询
        验证点:
            1. 查询结果数量大于0
            2. 查询结果中包含关键字的客户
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
                        keyword in customer.get("手机号", "")):
                    found_match = True
                assert found_match, f"查询结果中未找到包含关键字 '{keyword}' 的客户, 实际结果: {customer}"

            allure.attach(
                f"查询关键字: {keyword}\n结果数量: {search_result.customer_count}",
                "查询结果",
                allure.attachment_type.TEXT
            )

    @allure.title("使用测试数据查询")
    def test_search_by_test_data(self):
        """
        测试场景: 客户查询 - 使用配置测试数据查询
        验证点:
            1. 能够使用配置中的关键字查询
            2. 查询结果正确
        """
        # 获取测试数据
        search_data = config.test_data_emp.客户测试数据.查询客户
        keyword = search_data.get("关键字", "戴")

        with allure.step(f"使用测试数据关键字 '{keyword}' 查询"):
            search_result = self.flow.search_customer({"关键字": keyword})

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            # 业务断言：应该能查到数据
            assert search_result.customer_count > 0, f"关键字 '{keyword}' 查询结果为空"

            allure.attach(
                f"查询关键字: {keyword}\n结果数量: {search_result.customer_count}",
                "查询结果",
                allure.attachment_type.TEXT
            )

    @allure.title("搜索不存在的客户")
    @allure.description("验证搜索不存在的客户时返回空结果")
    def test_search_nonexistent_customer(self):
        """测试搜索不存在的客户"""
        keyword = "不存在的客户名XYZ123"

        with allure.step(f"搜索不存在的客户: '{keyword}'"):
            search_result = self.flow.search_customer({"关键字": keyword})

        with allure.step("验证搜索结果"):
            assert search_result.success, f"查询失败: {search_result.message}"
            # 搜索不存在客户时，结果数量应为0
            assert search_result.customer_count == 0, f"搜索不存在客户时应返回空结果，实际结果数: {search_result.customer_count}"

            allure.attach(
                f"查询关键字: {keyword}\n结果数量: {search_result.customer_count}",
                "查询结果",
                allure.attachment_type.TEXT
            )

    @allure.title("客户列表显示验证")
    @allure.description("验证客户列表正常显示")
    def test_customer_list_display(self):
        """测试客户列表显示"""
        with allure.step("验证客户列表页面元素"):
            # 验证搜索框存在
            assert self.flow.customer_bao_page.搜索框.is_visible(), "搜索框未显示"

            # 验证添加客户按钮存在
            assert self.flow.customer_bao_page.添加客户按钮.is_visible(), "添加客户按钮未显示"

            # 验证分类标签存在
            assert self.flow.customer_bao_page.动态标签.is_visible(), "动态标签未显示"
            assert self.flow.customer_bao_page.新客标签.is_visible(), "新客标签未显示"

            logger.info("客户列表页面元素验证通过")

    @allure.title("客户宝功能入口菜单存在验证")
    def test_customer_bao_menu_items_exist(self):
        """
        验证客户宝页面功能入口菜单都存在
        验证点:
            1. 所有功能入口菜单（动态、新客、生日、卡券等）都显示正常
        说明:
            - 这些是功能入口菜单，点击后会跳转到对应的功能页面
            - 具体功能测试应在对应模块中进行
        """
        with allure.step("验证所有功能入口菜单存在"):
            menu_items = [
                ("动态", self.flow.customer_bao_page.动态标签),
                ("新客", self.flow.customer_bao_page.新客标签),
                ("生日", self.flow.customer_bao_page.生日标签),
                ("卡券", self.flow.customer_bao_page.卡券标签),
                ("拓新", self.flow.customer_bao_page.拓新标签),
                ("沉睡", self.flow.customer_bao_page.沉睡标签),
                ("流失", self.flow.customer_bao_page.流失标签),
                ("品项", self.flow.customer_bao_page.品项标签),
            ]

            for menu_name, menu_element in menu_items:
                assert menu_element.is_visible(), f"{menu_name}菜单未显示"
                logger.info(f"{menu_name}菜单存在且可见")
