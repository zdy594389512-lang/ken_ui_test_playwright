# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: manage_schedule_flow.py
@time: 2026-04-17
"""
from pathlib import Path
from typing import Any, Dict

from config import base_dir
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
                "message": f"进入员工排班页面并选择门店[{shop_name}]成功",
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"进入员工排班页面失败: {str(e)}",
            }

    def 批量排班(self, employee_names: list[str], shift_name: str = "通班") -> Dict[str, Any]:
        try:
            self.schedule_home_page.批量排班(employee_names, shift_name)
            return {
                "success": True,
                "message": f"批量排班成功，班次[{shift_name}]，服务人员{employee_names}",
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"批量排班失败: {str(e)}",
            }

    def 复制排班(self, copy_employee_name: str, employee_names: list[str]) -> Dict[str, Any]:
        try:
            self.schedule_home_page.复制排班(copy_employee_name, employee_names)
            return {
                "success": True,
                "message": f"复制排班成功，复制对象[{copy_employee_name}]，服务人员{employee_names}",
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"复制排班失败: {str(e)}",
            }

    def 编辑排班(self, employee_name: str, shift_name: str) -> Dict[str, Any]:
        try:
            self.schedule_home_page.编辑排班(employee_name, shift_name)
            return {
                "success": True,
                "message": f"编辑排班成功，员工[{employee_name}]，班次[{shift_name}]",
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"编辑排班失败: {str(e)}",
            }

    def 取消排班(self, employee_name: str) -> Dict[str, Any]:
        try:
            self.schedule_home_page.取消排班(employee_name)
            return {
                "success": True,
                "message": f"取消排班成功，员工[{employee_name}]",
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"取消排班失败: {str(e)}",
            }

    def 批量取消排班(self, row_index: int = 0) -> Dict[str, Any]:
        try:
            self.schedule_home_page.批量取消排班(row_index)
            return {
                "success": True,
                "message": f"批量取消排班成功，行号[{row_index}]",
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"批量取消排班失败: {str(e)}",
            }

    def 导入排班(
        self,
        file_path: str,
        expected_total: int | None = None,
        expected_success: int | None = None,
        expected_failed: int = 0,
    ) -> Dict[str, Any]:
        try:
            resolved_path = Path(file_path)
            if not resolved_path.is_absolute():
                resolved_path = Path(base_dir) / resolved_path
            self.schedule_home_page.导入排班(
                resolved_path,
                expected_total=expected_total,
                expected_success=expected_success,
                expected_failed=expected_failed,
            )
            return {
                "success": True,
                "message": f"导入排班成功，文件[{resolved_path}]",
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"导入排班失败: {str(e)}",
            }
