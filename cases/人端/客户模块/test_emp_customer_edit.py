# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_emp_customer_edit.py
@time: 2026-03-12
"""
import allure
import pytest
import time

from config import config, logger


@allure.feature("人端 - 客户宝")
@allure.story("客户编辑")
class TestEmpCustomerEdit:
    """人端客户编辑测试类"""

    @pytest.fixture(autouse=True)
    def setup_flow(self, customer_flow_fixture):
        """使用customer_flow_fixture，自动完成登录和进入客户宝模块"""
        self.flow = customer_flow_fixture

    @pytest.fixture
    def ensure_customer_exists_for_edit(self):
        """
        确保有可编辑的客户
        前置条件：在客户宝页面
        后置条件：在客户详情页
        """
        # 获取测试数据
        customer_data = config.test_data_emp.客户测试数据.编辑客户
        customer_old_name = customer_data["原姓名"]

        # 搜索客户
        with allure.step("【前置】搜索测试客户"):
            search_result = self.flow.search_customer({"关键字": customer_old_name})

        # 如果找到客户，点击进入详情
        if search_result.customer_count > 0:
            with allure.step("【前置】进入客户详情页"):
                self.flow.view_customer_detail(customer_old_name)
        else:
            pytest.skip("未找到可编辑的测试客户")

        yield self.flow

        logger.info(f"进入后置清理环节")

        # 如果还在客户详情页，则继续编辑，改回到原姓名
        if self.flow.customer_detail_page.验证在客户详情页():
            logger.info("清理前，在客户详情页")
            with allure.step(f"还原客户姓名为: {customer_old_name}"):
                edit_result = self.flow.edit_customer({"新姓名": customer_old_name})
            with allure.step("还原客户姓名成功"):
                assert edit_result.success, f"还原客户姓名失败: {edit_result.message}"
                assert self.flow.customer_detail_page.验证在客户详情页(), "还原后未返回客户详情页"
                assert self.flow.customer_detail_page.获取客户姓名() == customer_old_name, f"客户姓名未更新为: {customer_old_name}，当前姓名: {self.flow.customer_detail_page.获取客户姓名()}"

                logger.info(f"客户姓名还原成功: {customer_old_name}")


        #

    @allure.title("编辑客户姓名")
    def test_edit_customer_name(self, ensure_customer_exists_for_edit):
        """
        测试场景: 客户编辑 - 修改客户姓名
        验证点:
            1. 能够进入编辑页
            2. 修改姓名后保存成功
            3. 保存后返回客户详情页
        """
        flow = ensure_customer_exists_for_edit

        customer_data = config.test_data_emp.客户测试数据.编辑客户
        # 姓名
        new_name = customer_data["新姓名"]

        with allure.step(f"编辑客户姓名改为: {new_name}"):
            edit_data = {
                "新姓名": new_name
            }
            edit_result = flow.edit_customer(edit_data)

        with allure.step("验证编辑成功"):
            assert edit_result.success, f"编辑失败: {edit_result.message}"
            assert flow.customer_detail_page.验证在客户详情页(), "编辑后未返回客户详情页"
            assert flow.customer_detail_page.获取客户姓名() == new_name, f"客户姓名未更新为: {new_name}，当前姓名: {flow.customer_detail_page.获取客户姓名()}"

            logger.info(f"客户姓名编辑成功: {new_name}")

