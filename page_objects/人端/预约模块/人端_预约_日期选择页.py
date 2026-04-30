# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约_日期选择页.py
@time: 2026-04-17 14:00
"""
from typing import Dict

from config import logger
from driver.base_page import BasePage


class 人端_预约_日期选择页(BasePage):
    """人端_预约_日期选择页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 日期选择器元素 - 使用更通用的定位方式
        self.日期选择弹窗 = page.locator("dialog")
        self.确定按钮 = page.get_by_role("button", name="确定")
        self.取消按钮 = page.get_by_role("button", name="取消")

    def 选择日期(self, year: str, month: str, day: str):
        """选择日期
        :param year: 年，如 '2026'
        :param month: 月，如 '04'
        :param day: 日，如 '17'
        """
        try:
            # 等待弹窗出现
            self.日期选择弹窗.wait_for(state="visible", timeout=5000)
            
            # 使用 JavaScript 直接设置日期选择器的值
            # 或者通过点击 listbox 中的选项
            
            # 选择年 - 通过 locator 定位到具体的 listbox 然后选择文本
            年_listbox = self.page.locator("listbox").nth(0)
            年_listbox.locator(f"text={year}").click()
            self.page.wait_for_timeout(300)

            # 选择月
            月_listbox = self.page.locator("listbox").nth(1)
            月_listbox.locator(f"text={month}").click()
            self.page.wait_for_timeout(300)

            # 选择日
            日_listbox = self.page.locator("listbox").nth(2)
            日_listbox.locator(f"text={day}").click()
            self.page.wait_for_timeout(300)

            # 点击确定
            self.确定按钮.click()
            self.等待页面稳定()
            logger.info(f"成功选择日期: {year}-{month}-{day}")
            return True
        except Exception as e:
            logger.error(f"选择日期失败: {e}")
            return False

    def 点击确定(self):
        """点击确定按钮"""
        self.确定按钮.click()
        self.等待页面稳定()

    def 点击取消(self):
        """点击取消按钮"""
        self.取消按钮.click()
        self.等待页面稳定()
