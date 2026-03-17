# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_manage_customer_create.py
@time: 2026-03-04
"""
import allure
import pytest

from config import config, logger
from driver.asserts import 断言


@allure.feature("管理端 - 客户管理")
@allure.story("客户建档")
class TestCustomerCreate:

    @pytest.fixture(autouse=True)
    def setup_flow(self, customer_flow_fixture):
        """使用customer_flow_fixture，自动完成登录和进入客户模块"""
        self.flow = customer_flow_fixture

    @pytest.fixture
    def check_and_cleanup_customer(self):
        """
        测试前置：检查手机号是否已存在
        测试后置：删除测试创建的客户
        只在test_create_new_customer中使用
        """
        # 获取待创建客户的手机号
        customer_info = config.test_data_manage.客户测试数据.新增客户
        phone = customer_info["手机号"]
        name = customer_info["姓名"]

        # 前置：检查手机号是否已存在
        with allure.step(f"前置检查：是否已存在客户（手机号: {phone}）"):
            search_result = self.flow.search_customer({"关键字": phone})
            if search_result.success and search_result.customer_count > 0:
                # 检查是否有匹配手机号的客户
                existing_customers = [
                    c for c in search_result.customer_list
                    if c.get("电话") == phone
                ]
                if existing_customers:
                    logger.warning(f"手机号 {phone} 已存在客户: {existing_customers}")
                    allure.attach(
                        f"手机号: {phone}\n"
                        f"现有客户: {existing_customers}",
                        "手机号已存在警告",
                        allure.attachment_type.TEXT
                    )
                    # 跳过后续测试
                    pytest.skip(f"已存在使用手机号 {phone} 的客户，跳过新建客户的测试")

        yield customer_info  # 执行测试

        # 后置：清理 - 按手机号查找并删除
        with allure.step(f"后置清理：删除测试创建的客户（手机号: {phone}）"):
            try:
                # 先搜索该客户
                search_result = self.flow.search_customer({"关键字": phone})
                if search_result.success and search_result.customer_count > 0:
                    # 找到匹配的客户
                    target_customer = None
                    for customer in search_result.customer_list:
                        if customer.get("电话") == phone:
                            target_customer = customer
                            break

                    if target_customer:
                        customer_name = target_customer.get("姓名", "")
                        logger.info(f"找到待删除客户: {customer_name}, 手机号: {phone}")

                        self.flow.delete_customer(customer_name)

                        allure.attach(
                            f"客户姓名: {customer_name}\n"
                            f"手机号: {phone}",
                            "已删除的客户信息",
                            allure.attachment_type.TEXT
                        )
                    else:
                        logger.info(f"未找到手机号 {phone} 的客户，无需清理")
                else:
                    logger.info(f"未找到手机号 {phone} 的客户，无需清理")
            except Exception as e:
                logger.error(f"清理客户时出错: {str(e)}")
                allure.attach(str(e), "清理失败错误信息", allure.attachment_type.TEXT)

    @allure.title("录入新客户信息并保存提交")
    def test_create_new_customer(self, check_and_cleanup_customer):
        """
        测试场景: 客户建档 - 录入新客户信息并保存提交
        验证点:
            1. 客户创建流程执行成功
            2. 创建成功后返回客户列表页
            3. 新建的客户出现在客户列表中
        """
        # 前后条件与数据
        customer_info = check_and_cleanup_customer

        with allure.step("新增客户"):
            result = self.flow.create_customer(customer_info)

            # 断言1: 流程执行成功
            assert result.success, f"客户创建失败: {result.message}"

        with allure.step("验证客户创建成功"):
            # 断言2: 页面状态 - 回到客户列表页
            断言.元素可见(self.flow.customer_list_page.新增按钮)
            断言.元素可见(self.flow.customer_list_page.查询按钮)

            # 断言3: 验证创建的客户在列表中存在
            # 先搜索该客户
            search_result = self.flow.search_customer({"关键字": customer_info["姓名"]})
            assert search_result.success, f"搜索客户失败: {search_result.message}"
            assert search_result.customer_count > 0, (
                f"新建客户 '{customer_info['姓名']}' 未在列表中找到，"
                f"实际结果数: {search_result.customer_count}"
            )

            # 验证客户信息正确
            found_customer = None
            for customer in search_result.customer_list:
                if customer.get("姓名") == customer_info["姓名"]:
                    found_customer = customer
                    break

            assert found_customer is not None, (
                f"在查询结果中未找到客户 '{customer_info['姓名']}'，"
                f"实际结果: {search_result.customer_list}"
            )

            # 验证手机号匹配
            assert found_customer.get("电话") == customer_info["手机号"], (
                f"客户手机号不匹配: 期望 '{customer_info['手机号']}', "
                f"实际 '{found_customer.get('电话')}'"
            )

            allure.attach(
                f"客户姓名: {customer_info['姓名']}\n"
                f"客户手机号: {customer_info['手机号']}\n"
                f"创建结果: {result.message}",
                "客户创建信息",
                allure.attachment_type.TEXT
            )
