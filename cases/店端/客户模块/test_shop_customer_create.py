# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_shop_customer_create.py
@time: 2026-03-09
"""
import allure
import pytest

from config import config, logger


@allure.feature("店端 - 客户管理")
@allure.story("客户建档")
class TestShopCustomerCreate:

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
        customer_info = config.test_data_shop.客户测试数据.新增客户
        phone = customer_info["手机号"]
        name = customer_info["姓名"]

        # 前置：检查手机号是否已存在
        with allure.step(f"前置检查：是否已存在客户（手机号: {phone}）"):
            search_result = self.flow.search_customer({"关键字": phone})

            logger.info(f"建档前，搜索客户结果: {search_result}")

            if search_result.success and search_result.customer_count > 0:

                # for c in search_result.customer_list:
                #     logger.info(f"搜索到客户: {c}")

                # 检查是否有匹配手机号的客户
                existing_customers = [
                    c for c in search_result.customer_list
                    if c.get("姓名") == name
                ]
                logger.info(f"手机号 {phone} 存在客户: {existing_customers}")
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
            logger.info(f"后置清理:开始清理客户，手机号: {phone}")
            try:
                self.flow.delete_customer_by_manage_api(phone)
            except Exception as e:
                logger.error(f"清理客户时出错: {str(e)}")
                allure.attach(str(e), "清理失败错误信息", allure.attachment_type.TEXT)
                raise RuntimeError(f"清理客户时出错: {str(e)}")

    @allure.title("录入新客户信息并保存提交")
    def test_create_new_customer(self, check_and_cleanup_customer):
        """
        测试场景: 店端客户建档 - 录入新客户信息并保存提交
        验证点:
            1. 客户创建流程执行成功
            2. 创建成功后跳转到客户详情页
            3. 客户详情页显示的客户姓名与建档时一致
        """
        # 准备测试数据
        customer_info = check_and_cleanup_customer

        with allure.step("新增客户"):
            result = self.flow.create_customer(customer_info)

            # 断言1: 流程执行成功
            assert result.success, f"客户创建失败: {result.message}"

        with allure.step("验证客户创建成功"):
            # 断言2: 页面状态 - 跳转到客户详情页
            assert self.flow.customer_detail_page.验证在客户详情页(), (
                f"保存后未跳转到客户详情页，当前URL: {self.flow.page.url}"
            )

            # 断言3: 验证客户详情信息
            # 获取客户姓名
            actual_name = self.flow.customer_detail_page.获取客户姓名()
            assert actual_name == customer_info["姓名"], (
                f"客户姓名不匹配: 期望 '{customer_info['姓名']}', 实际 '{actual_name}'"
            )

            # 获取会员等级
            member_level = self.flow.customer_detail_page.获取会员级别()

            # 获取年龄
            age = self.flow.customer_detail_page.获取客户年龄()

            allure.attach(
                f"客户姓名: {actual_name}\n"
                f"会员等级: {member_level}\n"
                f"年龄: {age}\n"
                f"客户手机号: {customer_info['手机号']}\n"
                f"创建结果: {result.message}",
                "客户创建信息",
                allure.attachment_type.TEXT
            )
            logger.info(
                f"客户创建成功: 姓名 {actual_name}, 手机号 {customer_info['手机号']}, 会员等级 {member_level}, 年龄 {age}")
