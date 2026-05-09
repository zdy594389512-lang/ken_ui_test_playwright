# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_emp_appointment_tab_switch.py
@time: 2026-05-09 11:19
"""

import allure
import pytest

from config import config, logger
from flows.人端.emp_appointment_management_fow import EmpAppointmentManagementFlow

# 测试数据
appointment_data = config.test_data_emp.预约测试数据.预约详情

# Tab切换序列（用于来回切换测试）
TAB_SWITCH_SEQUENCE = ["预约表", "房间表", "时间表"]

# 所有Tab列表
ALL_TABS = ["时间表", "预约表", "房间表"]


@allure.feature("人端 - 预约模块")
@allure.story("预约管理 - 列表查询 - Tab切换")
class TestEmpAppointmentTabSwitch:
    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        # 进入首页
        customer_name = appointment_data['客户姓名']
        flow_home = module_flow_factory_fixture("首页")

        # 从首页 进入 预约管理起始页
        flow_home.goto_appointment_management()
        self.flow_emp_appointment = EmpAppointmentManagementFlow(flow_home.page)
        result_appointment_management_init_page = self.flow_emp_appointment.appointment_management_init_page.验证在预约管理起始页()

        # 验证处于 预约管理起始页
        if not result_appointment_management_init_page:
            pytest.skip("从主页 进入 '预约管理-起始页'失败")

    @allure.title("人端-预约管理3个Tab来回切换验证")
    def test_appointment_tab_switch_roundtrip(self):
        """
        测试预约管理页面3个Tab来回切换：
        1. 默认在"时间表"Tab
        2. 切换到"预约表"Tab，验证内容正常展示
        3. 切换到"房间表"Tab，验证内容正常展示
        4. 切换回"时间表"Tab，验证内容正常展示
        5. 每次切换后获取内容并添加到Allure附件
        """
        global TAB_SWITCH_SEQUENCE

        with allure.step("1. 记录初始状态"):
            # 获取当前激活的Tab（应该是默认的"时间表"）
            initial_tab = self.flow_emp_appointment.appointment_management_init_page.获取当前激活的Tab()
            logger.info(f"初始激活的Tab: {initial_tab}")
            allure.attach(
                f"初始激活Tab: {initial_tab}",
                name="初始状态",
                attachment_type=allure.attachment_type.TEXT
            )

        # 执行Tab切换序列
        for index, target_tab in enumerate(TAB_SWITCH_SEQUENCE):
            step_num = index + 2

            with allure.step(f"{step_num}. 切换到【{target_tab}】Tab并验证"):
                # 执行Tab切换和验证
                result = self.flow_emp_appointment.切换Tab(target_tab)

                # 业务断言：切换成功且验证通过
                assert result['success'], f"切换到[{target_tab}]失败: {result['message']}"

                # 添加Tab内容到Allure附件
                tab_content = result.get('tab_content', '')
                if tab_content:
                    allure.attach(
                        tab_content,
                        name=f"{target_tab}-内容摘要",
                        attachment_type=allure.attachment_type.TEXT
                    )

                logger.info(f"✅ 步骤{step_num}: [{target_tab}] Tab切换成功并验证通过")

        with allure.step(f"{len(TAB_SWITCH_SEQUENCE) + 2}. 最终验证 - 确认在最后一个Tab"):
            # 验证最终状态
            final_tab = self.flow_emp_appointment.appointment_management_init_page.获取当前激活的Tab()
            expected_final_tab = TAB_SWITCH_SEQUENCE[-1]

            allure.attach(
                f"最终激活Tab: {final_tab}\n期望Tab: {expected_final_tab}",
                name="最终状态验证",
                attachment_type=allure.attachment_type.TEXT
            )

            # 断言最终在预期的Tab上
            assert final_tab == expected_final_tab, \
                f"最终Tab不匹配 - 实际: {final_tab}, 期望: {expected_final_tab}"

            logger.info(f"✅ 最终验证通过！当前在 [{final_tab}] Tab")

        logger.info("🎉 预约管理Tab来回切换测试全部通过！")

    @allure.title("人端-每个Tab单独切换验证")
    @pytest.mark.parametrize("tab_name", ALL_TABS)
    def test_appointment_single_tab_switch(self, tab_name):
        """
        分别测试每个Tab的单独切换：
        - 时间表
        - 预约表
        - 房间表
        每次都验证内容正常展示
        """
        with allure.step(f"1. 切换到【{tab_name}】Tab"):
            # 执行Tab切换
            result = self.flow_emp_appointment.切换Tab(tab_name)

            # 业务断言
            assert result['success'], f"切换到[{tab_name}]失败: {result['message']}"

            # 添加内容到Allure附件
            tab_content = result.get('tab_content', '')
            if tab_content:
                allure.attach(
                    tab_content,
                    name=f"{tab_name}-详细内容",
                    attachment_type=allure.attachment_type.TEXT
                )

            logger.info(f"✅ [{tab_name}] Tab切换并验证成功")

    @allure.title("人端-Tab完整循环切换（时间表→预约表→房间表→时间表）")
    def test_appointment_tab_full_cycle(self):
        """
        测试完整的Tab循环：
        时间表(默认) → 预约表 → 房间表 → 时间表(回到起点)
        """
        global ALL_TABS

        full_cycle = ["预约表", "房间表", "时间表"]  # 从默认的时间表开始切换

        results_summary = []

        for index, target_tab in enumerate(full_cycle):
            step_num = index + 1

            with allure.step(f"{step_num}. 循环切换到【{target_tab}】"):
                result = self.flow_emp_appointment.切换Tab(target_tab)

                # 业务断言
                assert result['success'], f"循环步骤{step_num}失败[{target_tab}]: {result['message']}"

                # 记录结果
                step_result = {
                    "step": step_num,
                    "tab": target_tab,
                    "status": "✓ 通过",
                    "content_preview": result.get('tab_content', '')[:100] if result.get('tab_content') else ""
                }
                results_summary.append(step_result)

                # 添加内容到Allure
                if result.get('tab_content'):
                    allure.attach(
                        result['tab_content'],
                        name=f"循环{step_num}-{target_tab}",
                        attachment_type=allure.attachment_type.TEXT
                    )

                logger.info(f"✅ 循环{step_num}: [{target_tab}] 通过")

        # 生成汇总报告
        summary_text = "\n".join([
            f"步骤{r['step']}: [{r['tab']}] - {r['status']}"
            for r in results_summary
        ])

        allure.attach(
            summary_text,
            name="循环切换汇总",
            attachment_type=allure.attachment_type.TEXT
        )

        logger.info("🎉 Tab完整循环测试通过！\n" + summary_text)

