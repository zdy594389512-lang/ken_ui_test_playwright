# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_shop_appointment_details.py
@time: 2026-05-09 14:02
"""


import pytest
import allure
from typing import Dict

from config import logger
from flows.店端.shop_appointment_flow import ShopAppointmentFlow


@allure.feature("店端 - 预约模块")
@allure.story("预约详情")
class TestShopAppointmentDetails:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        """
        前置条件：登录并进入预约模块（预约主页）
        """
        # 进入预约模块，获取预约主页的flow对象
        self.schedule_flow = module_flow_factory_fixture("预约")

        # 创建预约详情专用的flow对象（使用同一个page）
        self.flow = ShopAppointmentFlow(self.schedule_flow.page)

    @allure.title("查看预约详情-滚动并点击第一个预约单")
    @allure.description("""
        测试步骤：
        1. 向上滚动预约表视图，以便看到早上的预约
        2. 截图保存当前视图（附加到Allure报告）
        3. 点击第一个预约单，打开预约详情对话框
        4. 获取预约详情内容（附加到Allure报告）
        5. 验证预约详情展示正确（业务断言）
        6. 关闭预约详情对话框

        预期结果：
        - 成功向上滚动并看到预约内容
        - 成功点击预约单并打开详情
        - 预约详情包含客户信息、服务人员、时间等关键字段
        - 详情展示正确且完整
    """)
    def test_01_查看预约详情(self):
        """测试：向上滚动查看预约表，点击第一个预约单，验证详情展示正确"""

        with allure.step("执行查看预约详情流程"):
            result = self.flow.查看预约详情流程()

            # 业务断言：流程成功完成
            assert result["success"], f"查看预约详情流程失败: {result['message']}"

            logger.info(f"✓ 流程成功: {result['message']}")
            logger.info(f"✓ 获取到 {len(result.get('detail_content', {}))} 个字段")

            # 验证返回的详情内容不为空
            detail_content = result.get("detail_content", {})
            assert len(detail_content) > 0, "预约详情内容为空"

            # 验证必填字段存在
            assert "客户信息" in detail_content, "缺少必填字段: 客户信息"
            assert detail_content["客户信息"], "客户信息为空"

            logger.info(f"✓ 客户信息: {detail_content['客户信息'][:50]}...")

            allure.attach(
                f"测试通过\n详情字段数: {len(detail_content)}\n主要信息:\n" +
                "\n".join([f"  {k}: {str(v)[:50]}" for k, v in list(detail_content.items())[:5]]),
                name="测试结果摘要",
                attachment_type=allure.attachment_type.TEXT
            )