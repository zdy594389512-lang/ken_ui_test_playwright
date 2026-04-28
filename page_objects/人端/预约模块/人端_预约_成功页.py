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
    """人端_预约_成功页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 成功提示元素
        self.成功图标 = page.locator(".mz-icon-success")
        self.成功提示文本 = page.get_by_text("预约成功", exact=True)
        self.预约详情按钮 = page.get_by_text("预约详情", exact=True)
        self.返回首页按钮 = page.get_by_text("返回首页", exact=True)

    def 验证预约成功(self) -> Dict:
        """验证预约成功"""
        try:
            # 增加等待时间，并尝试多种验证方式
            self.page.wait_for_timeout(3000)
            
            # 尝试验证成功文本
            try:
                self.成功提示文本.wait_for(state="visible", timeout=15000)
                logger.info("预约成功")
                return {'success': True, 'message': "预约成功"}
            except:
                # 如果文本没找到，尝试检查 URL 变化或其他成功标志
                current_url = self.page.url
                if "success" in current_url or "result" in current_url:
                    logger.info(f"预约成功（通过 URL 验证）: {current_url}")
                    return {'success': True, 'message': "预约成功"}
                
                # 尝试查找成功图标
                try:
                    self.成功图标.wait_for(state="visible", timeout=5000)
                    logger.info("预约成功（通过图标验证）")
                    return {'success': True, 'message': "预约成功"}
                except:
                    pass
                
                raise Exception("未找到预约成功标志")
        except Exception as e:
            return {'success': False, 'message': f"预约成功页面未出现: {str(e)}"}

    def 点击预约详情(self):
        """点击预约详情按钮"""
        self.预约详情按钮.click()
        self.等待页面稳定()

    def 点击返回首页(self):
        """点击返回首页按钮"""
        self.返回首页按钮.click()
        self.等待页面稳定()
