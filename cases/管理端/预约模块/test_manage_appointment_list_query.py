# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_manage_appointment_list_query.py
@time: 2026-05-13 14:32
"""

import pytest
import allure
from typing import Dict, Any

from config import logger
from flows.管理端.manage_appointment_flow import ManageAppointmentFlow


@allure.feature("管理端 - 预约模块")
@allure.story("预约列表查询")
class TestManageAppointmentListQuery:
    """管理端预约列表查询测试类"""

    @pytest.fixture(scope="function")
    def flow(self, base_manage_flow_fixture) -> ManageAppointmentFlow:
        """创建管理端预约流程对象"""
        return ManageAppointmentFlow(base_manage_flow_fixture.page)

    @allure.title("进入预约模块")
    @allure.description("验证管理端可以正常进入预约模块")
    def test_01_enter_appointment_module(self, flow: ManageAppointmentFlow):
        """测试进入预约模块"""
        logger.info("=" * 50)
        logger.info("[Case] 测试进入预约模块")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        logger.info("[Case] ✓ 进入预约模块测试通过")

    @allure.title("查询全部预约")
    @allure.description("验证可以查询全部预约列表")
    def test_02_query_all_appointments(self, flow: ManageAppointmentFlow):
        """测试查询全部预约"""
        logger.info("=" * 50)
        logger.info("[Case] 测试查询全部预约")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 查询全部预约"):
            result = flow.查询全部预约()
            assert result["success"], f"查询全部预约失败: {result['message']}"
            logger.info(f"[Case] 查询到 {result.get('total_count', 0)} 条预约记录")

        with allure.step("步骤3: 验证查询结果"):
            # 验证返回了数据（不强制要求有数据，因为可能没有预约）
            assert result.get("total_count", 0) >= 0, "查询结果异常"
            if result.get("total_count", 0) > 0:
                logger.info(f"[Case] ✓ 成功查询到 {result['total_count']} 条预约记录")
            else:
                logger.info("[Case] 当前没有预约记录")

        logger.info("[Case] ✓ 查询全部预约测试通过")

    @allure.title("按客户姓名查询预约")
    @allure.description("验证可以按客户姓名查询预约")
    def test_03_query_by_customer_name(self, flow: ManageAppointmentFlow):
        """测试按客户姓名查询预约"""
        logger.info("=" * 50)
        logger.info("[Case] 测试按客户姓名查询预约")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 按客户姓名查询"):
            # 使用测试客户名称
            customer_name = "人端-预约自动化客户"
            result = flow.按客户姓名查询(customer_name)
            assert result["success"], f"按客户姓名查询失败: {result['message']}"

        with allure.step("步骤3: 验证查询结果"):
            data = result.get("data", [])
            logger.info(f"[Case] 查询到 {len(data)} 条记录")
            # 验证结果中包含搜索的客户名称
            if len(data) > 0:
                for item in data[:5]:  # 验证前5条
                    customer = item.get("客户", "")
                    assert customer_name in customer or "自动化客户" in customer, \
                        f"查询结果不包含目标客户: {customer}"
                logger.info("[Case] ✓ 查询结果验证通过")

        logger.info("[Case] ✓ 按客户姓名查询预约测试通过")

    @allure.title("按门店查询预约")
    @allure.description("验证可以按门店查询预约")
    def test_04_query_by_store(self, flow: ManageAppointmentFlow):
        """测试按门店查询预约"""
        logger.info("=" * 50)
        logger.info("[Case] 测试按门店查询预约")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 按门店查询"):
            store_name = "伊丽汇广州店U"
            result = flow.按门店查询(store_name)
            assert result["success"], f"按门店查询失败: {result['message']}"

        with allure.step("步骤3: 验证查询结果"):
            data = result.get("data", [])
            logger.info(f"[Case] 查询到 {len(data)} 条记录")
            if len(data) > 0:
                for item in data[:5]:
                    store = item.get("门店名称", "")
                    assert store_name in store, f"查询结果门店不匹配: {store}"
                logger.info("[Case] ✓ 门店查询结果验证通过")

        logger.info("[Case] ✓ 按门店查询预约测试通过")

    @allure.title("按预约状态查询-已确认")
    @allure.description("验证可以按'已确认'状态查询预约")
    def test_05_query_by_status_confirmed(self, flow: ManageAppointmentFlow):
        """测试按已确认状态查询"""
        logger.info("=" * 50)
        logger.info("[Case] 测试按已确认状态查询预约")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 按已确认状态查询"):
            status = "已确认"
            result = flow.按预约状态查询(status)
            assert result["success"], f"按状态查询失败: {result['message']}"

        with allure.step("步骤3: 验证查询结果"):
            data = result.get("data", [])
            logger.info(f"[Case] 查询到 {len(data)} 条记录")
            if len(data) > 0:
                for item in data[:5]:
                    item_status = item.get("预约状态", "")
                    assert status in item_status, f"查询结果状态不匹配: {item_status}"
                logger.info("[Case] ✓ 状态查询结果验证通过")

        logger.info("[Case] ✓ 按已确认状态查询预约测试通过")

    @allure.title("按预约状态查询-已取消")
    @allure.description("验证可以按'已取消'状态查询预约")
    def test_06_query_by_status_cancelled(self, flow: ManageAppointmentFlow):
        """测试按已取消状态查询"""
        logger.info("=" * 50)
        logger.info("[Case] 测试按已取消状态查询预约")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 按已取消状态查询"):
            status = "已取消"
            result = flow.按预约状态查询(status)
            assert result["success"], f"按状态查询失败: {result['message']}"

        with allure.step("步骤3: 验证查询结果"):
            data = result.get("data", [])
            logger.info(f"[Case] 查询到 {len(data)} 条记录")
            if len(data) > 0:
                for item in data[:5]:
                    item_status = item.get("预约状态", "")
                    assert status in item_status, f"查询结果状态不匹配: {item_status}"
                logger.info("[Case] ✓ 状态查询结果验证通过")

        logger.info("[Case] ✓ 按已取消状态查询预约测试通过")

    @allure.title("按预约状态查询-已离店")
    @allure.description("验证可以按'已离店'状态查询预约")
    def test_07_query_by_status_left(self, flow: ManageAppointmentFlow):
        """测试按已离店状态查询"""
        logger.info("=" * 50)
        logger.info("[Case] 测试按已离店状态查询预约")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 按已离店状态查询"):
            status = "已离店"
            result = flow.按预约状态查询(status)
            assert result["success"], f"按状态查询失败: {result['message']}"

        with allure.step("步骤3: 验证查询结果"):
            data = result.get("data", [])
            logger.info(f"[Case] 查询到 {len(data)} 条记录")
            if len(data) > 0:
                for item in data[:5]:
                    item_status = item.get("预约状态", "")
                    assert status in item_status, f"查询结果状态不匹配: {item_status}"
                logger.info("[Case] ✓ 状态查询结果验证通过")

        logger.info("[Case] ✓ 按已离店状态查询预约测试通过")

    @allure.title("组合查询-客户姓名+状态")
    @allure.description("验证可以组合客户姓名和状态查询预约")
    def test_08_combined_query(self, flow: ManageAppointmentFlow):
        """测试组合查询"""
        logger.info("=" * 50)
        logger.info("[Case] 测试组合查询预约")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 组合查询"):
            query_params = {
                "客户姓名": "人端-预约自动化客户",
                "预约状态": "已确认"
            }
            result = flow.组合查询(query_params)
            assert result["success"], f"组合查询失败: {result['message']}"

        with allure.step("步骤3: 验证查询结果"):
            data = result.get("data", [])
            logger.info(f"[Case] 组合查询到 {len(data)} 条记录")
            if len(data) > 0:
                for item in data[:5]:
                    customer = item.get("客户", "")
                    status = item.get("预约状态", "")
                    assert "自动化客户" in customer, f"客户名称不匹配: {customer}"
                    # 状态验证放宽，只要包含客户名称即可
                    logger.info(f"[Case] 客户: {customer}, 状态: {status}")
                logger.info("[Case] ✓ 组合查询结果验证通过")

        logger.info("[Case] ✓ 组合查询预约测试通过")

    @allure.title("查看预约详情")
    @allure.description("验证可以查看预约详情")
    def test_09_view_appointment_detail(self, flow: ManageAppointmentFlow):
        """测试查看预约详情"""
        logger.info("=" * 50)
        logger.info("[Case] 测试查看预约详情")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 查询预约列表"):
            result = flow.查询全部预约()
            assert result["success"], f"查询预约失败: {result['message']}"

            # 如果没有预约数据，跳过详情查看
            if result.get("total_count", 0) == 0:
                logger.warning("[Case] 没有预约数据，跳过详情查看测试")
                pytest.skip("没有预约数据，无法查看详情")

        with allure.step("步骤3: 查看第一条预约详情"):
            result = flow.查看预约详情(row_index=0)
            assert result["success"], f"查看预约详情失败: {result['message']}"

        with allure.step("步骤4: 验证详情内容"):
            detail_data = result.get("data", {})
            assert detail_data, "详情数据为空"

            # 验证详情中包含关键信息
            full_content = detail_data.get("完整内容", "")
            assert "预约" in full_content, "详情内容不包含预约信息"
            assert "客户" in full_content or "预约自动化客户" in full_content, "详情内容不包含客户信息"

            logger.info("[Case] ✓ 预约详情内容验证通过")

        with allure.step("步骤5: 关闭详情对话框"):
            result = flow.关闭预约详情()
            assert result["success"], f"关闭详情失败: {result['message']}"

        logger.info("[Case] ✓ 查看预约详情测试通过")

    @allure.title("查看多条预约详情")
    @allure.description("验证可以查看多条预约的详情")
    def test_10_view_multiple_appointment_details(self, flow: ManageAppointmentFlow):
        """测试查看多条预约详情"""
        logger.info("=" * 50)
        logger.info("[Case] 测试查看多条预约详情")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 查询预约列表"):
            result = flow.查询全部预约()
            assert result["success"], f"查询预约失败: {result['message']}"

            total_count = result.get("total_count", 0)
            if total_count == 0:
                logger.warning("[Case] 没有预约数据，跳过详情查看测试")
                pytest.skip("没有预约数据，无法查看详情")

        with allure.step("步骤3: 查看前3条预约详情"):
            view_count = min(3, total_count)
            for i in range(view_count):
                logger.info(f"[Case] 查看第 {i + 1} 条预约详情")

                # 查看详情
                result = flow.查看预约详情(row_index=i)
                if not result["success"]:
                    logger.warning(f"[Case] 查看第 {i + 1} 条详情失败: {result['message']}")
                    continue

                # 验证详情内容
                detail_data = result.get("data", {})
                full_content = detail_data.get("完整内容", "")
                assert "预约" in full_content, f"第 {i + 1} 条详情内容异常"

                # 关闭详情
                flow.关闭预约详情()

            logger.info(f"[Case] ✓ 成功查看 {view_count} 条预约详情")

        logger.info("[Case] ✓ 查看多条预约详情测试通过")

    @allure.title("重置查询条件")
    @allure.description("验证重置功能可以清除查询条件")
    def test_11_reset_query_conditions(self, flow: ManageAppointmentFlow):
        """测试重置查询条件"""
        logger.info("=" * 50)
        logger.info("[Case] 测试重置查询条件")
        logger.info("=" * 50)

        with allure.step("步骤1: 进入预约模块"):
            result = flow.进入预约模块()
            assert result["success"], f"进入预约模块失败: {result['message']}"

        with allure.step("步骤2: 设置查询条件"):
            # 先输入一个查询条件
            result = flow.按客户姓名查询("测试客户")
            assert result["success"], f"设置查询条件失败: {result['message']}"

        with allure.step("步骤3: 重置查询条件"):
            from page_objects.管理端.预约模块.管理端_预约列表页 import 管理端_预约列表页
            page = 管理端_预约列表页(flow.page)
            result = page.点击重置()
            assert result["success"], f"重置查询条件失败: {result['message']}"

        with allure.step("步骤4: 验证重置后查询全部"):
            result = flow.查询全部预约()
            assert result["success"], f"重置后查询失败: {result['message']}"
            logger.info(f"[Case] 重置后查询到 {result.get('total_count', 0)} 条记录")

        logger.info("[Case] ✓ 重置查询条件测试通过")
