# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: test_manage_schedule_staff.py
@time: 2026-04-17
"""
import allure
import pytest

from config import config, logger


@allure.feature("管理端 - 预约模块")
@allure.story("预约-员工排班")
class TestManageScheduleStaff:

    @pytest.fixture(autouse=True)
    def setup_flow(self, schedule_flow_fixture):
        """使用管理端预约模块 flow 完成员工排班页面初始化"""
        logger.info("初始化管理端员工排班页面...")
        self.flow = schedule_flow_fixture

        schedule_data = config.test_data_manage.预约测试数据.员工排班
        with allure.step("进入员工排班页面并选择门店"):
            result = self.flow.enter_staff_schedule_page(schedule_data["门店"])
            assert result["success"], result["message"]

    @allure.title("初始化登录并进入员工排班页面")
    def test_enter_manage_staff_schedule_page(self):
        schedule_data = config.test_data_manage.预约测试数据.员工排班
        allure.attach(
            f"当前URL: {self.flow.page.url}",
            "员工排班页面初始化信息",
            allure.attachment_type.TEXT
        )
        assert self.flow.schedule_home_page.验证在员工排班页面(), "当前页面未看到员工排班入口或标题"
        assert self.flow.schedule_home_page.验证已选门店(schedule_data["门店"]), (
            f"未看到已选择门店【{schedule_data['门店']}】"
        )

    @allure.title("批量排班")
    def test_check_and_cleanup(self):
        schedule_data = config.test_data_manage.预约测试数据.员工排班
        result = self.flow.批量排班(
            employee_names=schedule_data["服务人员"],
            shift_name=schedule_data["班次"]
        )
        assert result["success"], result["message"]