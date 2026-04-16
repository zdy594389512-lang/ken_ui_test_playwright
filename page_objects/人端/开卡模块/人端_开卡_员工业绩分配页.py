# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_开卡_员工业绩分配页.py
@time: 2026-04-15 17:27
"""
import re

from config import logger
from driver.base_page import BasePage


class 人端_开卡_员工业绩分配页(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.业绩分配_标题 = page.get_by_text("员工业绩", exact=True)
        self.添加员工_按钮 = page.locator("ons-list[ng-click='showAchievementEmployeeDialog()']")
        self.快速添加跟进人员_按钮 = page.locator("ons-list[ng-click='addFollowerList(false)']")
        self.快速添加预约人员_按钮 = page.locator("ons-list[ng-click='autoAddAppointmentEmpList()']")

        self.选择员工批量分配_选项按钮 = page.get_by_text("将当前选择员工批量分配到项目中", exact=True).locator("../i")
        self.确认分配按钮 = page.get_by_text("将当前选择员工批量分配到项目中", exact=True).locator("../..").locator("ons-button[ng-click='save()']")


    def 验证在人端_开卡_员工业绩分配页(self):
        """
        验证是否在人端_开卡_员工业绩分配页
        """
        try:
            self.业绩分配_标题.wait_for(state="visible")
            self.添加员工_按钮.wait_for(state="visible")
            self.快速添加跟进人员_按钮.wait_for(state="visible")
            self.快速添加预约人员_按钮.wait_for(state="visible")
            self.选择员工批量分配_选项按钮.wait_for(state="visible")

            业绩分配_标题 = self.业绩分配_标题.inner_text()
            exp_title = '员工业绩'
            assert 业绩分配_标题 == exp_title, f"页面的标题不是:【{exp_title}】，而是【{业绩分配_标题}】"
            logger.info("成功进入了:人端_开卡_员工业绩分配页")
            return {'success': True, 'message': "进入了开卡_员工业绩分配页"}
        except Exception as e:
            return {'success': False, 'message': str(e)}

    def 点击快速添加跟进人员(self):
        """
        点击快速添加跟进人员
        """
        self.快速添加跟进人员_按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(100)

    def 勾选已选员工批量分配并确认分配(self):
        """
        勾选已选的员工批量分配并确认分配
        """
        if 'icon-yuangou' not in self.选择员工批量分配_选项按钮.get_attribute('class'):
            self.选择员工批量分配_选项按钮.click()
        self.page.wait_for_timeout(100)
        self.确认分配按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(100)


