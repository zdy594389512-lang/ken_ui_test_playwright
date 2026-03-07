# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_delete_customer.py
@time: 2026-03-07 10:10
"""
import copy

import allure
import pytest

from config import config, logger


@allure.feature("管理端 - 客户管理")
@allure.story("客户删除")
@pytest.mark.p1
class TestDeleteCustomer:

    @pytest.fixture(autouse=True)
    def setup_flow(self, customer_flow_fixture):
        """使用customer_flow_fixture，自动完成登录和进入客户模块"""
        self.flow = customer_flow_fixture

    @pytest.fixture
    def ensure_customer_exists(self):
        """
        前置：确保待删除客户存在
        如果不存在，则基于新增客户模板创建一个新客户用于删除测试
        """
        # 从测试数据读取待删除客户信息
        delete_data = config.test_data_manage.客户测试数据.删除客户
        name = delete_data["姓名"]
        phone = delete_data["手机号"]

        with allure.step(f"前置检查：确认待删除客户是否存在（手机号: {phone}）"):
            # 搜索客户
            search_result = self.flow.search_customer({"关键字": phone})

            if search_result.success and search_result.customer_count > 0:
                # 检查是否有匹配手机号的客户
                existing_customer = None
                for customer in search_result.customer_list:
                    if customer.get("电话") == phone:
                        existing_customer = customer
                        break

                if existing_customer:
                    logger.info(f"找到待删除客户: {existing_customer.get('姓名')}, 手机号: {phone}")
                    allure.attach(
                        f"客户姓名: {existing_customer.get('姓名')}\n"
                        f"手机号: {phone}",
                        "使用已有客户进行删除测试"
                    )
                    yield existing_customer
                    return  # 客户已存在，直接使用

            # 客户不存在，需要基于新增客户模板创建
            with allure.step("待删除客户不存在，基于新增客户模板创建新客户"):
                logger.info(f"未找到手机号 {phone} 的客户，准备基于模板创建")

                # 复制新增客户数据作为模板
                new_customer_template = config.test_data_manage.客户测试数据.新增客户
                create_data = copy.deepcopy(dict(new_customer_template))

                # 修改为客户删除测试专用的姓名和手机号
                create_data["姓名"] = name
                create_data["手机号"] = phone

                create_result = self.flow.create_customer(create_data)
                assert create_result.success, f"创建待删除客户失败: {create_result.message}"

                logger.info(f"成功创建待删除客户: {name}, 手机号: {phone}")
                allure.attach(
                    f"客户姓名: {name}\n"
                    f"手机号: {phone}\n"
                    f"基于模板: 新增客户",
                    "新建客户用于删除测试"
                )

                yield create_data

        # 后置：如果测试失败，客户可能还在，尝试清理
        # 注意：如果删除成功，这里会找不到客户，属于正常情况
        with allure.step(f"后置清理：尝试删除客户（手机号: {phone}）"):
            try:
                search_result = self.flow.search_customer({"关键字": phone})
                if search_result.success and search_result.customer_count > 0:
                    for customer in search_result.customer_list:
                        if customer.get("电话") == phone:
                            self.flow.delete_customer(phone)
                            logger.info(f"后置清理：删除客户 {customer.get('姓名')}")
                            break
            except Exception as e:
                logger.info(f"后置清理：客户可能已被删除或不存在: {str(e)}")

    @allure.title("删除客户")
    def test_delete_customer(self, ensure_customer_exists):
        """
        测试场景: 删除客户
        验证点:
            1. 搜索到待删除客户
            2. 删除操作成功
            3. 删除后无法搜索到该客户
        """
        # 从测试数据读取待删除客户关键字
        delete_data = config.test_data_manage.客户测试数据.删除客户
        name = delete_data["姓名"]
        phone = delete_data["手机号"]
        keyword = phone

        with allure.step(f"删除姓名为 '{name}' ，手机号为 '{phone}' 的客户"):
            result = self.flow.delete_customer(keyword)

        with allure.step("验证删除结果"):
            # 断言1: 删除流程执行成功
            assert result["success"], f"删除客户失败: {result['message']}"

            # 断言2: 删除后搜索不到该客户
            search_result = self.flow.search_customer({"关键字": keyword})
            assert search_result.customer_count == 0, (
                f"删除后仍能搜索到客户，删除未生效，"
                f"搜索结果数: {search_result.customer_count}"
            )

            allure.attach(
                f"删除关键字: {keyword}\n"
                f"删除结果: {result['message']}\n"
                f"被删除客户: {result.get('deleted_customer', {})}",
                "删除操作信息",
                allure.attachment_type.TEXT
            )
