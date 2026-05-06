# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约管理_预约详情页.py
@time: 2026-05-06 17:25
"""

from config import logger
from driver.base_page import BasePage


class 人端_预约管理_预约详情页(BasePage):
    """人端预约管理预约详情页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        # 标题与tab
        self.预约管理_预约详情页标题 = page.locator(".toolbar__title").filter(has_text="预约详情")

        self.预约日期 = page.get_by_text("预约日期").locator("../div").nth(1)
        self.服务人员 = page.get_by_text("服务人员", exact=True).locator("../../div").nth(1)
        self.预约项目 = page.get_by_text("预约项目", exact=True).locator("../../div").nth(1)

        self.客户到店 = page.locator("ons-button").get_by_text("客户到店")
        self.保存修改 = page.locator("ons-button").get_by_text("保存修改")

    def 验证在预约详情页(self) -> bool:
        """验证当前在预约详情页"""
        self.等待页面稳定()
        try:
            self.预约管理_预约详情页标题.wait_for(state="visible")
            self.时间表_tab.wait_for(state="visible")
            self.预约表_tab.wait_for(state="visible")
            self.房间表_tab.wait_for(state="visible")

            # 验证默认选中时间表tab
            class_attr = self.时间表_tab.get_attribute("class")
            if class_attr is None or "checked" not in class_attr.split():
                return False
            self.page.wait_for_timeout(500)
            return True
        except:
            return False

    def 获取预约详情(self):
        date = self.预约日期.inner_text().strip()
        service_person = self.服务人员.inner_text().strip()
        project = self.预约项目.inner_text().strip()
        return {"预约日期": date, "服务人员": service_person, "预约项目": project}

    def 点击客户到店(self):
        self.客户到店.click()
        self.等待页面稳定()

    def 点击保存修改(self):
        self.保存修改.click()
        self.等待页面稳定()
