# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: emp_home_flow.py
@time: 2026-05-06 14:49
"""

from typing import Dict

from config import logger
from driver.page_components.人端页面组件.emp_common_components import EmpCommonComponents
from page_objects.人端.主菜单.人端_主页 import 人端主页

class EmpHomeFlow:
    def __init__(self, page):
        self.page = page
        self.home_page = 人端主页(page)


    def goto_appointment_management(self):
        """进入预约管理模块"""
        try:
            self.home_page.点击预约管理()
            return {"success": True, "message": "成功进入预约管理模块"}
        except Exception as e:
            logger.error(f"进入预约管理初始页失败：{e}")
            return {"success": False, "message": f"进入预约管理初始页失败：{e}"}



