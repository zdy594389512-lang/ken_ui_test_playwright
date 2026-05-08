# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约_成功页.py
@time: 2026-04-17 14:10
"""
from typing import Dict

from config import logger
from driver.base_page import BasePage


class 人端_预约_成功页(BasePage):
    """人端_预约_成功页 ，其实就是 客户详情页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        self.成功提示文本 = page.get_by_text("预约成功", exact=True)
        self.成功提示框_关闭按钮 = self.成功提示文本.locator("..").get_by_text("关闭", exact=True)

        self.返回客户宝按钮 = page.locator("div .back-button").first

    def 验证预约成功(self) -> Dict:
        """验证预约成功"""
        try:

            # 尝试验证成功文本
            try:
                self.成功提示文本.wait_for(state="visible", timeout=15000)
                logger.info("预约成功")
                # 点击关闭按钮
                self.成功提示框_关闭按钮.click()
                self.等待页面稳定()
                # 点击返回 - > 客户宝
                self.在客户详情页_点击返回按钮()
                self.等待页面稳定()
                return {'success': True, 'message': "预约成功"}
            except:
                raise Exception("未找到预约成功标志")
        except Exception as e:
            return {'success': False, 'message': f"预约成功页面未出现: {str(e)}"}



    def 在客户详情页_点击返回按钮(self):
        """在客户详情页_点击返回按钮"""
        self.返回客户宝按钮.click()

