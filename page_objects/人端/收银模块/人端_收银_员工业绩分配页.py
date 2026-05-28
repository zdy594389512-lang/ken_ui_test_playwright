# -*- coding: utf-8 -*-
"""
人端-收银-员工业绩分配页
"""
from typing import Dict

from driver.base_page import BasePage


class 人端_收银_员工业绩分配页(BasePage):
    """人端-收银-员工业绩分配页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.业绩分配_标题 = page.get_by_text("员工业绩", exact=True)
        self.快速添加跟进人员_按钮 = page.locator("ons-list[ng-click='addFollowerList(false)']")
        self.选择员工批量分配_选项按钮 = page.get_by_text(
            "将当前选择员工批量分配到项目中", exact=True
        ).locator("../i")
        self.确认分配按钮 = page.get_by_text(
            "将当前选择员工批量分配到项目中", exact=True
        ).locator("../..").locator("ons-button[ng-click='save()']")

    def 验证在人端_收银_员工业绩分配页(self) -> Dict:
        try:
            self.业绩分配_标题.wait_for(state="visible")
            self.快速添加跟进人员_按钮.wait_for(state="visible")
            self.选择员工批量分配_选项按钮.wait_for(state="visible")
            return {"success": True, "message": "进入了收银员工业绩分配页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 点击快速添加跟进人员(self):
        self.快速添加跟进人员_按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(1000)

    def 勾选已选员工批量分配并确认分配(self):
        if "icon-yuangou" not in (self.选择员工批量分配_选项按钮.get_attribute("class") or ""):
            self.选择员工批量分配_选项按钮.click()
        self.page.wait_for_timeout(100)
        self.确认分配按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(1200)
