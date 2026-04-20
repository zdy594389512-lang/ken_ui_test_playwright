# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: manage_schedule_flow.py
@time: 2026-04-17
"""
from typing import Dict, Any

from page_objects.管理端.预约模块.管理端_排班主页 import 管理端排班主页


class ManageScheduleFlow:
    """管理端预约模块员工排班业务流"""

    def __init__(self, page):
        self.page = page
        self.schedule_home_page = 管理端排班主页(page)

    def enter_staff_schedule_page(self, shop_name: str) -> Dict[str, Any]:
        try:
            self.schedule_home_page.进入员工排班页面()
            self.schedule_home_page.选择排班设置门店(shop_name)
            return {
                "success": True,
                "message": f"进入员工排班页面并选择门店[{shop_name}]成功"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"进入员工排班页面失败: {str(e)}"
            }

    def 批量排班(self, employee_names: list[str], shift_name: str = "通班") -> Dict[str, Any]:
        try:
            self.schedule_home_page.批量排班(employee_names, shift_name)
            return {
                "success": True,
                "message": f"批量排班成功，班次[{shift_name}]，服务人员{employee_names}"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"批量排班失败: {str(e)}"
            }