# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_emp_customer_create.py
@time: 2026-03-12
"""
import allure
import pytest
import time

from config import config, logger


@allure.feature("人端 - 客户宝")
@allure.story("客户建档")
class TestEmpCustomerCreate:
    """人端客户建档测试类"""

    @pytest.fixture(autouse=True)
    def setup_flow(self, customer_flow_fixture):
        """使用customer_flow_fixture，自动完成登录和进入客户宝模块"""
        self.flow = customer_flow_fixture

    @pytest.fixture
    def check_and_cleanup_customer(self):
        """
        测试前置：检查手机号是否已存在，如果存在则先删除
        测试后置：删除测试创建的客户
        只在test_create_customer_success中使用
        """
        # 获取待创建客户的手机号
        customer_info = config.test_data_emp.客户测试数据.新增客户
        phone = customer_info["手机号"]
        name = customer_info["姓名"]

        # 前置：检查手机号是否已存在，存在则先删除
        with allure.step(f"前置检查：清理已存在的客户（手机号: {phone}）"):
            try:
                self.flow.delete_customer_by_manage_api(phone)
                logger.info(f"前置清理：已删除手机号 {phone} 的现有客户")
            except Exception as e:
                logger.info(f"前置检查：手机号 {phone} 不存在或清理失败，继续测试: {str(e)}")

        yield customer_info  # 执行测试

        # 后置：清理 - 按手机号查找并删除
        with allure.step(f"后置清理：删除测试创建的客户（手机号: {phone}）"):
            logger.info(f"后置清理:开始清理客户，手机号: {phone}")
            try:
                self.flow.delete_customer_by_manage_api(phone)
                logger.info(f"后置清理：客户删除成功，手机号: {phone}")
            except Exception as e:
                logger.error(f"清理客户时出错: {str(e)}")
                allure.attach(str(e), "清理失败错误信息", allure.attachment_type.TEXT)


    @allure.title("正常客户建档")
    def test_create_customer_success(self, check_and_cleanup_customer):
        """
        测试场景: 客户建档 - 正常创建
        验证点:
            1. 能够进入新建客户页
            2. 填写必填信息后保存成功
            3. 保存后跳转正确
        """
        # 准备测试数据
        customer_info = check_and_cleanup_customer

        with allure.step("填写客户信息并保存"):
            create_result = self.flow.create_customer(customer_info)

        with allure.step("验证建档成功"):
            # 断言1: 流程执行成功
            assert create_result.success, f"建档失败: {create_result.message}"
            logger.info(f"客户建档流程执行成功: {create_result.customer_name}")

            # 断言2: 验证保存后的页面跳转
            # 人端建档成功后应该返回客户详情页面
            assert self.flow.customer_detail_page.验证在客户详情页(), (
                f"保存后未返回客户详情页面，当前URL: {self.flow.page.url}"
            )
            logger.info("建档成功后正确返回客户详情页面")

            # 断言3: 搜索验证客户已创建
            with allure.step("搜索验证客户已创建"):
                # 返回客户列表页
                self.flow.return_to_customer_list()
                # 搜索客户
                search_result = self.flow.search_customer({"关键字": customer_info["手机号"]})
                assert search_result.success and search_result.customer_count > 0, (
                    f"未能搜索到新建的客户，手机号: {customer_info['手机号']}"
                )
                logger.info(f"搜索验证成功，找到 {search_result.customer_count} 个客户")
                logger.info(f"搜索验证成功，找到客户 {search_result.customer_list} ")

                # 验证客户姓名
                found = False
                for customer in search_result.customer_list:
                    if customer.get("姓名") == customer_info["姓名"]:
                        found = True
                        break
                assert found, f"搜索结果中未找到客户 '{customer_info['姓名']}'"
                logger.info(f"客户 '{customer_info['姓名']}' 验证存在")

    @allure.title("客户建档必填项验证")
    def test_create_customer_required_fields(self):
        """
        测试场景: 客户建档 - 必填项验证
        验证点:
            1. 不填写任何信息直接保存
            2. 验证给出提示或阻止保存
        """
        with allure.step("进入新建客户页"):
            self.flow.customer_bao_page.点击添加客户()
            assert self.flow.customer_edit_page.验证在新建客户页(), "未进入新建客户页"

        with allure.step("不填写任何信息直接保存"):
            self.flow.customer_edit_page.点击确认新建()

        with allure.step("验证保存失败或给出提示"):
            # 验证仍在新建页（保存未成功）
            # 或者页面上出现必填项提示
            is_on_create = self.flow.customer_edit_page.验证在新建客户页()
            has_error = self.flow.page.locator("text=请输入").is_visible() or \
                       self.flow.page.locator("text=必填").is_visible() or \
                       self.flow.page.locator("text=不能为空").is_visible()

            assert is_on_create and has_error, "必填项为空时应阻止保存或给出提示"
            logger.info("必填项验证通过")

    @allure.title("客户建档-返回不保存")
    def test_create_page_back_without_save(self):
        """
        测试场景: 客户建档 - 返回不保存
        验证点:
            1. 进入新建页后填写部分信息
            2. 点击返回不保存
            3. 返回客户宝页面
        """
        with allure.step("进入新建客户页"):
            self.flow.customer_bao_page.点击添加客户()
            assert self.flow.customer_edit_page.验证在新建客户页(), "未进入新建客户页"

        with allure.step("填写部分信息"):
            self.flow.customer_edit_page.填写客户姓名(f"临时客户_{int(time.time())}")

        with allure.step("点击返回"):
            self.flow.customer_edit_page.点击返回()

        with allure.step("验证返回客户宝页面"):
            assert self.flow.customer_bao_page.验证在客户宝页(), "返回后不在客户宝页面"
            logger.info("新建页返回不保存成功")
