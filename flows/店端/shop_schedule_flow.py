# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm 
@file: shop_schedule_flow.py
@time: 2026-04-03
"""
from page_objects.店端.主菜单.店端_主页 import 店端主页
from page_objects.店端.预约模块.店端_预约主页 import 店端_预约主页


class ShopScheduleFlow:
    """店端预约业务流程封装"""

    def __init__(self, page):
        self.page = page
        self.shop_main_page = 店端主页(page)
        self.schedule_main_page = 店端_预约主页(page)
        self._manage_api_biz_utils = None

    def 批量排班(self, employee_names: list[str], shift_name: str = "通班"):
        """批量排班"""
        self.schedule_main_page.批量排班(employee_names, shift_name)
        return True

    def 复制排班(self, copy_employee_name: str, employee_names: list[str]):
        """复制排班"""
        self.schedule_main_page.复制排班(copy_employee_name, employee_names)
        return True

    def 取消排班(self, employee_name: str):
        """取消排班"""
        self.schedule_main_page.取消排班(employee_name)
        return True

    def 编辑排班(self, employee_name: str, shift_name: str):
        """编辑排班"""
        self.schedule_main_page.编辑排班(employee_name, shift_name)
        return True

    def 批量取消排班(self, row_index: int = 0):
        """批量取消排班"""
        self.schedule_main_page.批量取消排班(row_index)
        return True
