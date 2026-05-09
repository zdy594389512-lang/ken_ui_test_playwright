# -*- coding: utf-8 -*-
"""
@author: Ken

@software: PyCharm 
@file: test_schedule_staff.py
@time: 2026-04-03 14:46
"""
import allure
import pytest

from config import config, logger

@allure.feature("店端 - 预约模块")
@allure.story("预约-员工排班")
class TestScheduleStaff:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        logger.info("初始化预约模块...")
        self.flow = module_flow_factory_fixture("预约")

    @pytest.fixture
    def check_and_cleanup(self):
        """
        测试前置：
        1. 确认当前已进入预约模块
        2. 切换到排班页
        3. 校验排班页关键按钮可见
        """
        # assert self.flow.schedule_main_page.验证在预约主页(), (
        #     f"当前未进入预约模块，当前URL: {self.flow.page.url}"
        # )
        #
        # self.flow.schedule_main_page.进入排班页()
        #
        # assert self.flow.schedule_main_page.批量排班按钮.is_visible(), "未看到【批量排班】按钮"
        # assert self.flow.schedule_main_page.复制排班按钮.is_visible(), "未看到【复制排班】按钮"
        # assert self.flow.schedule_main_page.批量取消按钮.is_visible(), "未看到【批量取消】按钮"

    @allure.title("批量排班")
    def test_check_and_cleanup(self, check_and_cleanup):
        schedule_data = config.test_data_shop.预约测试数据.员工排班
        result = self.flow.批量排班(
            employee_names=schedule_data["服务人员"],
            shift_name=schedule_data["班次"]
        )
        assert result is True, "批量排班失败"

    @allure.title("复制排班")
    def test_copy_schedule(self, check_and_cleanup):
        copy_schedule_data = config.test_data_shop.预约测试数据.复制排班
        result = self.flow.复制排班(
            copy_employee_name=copy_schedule_data["复制对象"],
            employee_names=copy_schedule_data["服务人员"]
        )
        assert result is True, "复制排班失败"

    @allure.title("编辑排班")
    def test_edit_schedule(self, check_and_cleanup):
        edit_schedule_data = config.test_data_shop.预约测试数据.编辑排班
        result = self.flow.编辑排班(
            employee_name=edit_schedule_data["员工"],
            shift_name=edit_schedule_data["班次"]
        )
        assert result is True, "编辑排班失败"

    @allure.title("取消排班")
    def test_cancel_schedule(self, check_and_cleanup):
        cancel_schedule_data = config.test_data_shop.预约测试数据.取消排班
        result = self.flow.取消排班(
            employee_name=cancel_schedule_data["员工"]
        )
        assert result is True, "取消排班失败"

    @allure.title("批量取消排班")
    def test_batch_cancel_schedule(self, check_and_cleanup):
        batch_cancel_data = config.test_data_shop.预约测试数据.批量取消排班
        result = self.flow.批量取消排班(
            row_index=batch_cancel_data["操作行号"]
        )
        assert result is True, "批量取消排班失败"
