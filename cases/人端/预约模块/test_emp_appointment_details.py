# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_emp_appointment_details.py
@time: 2026-05-06 14:04
"""
import json

import allure
import pytest

from config import config
from flows.人端.emp_appointment_management_fow import EmpAppointmentManagementFlow

# 测试数据
appointment_data = config.test_data_emp.预约测试数据.预约详情


@allure.feature("人端 - 预约模块")
@allure.story("预约详情")
class TestEmpAppointmentDetails:
    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        # 进入首页
        customer_name = appointment_data['客户姓名']
        flow_home = module_flow_factory_fixture("首页")

        # 从首页 进入 预约管理起始页
        flow_home.goto_appointment_management()
        self.flow_emp_appointment_management = EmpAppointmentManagementFlow(flow_home.page)
        result_appointment_management_init_page = self.flow_emp_appointment_management.appointment_management_init_page.验证在预约管理起始页()

        # 验证处于 预约管理起始页
        if not result_appointment_management_init_page:
            pytest.skip("从主页 进入 “预约管理-起始页”失败")

    @pytest.fixture
    def check_and_cleanup(self):
        """
        测试前置：检查预约是否已存在
        测试后置：删除测试创建的预约
        """
        pass

    @allure.title("人端-预约详情")
    def test_emp_appointment_details(self, check_and_cleanup):
        """测试预约详情"""
        global appointment_data

        customer_name = appointment_data['客户姓名']
        product_name = appointment_data['预约项目']
        service_emp_name = appointment_data['服务人员']

        with allure.step("在预约管理起始页 选择预约单"):
            res_1_appointment = self.flow_emp_appointment_management.在预约管理起始页选择1个预约单(
                product_name=product_name)
            assert res_1_appointment[
                'success'], f"在预约管理起始页 选择预约单 失败，错误信息：{res_1_appointment['message']}"

            allure.attach(res_1_appointment['message'], name="选择预约单信息概览",
                          attachment_type=allure.attachment_type.TEXT)

        with allure.step("在详情页 获取 预约详情"):
            res_appointment_details = self.flow_emp_appointment_management.在预约详情页获取预约详情()
            assert res_appointment_details['success'], f"在预约详情页 获取 预约详情 失败，错误信息：{res_appointment_details['message']}"
            allure.attach(res_appointment_details['message'], name="预约详情", attachment_type=allure.attachment_type.TEXT)
