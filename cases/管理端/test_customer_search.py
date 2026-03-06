# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_customer_search.py
@time: 2026-03-04
"""
import allure
import pytest

from config import config, logger
from flows.管理端.customer_flow import CustomerFlow


@allure.feature("管理端 - 客户管理")
@allure.story("客户查询")
class TestCustomerSearch:

    @pytest.fixture(autouse=True)
    def setup_flow(self, pages_manager):
        """初始化流程，登录并进入客户模块"""
        self.flow = CustomerFlow(pages_manager.page)

        with allure.step("登录管理端"):
            self.flow.login(
                config.env_data.管理端数据.user,
                config.env_data.管理端数据.pwd
            )

        with allure.step("进入客户模块"):
            self.flow.enter_customer_module()

    @allure.title("关键字查询 - {keyword}")
    @pytest.mark.parametrize("keyword", [
        pytest.param("张", id="姓氏查询"),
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
                        keyword in customer.get("电话", "")):
                    found_match = True
                    # break
                assert found_match, f"查询结果中未找到包含关键字 '{keyword}' 的客户, 实际结果: {customer}"

            allure.attach(
                f"查询关键字: {keyword}\n结果数量: {search_result.customer_count}",
                "查询结果",
                allure.attachment_type.TEXT
            )

    @allure.title("会员级别筛选 - {level}")
    @pytest.mark.parametrize("level", [
        pytest.param("游客", id="游客级别"),
        pytest.param("大众会员", id="大众会员级别"),
        pytest.param("银卡会员", id="银卡会员级别"),
    ])
    def test_search_by_member_level(self, level):
        """
        测试场景: 客户查询 - 按会员级别筛选
        验证点:
            1. 查询流程执行成功
            2. 所有查询结果的会员级别与筛选条件一致
        """
        level = str(level).strip()
        with allure.step(f"按会员级别 '{level}' 筛选"):
            search_result = self.flow.search_customer({"会员级别": level})

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            # 业务断言：
            if search_result.customer_count > 0:
                for customer in search_result.customer_list:
                    actual_level = customer.get("会员级别", "")
                    assert actual_level == level, (
                        f"会员级别不匹配: 期望 '{level}', 实际 '{actual_level}'，"
                        f"客户: {customer.get('姓名', '')}"
                    )

            allure.attach(
                f"筛选级别: {level}\n结果数量: {search_result.customer_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

    @allure.title("客户状态筛选 - {status}")
    @pytest.mark.parametrize("status", [
        pytest.param("活动", id="活动状态"),
        pytest.param("冻结", id="冻结状态"),
    ])
    def test_search_by_customer_status(self, status):
        """
        测试场景: 客户查询 - 按客户状态筛选
        验证点:
            1. 查询流程执行成功
            2. 所有查询结果的客户状态与筛选条件一致
        """
        with allure.step(f"按客户状态 '{status}' 筛选"):
            search_result = self.flow.search_customer({"客户状态": status})

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            # 断言: 如果查询结果不为空，验证所有结果的客户状态都符合筛选条件
            if search_result.customer_count > 0:
                for customer in search_result.customer_list:
                    actual_status = customer.get("客户状态", "")
                    assert actual_status == status, (
                        f"客户状态不匹配: 期望 '{status}', 实际 '{actual_status}'，"
                        f"客户: {customer.get('姓名', '')}"
                    )

            allure.attach(
                f"筛选状态: {status}\n结果数量: {search_result.customer_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

    @allure.title("组合条件查询")
    def test_search_by_combined_conditions(self):
        """
        测试场景: 客户查询 - 多条件组合查询
        验证点:
            1. 查询流程执行成功
            2. 查询结果同时满足所有筛选条件
        """
        # 准备测试数据
        search_data = config.test_data_manage.客户测试数据.查询客户

        combined_conditions = {}
        if "关键字" in search_data:
            combined_conditions["关键字"] = search_data["关键字"]
        if "会员级别" in search_data:
            combined_conditions["会员级别"] = search_data["会员级别"]
        if "客户状态" in search_data:
            combined_conditions["客户状态"] = search_data["客户状态"]

        with allure.step(f"组合条件查询: {combined_conditions}"):
            search_result = self.flow.search_customer(combined_conditions)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            # 断言
            if search_result.customer_count > 0:
                for customer in search_result.customer_list:
                    # 验证关键字匹配
                    if "关键字" in combined_conditions:
                        keyword = combined_conditions["关键字"]
                        assert (keyword in customer.get("姓名", "") or
                                keyword in customer.get("电话", "")), (
                            f"客户 '{customer.get('姓名', '')}' 不匹配关键字 '{keyword}'"
                        )

                    # 验证会员级别匹配
                    if "会员级别" in combined_conditions:
                        expected_level = combined_conditions["会员级别"]
                        actual_level = customer.get("会员级别", "")
                        assert actual_level == expected_level, (
                            f"会员级别不匹配: 期望 '{expected_level}', 实际 '{actual_level}'"
                        )

            allure.attach(
                f"组合条件: {combined_conditions}\n结果数量: {search_result.customer_count}",
                "组合查询结果",
                allure.attachment_type.TEXT
            )

    @allure.title("重置查询条件")
    def test_reset_search_conditions(self):
        """
        测试场景: 客户查询 - 重置查询条件
        验证点:
            1. 先输入查询条件并查询
            2. 点击重置按钮
            3. 验证查询条件被清空
            4. 验证列表显示所有客户
        """
        # 先输入查询条件
        keyword = "张"
        with allure.step(f"先输入关键字 '{keyword}' 查询"):
            search_result = self.flow.search_customer({"关键字": keyword})
            assert search_result.success, f"查询失败: {search_result.message}"

            get_last_page_number_result = self.flow.get_last_page_number()
            filtered_count = get_last_page_number_result["last_page_number"]
            allure.attach(f"筛选后结果页数: {filtered_count}", "筛选结果")

        # 点击重置
        with allure.step("点击重置按钮"):
            reset_result = self.flow.reset_search()
            assert reset_result["success"], f"重置失败: {reset_result.get('message', '')}"

        # 验证重置后的结果
        with allure.step("验证重置后显示所有客户"):
            # 获取重置后的末页数
            get_last_page_number_result = self.flow.get_last_page_number()
            total_count = get_last_page_number_result["last_page_number"]
            assert get_last_page_number_result["success"], f"获取末页数失败: {get_last_page_number_result.get('message', '')}"

            # 断言: 重置后应该显示更多或相等数量的客户（业务断言）
            assert total_count >= filtered_count, (
                f"重置后结果页数异常: 筛选时 {filtered_count} 页，"
                f"重置后 {total_count} 页，重置后应该显示更多或相等数量的客户"
            )

            logger.info(f"筛选时数量: {filtered_count} ， 重置后数量: {total_count}")

            allure.attach(
                f"筛选时数量: {filtered_count}\n重置后数量: {total_count}",
                "重置验证结果",
                allure.attachment_type.TEXT
            )
