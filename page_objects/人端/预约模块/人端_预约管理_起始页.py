# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约管理_起始页.py
@time: 2026-05-06 14:56
"""
from config import logger
from driver.base_page import BasePage


class 人端_预约管理_起始页(BasePage):
    """人端预约管理起始页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        # 标题与tab
        self.预约管理起始页标题 = page.locator(".toolbar__title").filter(has_text="预约管理")
        self.时间表_tab = page.get_by_text("时间表")
        self.预约表_tab = page.get_by_text("预约表")
        self.房间表_tab = page.get_by_text("房间表")

        # 时间表区域
        self.时间表区域 = page.locator(".table_right")

        # 取消预约弹窗区域
        self.取消预约弹窗区域_内容 = page.get_by_text("取消成功",exact=True)
        self.取消预约弹窗区域_关闭按钮 = self.取消预约弹窗区域_内容.locator("..").get_by_text("关闭",exact=True)

    def 验证在预约管理起始页(self) -> bool:
        """验证当前在预约管理起始页"""
        self.等待页面稳定()
        try:
            self.预约管理起始页标题.wait_for(state="visible")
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

    def 选择已选项目的第一个预约单(self, product_name: str):
        """选择已选项目的第一个预约单"""
        try:
            appointment_item = self.时间表区域.get_by_text(product_name).nth(0).locator("..")
            appointment_item.wait_for(state="visible")

            # 预约单概览文字
            appointment_text = appointment_item.inner_text().strip()

            # 获取预约单的到店状态class 判断 预约状态
            appointment_status_class = appointment_item.get_attribute('class')
            status_map = {'jz-blue-bg': '已确认', 'jz-primary-bg': '已到店', 'jz-warning-bg': '已离店'}

            appointment_status = ""
            for k, v in status_map.items():
                if appointment_status_class is not None and k in appointment_status_class.split():
                    appointment_status = v
                    logger.info(f"选择的预约单状态: {v}")
                    break

            # 点击进入预约单详情页
            appointment_item.click()
            self.等待页面稳定()

            return {"message": f"已选择预约单: {appointment_text}，状态: {appointment_status}", "success": True}

        except Exception as e:
            return {"message": str(e), "success": False}

    def 点击关闭取消预约弹窗(self):
        """点击关闭取消预约弹窗"""
        self.取消预约弹窗区域_关闭按钮.click()
        self.等待页面稳定()
