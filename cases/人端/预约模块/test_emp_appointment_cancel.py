# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_emp_appointment_cancel.py
@time: 2026-05-06 19:53
"""
import allure
import pytest

from config import config, logger
from flows.人端.emp_appointment_fow import EmpAppointmentFlow
from flows.人端.emp_appointment_management_fow import EmpAppointmentManagementFlow

# 测试数据
appointment_data = config.test_data_emp.预约测试数据.预约取消


@allure.feature("人端 - 预约模块")
@allure.story("预约取消")
class TestEmpAppointmentCancel:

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

        # global appointment_data

        customer_name = appointment_data['客户姓名']
        product_name = appointment_data['预约项目']

        with allure.step("选择预约日期"):
            day_delay = 1
            # 获取当前日期的n天后
            from datetime import datetime, timedelta

            # 获取当前日期 + n 天
            future_date = datetime.now() + timedelta(days=day_delay)

            # 分别提取年、月、日为整数
            year = str(future_date.year)
            month = str(future_date.month)
            day = str(future_date.day)

            date_data = appointment_data.get('预约日期', {})
            res_select_date = self.flow_emp_appointment.select_appointment_date(
                date_data.get('年', year),
                date_data.get('月', month),
                date_data.get('日', day)
            )
            assert res_select_date['success'], f"选择预约日期失败：{res_select_date['message']}"

        with allure.step("选择服务人员"):
            res_select_employee = self.flow_emp_appointment.select_service_employee(
                employee_name=appointment_data.get('服务人员'),
                duration=appointment_data.get('服务时长', '1.0小时')
            )
            assert res_select_employee['success'], f"选择服务人员失败：{res_select_employee['message']}"

        with allure.step("设置预约人数"):
            people_count = appointment_data.get('预约人数', 1)
            res_set_count = self.flow_emp_appointment.set_appointment_people_count(people_count)
            assert res_set_count['success'], f"设置预约人数失败：{res_set_count['message']}"

        with allure.step("选择预约项目"):
            res_select_product = self.flow_emp_appointment.select_appointment_product(product_name)
            assert res_select_product['success'], f"选择预约项目失败：{res_select_product['message']}"

        with allure.step("提交预约"):
            res_submit = self.flow_emp_appointment.submit_appointment()
            # 验证了预约成功和客户宝跳转
            assert res_submit['success'], f"预约失败：{res_submit['message']}"
            logger.info(f"提交预约结果：{res_submit}")

    @pytest.fixture
    def check_and_cleanup(self,module_flow_factory_fixture):
        """
        测试前置：检查预约是否已存在
        测试后置：删除测试创建的预约
        """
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
        yield self.flow_emp_appointment_management


    @allure.title("人端-预约取消")
    def test_emp_appointment_cancel(self, check_and_cleanup):
        """测试预约取消"""
        global appointment_data
        self.flow_emp_appointment_management = check_and_cleanup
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

        with allure.step("在详情页 点击取消预约"):
            res_cancel = self.flow_emp_appointment_management.在预约详情页点击取消预约()
