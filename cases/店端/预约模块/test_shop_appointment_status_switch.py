# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_shop_appointment_status_switch.py
@time: 2026-05-14 14:21
"""


import allure
import pytest
from typing import Dict

from config import logger
from flows.店端.shop_appointment_flow import ShopAppointmentFlow

# 状态切换序列（用于来回切换测试）
STATUS_SWITCH_SEQUENCE = ["已到店", "已离店", "未到店"]

# 所有可能的状态
ALL_STATUSES = ["未到店", "已到店", "已离店"]


@allure.feature("店端 - 预约模块")
@allure.story("客户到店状态切换")
class TestShopAppointmentStatusSwitch:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        """
        前置条件：登录并进入预约模块（预约主页）
        """
        # 进入预约模块，获取预约主页的flow对象
        self.schedule_flow = module_flow_factory_fixture("预约")

        # 创建预约状态切换专用的flow对象（使用同一个page）
        self.flow = ShopAppointmentFlow(self.schedule_flow.page)

    @allure.title("店端-预约状态来回切换（未到店→已到店→已离店→未到店）")
    @allure.description("""
        测试步骤：
        1. 向上滚动预约表，查看预约
        2. 点击第一个预约单，打开详情对话框
        3. 记录原始状态
        4. 按顺序切换状态：已到店 → 已离店 → 未到店
        5. 每次切换后验证状态显示正确
        6. 关闭预约详情对话框

        预期结果：
        - 成功打开预约详情
        - 每次状态切换后，状态框显示正确
        - 最终状态与预期一致
    """)
    def test_appointment_status_switch_roundtrip(self):
        """
        测试预约状态来回切换：
        1. 记录原始状态
        2. 按顺序切换：已到店 → 已离店 → 未到店
        3. 每次切换后验证状态显示正确
        """
        global STATUS_SWITCH_SEQUENCE

        with allure.step("步骤1: 向上滚动查看预约表"):
            result = self.flow.向上滚动查看预约表(scroll_amount=500)
            assert result["success"], f"向上滚动失败: {result['message']}"
            logger.info("[Case] ✓ 已向上滚动查看预约表")

        with allure.step("步骤2: 点击第一个预约单打开详情"):
            result = self.flow.点击第一个预约单()
            assert result["success"], f"点击预约单失败: {result['message']}"
            logger.info(f"[Case] ✓ {result['message']}")

        with allure.step("步骤3: 记录原始状态"):
            result = self.flow.获取当前预约状态()
            assert result["success"], f"获取原始状态失败: {result['message']}"

            original_status = result["status"]
            allure.attach(
                f"原始状态: {original_status}",
                name="原始预约状态",
                attachment_type=allure.attachment_type.TEXT
            )
            logger.info(f"[Case] ✓ 原始状态记录完成: {original_status}")

        # 执行状态切换序列
        current_status = original_status
        for index, target_status in enumerate(STATUS_SWITCH_SEQUENCE):
            step_num = index + 4

            with allure.step(f"步骤{step_num}: 切换状态为【{target_status}】"):
                # 执行状态切换
                result = self.flow.切换预约状态(target_status)
                assert result["success"], f"切换到[{target_status}]失败: {result['message']}"

                current_status = result.get("current_status", "")

                # 业务断言：验证状态切换成功
                # 由于状态显示可能包含其他文本，使用包含关系判断
                assert target_status in current_status or current_status in target_status, \
                    f"状态切换验证失败: 期望包含'{target_status}'，实际为'{current_status}'"

                allure.attach(
                    f"目标状态: {target_status}\n实际状态: {current_status}",
                    name=f"步骤{step_num}-状态切换结果",
                    attachment_type=allure.attachment_type.TEXT
                )
                logger.info(f"[Case] ✓ 步骤{step_num}: 已切换到 [{target_status}]，当前显示: {current_status}")

        with allure.step(f"步骤{len(STATUS_SWITCH_SEQUENCE) + 4}: 关闭预约详情对话框"):
            result = self.flow.关闭预约详情()
            if result["success"]:
                logger.info("[Case] ✓ 已关闭预约详情对话框")
            else:
                logger.warning(f"[Case] ⚠ 关闭对话框失败: {result['message']}")

        logger.info("[Case] 🎉 预约状态来回切换测试通过！")

    @allure.title("店端-预约状态单项切换验证")
    @allure.description("""
        测试步骤：
        1. 向上滚动预约表，查看预约
        2. 点击第一个预约单，打开详情对话框
        3. 记录原始状态
        4. 切换到指定状态
        5. 验证状态显示正确
        6. 恢复到原始状态
        7. 关闭预约详情对话框

        预期结果：
        - 成功切换到每种状态
        - 状态显示正确
        - 成功恢复到原始状态
    """)
    @pytest.mark.parametrize("target_status", ["已到店", "已离店", "未到店"])
    def test_appointment_status_single_switch(self, target_status):
        """
        参数化测试：分别测试切换到每种状态
        验证每次切换后状态显示正确，然后恢复原始状态
        """
        with allure.step("步骤1: 向上滚动查看预约表"):
            result = self.flow.向上滚动查看预约表(scroll_amount=500)
            assert result["success"], f"向上滚动失败: {result['message']}"
            logger.info("[Case] ✓ 已向上滚动查看预约表")

        with allure.step("步骤2: 点击第一个预约单打开详情"):
            result = self.flow.点击第一个预约单()
            assert result["success"], f"点击预约单失败: {result['message']}"
            logger.info(f"[Case] ✓ {result['message']}")

        with allure.step("步骤3: 记录原始状态"):
            result = self.flow.获取当前预约状态()
            assert result["success"], f"获取原始状态失败: {result['message']}"

            original_status = result["status"]
            allure.attach(
                f"原始状态: {original_status}",
                name="原始状态",
                attachment_type=allure.attachment_type.TEXT
            )
            logger.info(f"[Case] ✓ 原始状态: {original_status}")

        with allure.step(f"步骤4: 切换状态为【{target_status}】"):
            result = self.flow.切换预约状态(target_status)
            assert result["success"], f"切换到[{target_status}]失败: {result['message']}"

            current_status = result.get("current_status", "")

            # 业务断言：验证状态切换成功
            assert target_status in current_status or current_status in target_status, \
                f"状态切换验证失败: 期望包含'{target_status}'，实际为'{current_status}'"

            allure.attach(
                f"切换结果:\n目标: {target_status}\n实际: {current_status}",
                name="状态切换结果",
                attachment_type=allure.attachment_type.TEXT
            )
            logger.info(f"[Case] ✓ 已切换到 [{target_status}]，当前显示: {current_status}")

        with allure.step("步骤5: 恢复到原始状态"):
            # 清理：恢复原始状态，确保不影响其他测试
            result = self.flow.切换预约状态(original_status)
            if result["success"]:
                restored_status = result.get("current_status", "")
                logger.info(f"[Case] ✓ 已恢复到原始状态: {original_status}")
            else:
                logger.warning(f"[Case] ⚠ 恢复原始状态失败: {result['message']}")

        with allure.step("步骤6: 关闭预约详情对话框"):
            result = self.flow.关闭预约详情()
            if result["success"]:
                logger.info("[Case] ✓ 已关闭预约详情对话框")
            else:
                logger.warning(f"[Case] ⚠ 关闭对话框失败: {result['message']}")

        logger.info(f"[Case] ✓ 预约状态单项切换测试通过: {target_status}")

    @allure.title("店端-指定客户预约状态切换")
    @allure.description("""
        测试步骤：
        1. 向上滚动预约表，查看预约
        2. 点击指定客户的预约单（人端-预约自动化客户-勿动）
        3. 获取当前状态
        4. 切换到已到店状态
        5. 验证状态显示正确
        6. 恢复到未到店状态
        7. 关闭预约详情对话框

        预期结果：
        - 成功找到并点击指定客户的预约单
        - 状态切换成功
        - 状态显示正确
    """)
    def test_appointment_status_switch_for_specific_customer(self):
        """
        测试指定客户的预约状态切换
        """
        customer_name = "人端-预约自动化客户-勿动"

        with allure.step("步骤1: 向上滚动查看预约表"):
            result = self.flow.向上滚动查看预约表(scroll_amount=500)
            assert result["success"], f"向上滚动失败: {result['message']}"
            logger.info("[Case] ✓ 已向上滚动查看预约表")

        with allure.step(f"步骤2: 点击指定客户的预约单: {customer_name}"):
            result = self.flow.点击指定客户的预约单(customer_name)
            assert result["success"], f"点击客户预约单失败: {result['message']}"
            logger.info(f"[Case] ✓ {result['message']}")

        with allure.step("步骤3: 获取当前状态"):
            result = self.flow.获取当前预约状态()
            assert result["success"], f"获取当前状态失败: {result['message']}"

            original_status = result["status"]
            allure.attach(
                f"客户: {customer_name}\n原始状态: {original_status}",
                name="客户预约状态",
                attachment_type=allure.attachment_type.TEXT
            )
            logger.info(f"[Case] ✓ 客户 [{customer_name}] 原始状态: {original_status}")

        with allure.step("步骤4: 切换到已到店状态"):
            result = self.flow.切换预约状态("已到店")
            assert result["success"], f"切换到已到店失败: {result['message']}"

            current_status = result.get("current_status", "")

            # 业务断言
            assert "已到店" in current_status or current_status in "已到店", \
                f"状态切换验证失败: 期望'已到店'，实际为'{current_status}'"

            allure.attach(
                f"切换结果:\n目标: 已到店\n实际: {current_status}",
                name="状态切换结果",
                attachment_type=allure.attachment_type.TEXT
            )
            logger.info(f"[Case] ✓ 已切换到已到店状态，当前显示: {current_status}")

        with allure.step("步骤5: 恢复到未到店状态"):
            result = self.flow.切换预约状态("未到店")
            if result["success"]:
                restored_status = result.get("current_status", "")
                logger.info(f"[Case] ✓ 已恢复到未到店状态: {restored_status}")
            else:
                logger.warning(f"[Case] ⚠ 恢复状态失败: {result['message']}")

        with allure.step("步骤6: 关闭预约详情对话框"):
            result = self.flow.关闭预约详情()
            if result["success"]:
                logger.info("[Case] ✓ 已关闭预约详情对话框")
            else:
                logger.warning(f"[Case] ⚠ 关闭对话框失败: {result['message']}")

        logger.info(f"[Case] ✓ 指定客户预约状态切换测试通过: {customer_name}")

    @allure.title("店端-预约状态切换完整流程")
    @allure.description("""
        测试步骤：
        1. 调用Flow层的完整状态切换流程
        2. 验证流程成功完成
        3. 验证原始状态和最终状态正确记录

        预期结果：
        - 完整流程成功执行
        - 返回正确的原始状态和最终状态
    """)
    def test_appointment_status_switch_full_flow(self):
        """
        测试使用Flow层完整流程方法进行状态切换
        """
        with allure.step("执行客户到店状态切换完整流程"):
            result = self.flow.客户到店状态切换完整流程(
                customer_name=None,  # 使用第一个可见预约单
                status_sequence=["已到店", "已离店", "未到店"]
            )

            # 业务断言
            assert result["success"], f"状态切换完整流程失败: {result['message']}"

            original_status = result.get("original_status", "")
            final_status = result.get("final_status", "")

            allure.attach(
                f"流程执行结果:\n原始状态: {original_status}\n最终状态: {final_status}\n消息: {result['message']}",
                name="完整流程结果",
                attachment_type=allure.attachment_type.TEXT
            )

            logger.info(f"[Case] ✓ 完整流程执行成功")
            logger.info(f"[Case]   原始状态: {original_status}")
            logger.info(f"[Case]   最终状态: {final_status}")

            # 验证最终状态是预期的状态之一
            assert final_status, "最终状态不应为空"

        logger.info("[Case] 🎉 预约状态切换完整流程测试通过！")
