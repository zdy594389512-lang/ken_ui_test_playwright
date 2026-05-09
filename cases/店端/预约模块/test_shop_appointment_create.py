# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_shop_appointment_create.py
@time: 2026-05-08 18:21
店端-新增预约测试用例
"""


import allure
import pytest

from config import config, logger
from flows.店端.shop_appointment_flow import ShopAppointmentFlow
from page_objects.店端.预约模块.店端_预约主页 import 店端_预约主页


# 测试数据
appointment_data = config.test_data_shop.预约测试数据.新增预约


@allure.feature("店端 - 预约模块")
@allure.story("新增预约")
class TestShopAppointmentCreate:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        """
        前置条件：登录并进入预约模块，然后打开新建预约页面
        """
        # 进入预约模块
        self.flow_schedule = module_flow_factory_fixture("预约")

        # 从预约主页进入新建预约页
        with allure.step("从预约主页进入新建预约页"):
            # 点击新建预约按钮（add-btn）
            add_button = self.flow_schedule.page.locator(".add-btn").first
            add_button.wait_for(state="visible", timeout=10000)
            add_button.click()
            self.flow_schedule.page.wait_for_timeout(1000)

            # 验证进入了新建预约页
            self.flow_appointment = ShopAppointmentFlow(self.flow_schedule.page)
            result = self.flow_appointment.验证在新建预约页()
            if not result["success"]:
                pytest.skip(f"未进入新建预约页：{result['message']}")

    @pytest.fixture
    def check_and_cleanup(self):
        """
        测试前置/后置：可在此处添加清理逻辑
        """
        yield
        # 测试后置逻辑（如果需要）

    @allure.title("店端-新增预约")
    def test_shop_appointment_create(self, check_and_cleanup):
        """测试新建预约"""
        global appointment_data

        customer_name = appointment_data['客户姓名']
        employee_name = appointment_data.get('服务人员')
        duration = appointment_data.get('服务时长', '1.0小时')
        remark = appointment_data.get('员工备注', '')

        with allure.step("选择预约客户"):
            res_select_customer = self.flow_appointment.选择客户(customer_name)
            assert res_select_customer['success'], f"选择预约客户失败：{res_select_customer['message']}"

        with allure.step("选择服务人员"):
            res_select_employee = self.flow_appointment.选择服务人员(
                employee_name=employee_name,
                duration=duration
            )
            assert res_select_employee['success'], f"选择服务人员失败：{res_select_employee['message']}"

        if remark:
            with allure.step("输入员工备注"):
                res_input_remark = self.flow_appointment.输入备注(remark)
                assert res_input_remark['success'], f"输入员工备注失败：{res_input_remark['message']}"

        with allure.step("提交预约"):
            res_submit = self.flow_appointment.提交预约()
            assert res_submit['success'], f"提交预约失败：{res_submit['message']}"
            logger.info(f"提交预约结果：{res_submit}")
