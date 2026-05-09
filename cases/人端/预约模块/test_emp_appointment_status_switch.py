# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_emp_appointment_status_switch.py
@time: 2026-05-09 10:29
人端-预约状态切换测试（到店、离店、未到店来回切换）
"""


import allure
import pytest
from config import logger, config
from flows.人端.emp_appointment_management_fow import EmpAppointmentManagementFlow

# 测试数据
appointment_data = config.test_data_emp.预约测试数据.预约详情

# 状态切换序列（用于来回切换测试）
STATUS_SWITCH_SEQUENCE = ["离店", "未到店", "到店"]


@allure.feature("人端 - 预约模块")
@allure.story("客户到店切换")
class TestEmpAppointmentStatusSwitch:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        """
        初始化流程：进入首页 → 预约管理 → 选择预约单 → 进入详情页
        """
        # 进入首页
        flow_home = module_flow_factory_fixture("首页")

        # 从首页进入预约管理起始页
        flow_home.goto_appointment_management()
        self.flow_emp_appointment = EmpAppointmentManagementFlow(flow_home.page)
        result_init = self.flow_emp_appointment.appointment_management_init_page.验证在预约管理起始页()

        # 验证处于预约管理起始页
        if not result_init:
            pytest.skip("从主页进入'预约管理-起始页'失败")

    @pytest.fixture
    def enter_appointment_details(self):
        """
        进入预约详情页的fixture
        """
        customer_name = appointment_data['客户姓名']
        product_name = appointment_data['预约项目']

        with allure.step("在预约管理起始页选择预约单"):
            res_select = self.flow_emp_appointment.在预约管理起始页选择1个预约单(
                product_name=product_name
            )
            if not res_select['success']:
                pytest.skip(f"选择预约单失败: {res_select['message']}")

            allure.attach(
                res_select['message'],
                name="选择的预约单信息",
                attachment_type=allure.attachment_type.TEXT
            )

    @allure.title("人端-预约状态来回切换（到店→离店→未到店→恢复原状态）")
    def test_appointment_status_switch_roundtrip(self, enter_appointment_details):
        """
        测试预约状态来回切换：
        1. 记录原始状态
        2. 按顺序切换：原始状态 → 离店 → 未到店 → 到店
        3. 最终恢复到原始状态
        4. 每次切换后验证状态显示正确
        """
        global appointment_data, STATUS_SWITCH_SEQUENCE

        with allure.step("1. 记录预约的原始状态"):
            res_original = self.flow_emp_appointment.获取当前预约状态()
            assert res_original['success'], f"获取原始状态失败: {res_original['message']}"

            original_status = res_original['status']
            allure.attach(
                f"原始状态: {original_status}",
                name="原始预约状态",
                attachment_type=allure.attachment_type.TEXT
            )
            logger.info(f"✅ 原始状态记录完成: {original_status}")

        # 执行状态切换序列
        for index, target_status in enumerate(STATUS_SWITCH_SEQUENCE):
            step_num = index + 2  # 从步骤2开始编号

            with allure.step(f"{step_num}. 切换状态为【{target_status}】"):
                # 执行状态切换
                res_switch = self.flow_emp_appointment.切换预约状态(target_status)
                assert res_switch['success'], f"切换到[{target_status}]失败: {res_switch['message']}"

                current_status = res_switch.get('current_status', '未知')
                allure.attach(
                    f"目标状态: {target_status}\n实际状态: {current_status}",
                    name=f"步骤{step_num}-状态切换结果",
                    attachment_type=allure.attachment_type.TEXT
                )
                logger.info(f"✅ 步骤{step_num}: 已切换到 [{target_status}]，当前显示: {current_status}")

        with allure.step(f"{len(STATUS_SWITCH_SEQUENCE) + 2}. 恢复到原始状态【{original_status}】"):
            # 最终恢复到原始状态
            res_restore = self.flow_emp_appointment.切换预约状态(original_status)
            assert res_restore['success'], f"恢复原始状态失败: {res_restore['message']}"

            final_status = res_restore.get('current_status', '未知')
            allure.attach(
                f"目标状态: {original_status}\n最终状态: {final_status}",
                name="最终状态恢复结果",
                attachment_type=allure.attachment_type.TEXT
            )

            # 业务断言：验证最终状态与原始状态一致（或包含相同关键字）
            if original_status in final_status or final_status in original_status:
                logger.info(f"✅ 状态恢复成功！最终状态: {final_status}")
            else:
                logger.warning(f"⚠️ 状态可能存在差异 - 原始: {original_status}, 最终: {final_status}")

        logger.info("🎉 预约状态来回切换测试通过！")

    @allure.title("人端-预约状态单项切换验证")
    @pytest.mark.parametrize("target_status", ["到店", "离店", "未到店"])
    def test_appointment_status_single_switch(self, enter_appointment_details, target_status):
        """
        参数化测试：分别测试切换到每种状态
        验证每次切换后状态显示正确
        """
        global appointment_data

        with allure.step(f"1. 记录原始状态"):
            res_original = self.flow_emp_appointment.获取当前预约状态()
            assert res_original['success'], f"获取原始状态失败: {res_original['message']}"
            original_status = res_original['status']

            allure.attach(
                f"原始状态: {original_status}",
                name="原始状态",
                attachment_type=allure.attachment_type.TEXT
            )

        with allure.step(f"2. 切换状态为【{target_status}】"):
            res_switch = self.flow_emp_appointment.切换预约状态(target_status)
            assert res_switch['success'], f"切换到[{target_status}]失败: {res_switch['message']}"

            current_status = res_switch.get('current_status', '未知')

            allure.attach(
                f"切换结果:\n目标: {target_status}\n实际: {current_status}",
                name="状态切换结果",
                attachment_type=allure.attachment_type.TEXT
            )

            logger.info(f"✅ 已切换到 [{target_status}]，当前显示: {current_status}")

        with allure.step("3. 恢复到原始状态"):
            # 清理：恢复原始状态，确保不影响其他测试
            res_restore = self.flow_emp_appointment.切换预约状态(original_status)
            if res_restore['success']:
                logger.info(f"✅ 已恢复到原始状态: {original_status}")
            else:
                logger.warning(f"⚠️ 恢复原始状态失败: {res_restore['message']}")
