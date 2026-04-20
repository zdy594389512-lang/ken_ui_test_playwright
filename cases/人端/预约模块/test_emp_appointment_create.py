# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_emp_appointment_create.py
@time: 2026-04-17 09:43
"""
import time

import allure
import pytest

from config import config
from flows.人端.emp_appointmentF_fow import EmpAppointmentFlow

# 测试数据
appointment_data = config.test_data_emp.开单测试数据.开卡.基础护理


@allure.feature("人端 - 预约模块")
@allure.story("新增预约")
class TestEmpAppointmentCreate:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        # 进入客户宝
        customer_name = appointment_data['客户姓名']
        self.flow_ke_hu_bao = module_flow_factory_fixture("客户宝")
        result_customer_detail = self.flow_ke_hu_bao.view_customer_detail(customer_name)
        if not result_customer_detail.success:
            pytest.skip(f"进入客户详情页失败：{result_customer_detail.message}")

        # 从客户宝 进入 预约起始页
        result_appointment = self.flow_ke_hu_bao.enter_customer_order_menu('预约')
        if not result_appointment['success']:
            pytest.skip(f"进入预约页失败：{result_appointment['message']}")

        self.flow_emp_appointment = EmpAppointmentFlow(result_appointment['page'])

        # 验证处于预约-起始页
        result_order_init_page = self.flow_emp_appointment.验证在人端_预约_起始页()
        if not result_order_init_page["success"]:
            pytest.skip(f"未进入预约-起始页：{result_order_init_page['message']}")

    def test_emp_appointment_create(self):

        time.sleep(3)
        pass
