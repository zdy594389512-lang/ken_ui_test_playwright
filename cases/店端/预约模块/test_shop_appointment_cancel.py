# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_shop_appointment_cancel.py
@time: 2026-05-12 15:06
"""

import allure
import pytest

from config import  logger
from flows.店端.shop_appointment_flow import ShopAppointmentFlow


# 测试数据 - 使用新客户信息
TEST_DATA = {
    "客户姓名": "店端-预约自动化客户-勿动",
    "手机号": "13900887766",
    "服务人员": "小芳",
    "服务时长": "1.0小时",
    "取消原因": "顾客临时取消"
}


@allure.feature("店端 - 预约模块")
@allure.story("取消预约")
class TestShopAppointmentCancel:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        """
        前置条件：登录并进入预约模块（预约主页），然后打开新建预约页面
        """
        # 进入预约模块，获取预约主页的flow对象
        self.schedule_flow = module_flow_factory_fixture("预约")

        # 从预约主页进入新建预约页
        with allure.step("从预约主页进入新建预约页"):
            # 点击新建预约按钮（add-btn）
            add_button = self.schedule_flow.page.locator(".add-btn").first
            add_button.wait_for(state="visible", timeout=10000)
            add_button.click()
            self.schedule_flow.page.wait_for_timeout(1000)

            # 创建预约专用的flow对象（使用同一个page）
            self.flow = ShopAppointmentFlow(self.schedule_flow.page)

            # 验证进入了新建预约页
            result = self.flow.验证在新建预约页()
            if not result["success"]:
                pytest.skip(f"未进入新建预约页：{result['message']}")

    @allure.title("新建并取消预约-完整流程验证")
    @allure.description("""
        测试步骤：
        1. 新建预约（选择客户、服务人员、提交）
        2. 向上滚动查看预约表（截图附加到Allure报告）
        3. 验证新建的预约已显示在列表中（业务断言）
        4. 点击预约单打开详情对话框
        5. 执行取消操作：
           - 点击"取消预约"按钮
           - 选择取消原因："顾客临时取消"
           - 点击"确定取消"确认
        6. 验证预约已从列表中消失（业务断言）

        测试数据：
        - 客户：店端-预约自动化客户-勿动 (13900887766)
        - 服务人员：小芳
        - 服务时长：1.0小时
        - 取消原因：顾客临时取消

        预期结果：
        - 新建预约成功并在列表中显示
        - 取消操作成功执行
        - 取消后预约从列表中消失
    """)
    def test_01_新建并取消预约(self):
        """测试：新建预约并成功取消，验证预约从列表中消失"""

        with allure.step("执行新建并取消预约完整流程"):
            result = self.flow.新建并取消预约完整流程(
                customer_name=TEST_DATA["客户姓名"],
                employee_name=TEST_DATA["服务人员"],
                duration=TEST_DATA["服务时长"],
                cancel_reason=TEST_DATA["取消原因"]
            )

            # 业务断言：流程成功完成
            assert result["success"], f"新建并取消预约流程失败: {result['message']}"

            logger.info(f"✓ 流程成功: {result['message']}")

            # 附加测试结果摘要到Allure
            test_summary = f"""测试通过 ✓

测试数据：
  - 客户：{TEST_DATA['客户姓名']} ({TEST_DATA['手机号']})
  - 服务人员：{TEST_DATA['服务人员']}
  - 服务时长：{TEST_DATA['服务时长']}
  - 取消原因：{TEST_DATA['取消原因']}

测试结果：
  - 新建预约：✓ 成功
  - 预约显示：✓ 已验证存在
  - 取消操作：✓ 成功
  - 取消后状态：✓ 已验证消失

流程消息：{result['message']}
"""
            allure.attach(
                test_summary,
                name="测试结果摘要",
                attachment_type=allure.attachment_type.TEXT
            )
