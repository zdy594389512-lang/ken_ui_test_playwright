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

        self.取消预约 = page.get_by_text("取消预约", exact=True)

        # 预约取消原因区域
        self.取消原因区域_标题 = page.get_by_text("选择取消原因", exact=True)
        self.取消原因_临时取消 = page.locator("ons-list-item").filter(has_text = "顾客临时取消")

        self.确认取消预约 = self.取消原因区域_标题.locator("../..").get_by_text("确认取消")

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
        try:
            date = self.预约日期.inner_text().strip()
            service_person = self.服务人员.inner_text().strip()
            project = self.预约项目.inner_text().strip()
            return {"success": True, "message": f"预约日期： {date} 服务人员： {service_person} 预约项目： {project}"}
        except Exception as e:
            logger.error(f"获取预约详情失败：{e}")
            return {"success": False, "message": f"获取预约详情失败：{e}"}


    def 点击客户到店(self):
        self.客户到店.click()
        self.等待页面稳定()

    def 点击保存修改(self):
        self.保存修改.click()
        self.等待页面稳定()

    def 点击取消预约(self):
        self.取消预约.click()
        self.等待页面稳定()

    def 选择预约取消原因(self, reason_text: str= '顾客临时取消'):
        """选择预约取消原因"""
        # 先写死它，后续再考虑map获取
        if reason_text == '顾客临时取消':
            reason_item = self.取消原因_临时取消
        else:
            reason_item = self.取消原因_临时取消
        reason_item.click()
        self.page.wait_for_timeout(200)
        # 检查该原因被选中了
        cancel_reason_class = reason_item.get_attribute("class")
        if cancel_reason_class is not None and "main-color" in cancel_reason_class.split():
            return True
        else:
            return False

    def 点击确认取消预约(self):
        self.确认取消预约.click()
        self.等待页面稳定()
