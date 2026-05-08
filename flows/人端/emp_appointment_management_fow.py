# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: emp_appointment_management_fow.py
@time: 2026-05-06 14:13
"""

from typing import Dict

from driver.page_components.人端页面组件.emp_common_components import EmpCommonComponents
from page_objects.人端.预约模块.人端_预约管理_起始页 import 人端_预约管理_起始页
from page_objects.人端.预约模块.人端_预约管理_预约详情页 import 人端_预约管理_预约详情页


class EmpAppointmentManagementFlow:
    def __init__(self, page):
        self.page = page
        self.appointment_management_init_page = 人端_预约管理_起始页(page)
        self.appointment_management_details_page = 人端_预约管理_预约详情页(page)
        self.emp_common_components = EmpCommonComponents(page)

    def 在预约管理起始页选择1个预约单(self, product_name: str) -> Dict:
        """在预约管理起始页选择1个预约单"""
        return self.appointment_management_init_page.选择已选项目的第一个预约单(product_name=product_name)


    def 在预约详情页点击客户到店(self):
        self.appointment_management_details_page.点击客户到店()

    def 在预约详情页点击保存修改(self):
        self.appointment_management_details_page.点击保存修改()

    def 在预约详情页获取预约详情(self)->Dict:
        return self.appointment_management_details_page.获取预约详情()

    def 在预约详情页点击取消预约(self):
        try:
            self.appointment_management_details_page.点击取消预约()
            self.appointment_management_details_page.选择预约取消原因()
            self.appointment_management_details_page.点击确认取消预约()

            # 点击关闭取消预约弹窗
            self.appointment_management_init_page.点击关闭取消预约弹窗()
            # 确认取消预约后，跳转回到预约管理起始页
            self.appointment_management_init_page.验证在预约管理起始页()
            return {"success": True}
        except Exception as e:
            return {"success": False, "message": str(e)}
