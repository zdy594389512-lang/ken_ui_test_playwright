# -*- coding: utf-8 -*-
"""
人端-消耗-消耗确认页
"""
from pathlib import Path
from typing import Dict

from driver.base_page import BasePage


class 人端_消耗_消耗确认页(BasePage):
    """人端-消耗-消耗确认页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.页面标题 = page.get_by_text("消耗确认", exact=True).first
        self.密码确认Tab = page.get_by_text("密码确认", exact=True)
        self.交易密码输入框 = page.get_by_placeholder("请输入交易密码")
        self.确认按钮 = page.locator("ons-button[ng-click='confirm()']")

    def 验证在人端_消耗_消耗确认页(self) -> Dict:
        try:
            self.密码确认Tab.wait_for(state="visible")
            self.交易密码输入框.wait_for(state="visible")
            return {"success": True, "message": "进入了消耗确认页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 选择密码确认(self):
        self.密码确认Tab.click()
        self.等待页面稳定()

    def 输入交易密码(self, password: str):
        self.交易密码输入框.fill(password)

    def 点击确认(self):
        self.确认按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 上传签名图片(self, 签名图片路径: str):
        签名图片 = Path(签名图片路径)
        if not 签名图片.exists():
            raise FileNotFoundError(f"签名图片不存在：{签名图片}")

        上传框 = self.page.locator("input[type='file'][accept='image/jpeg,image/png']").first
        上传框.set_input_files(str(签名图片))
        self.page.wait_for_timeout(2000)

    def 点击签名确认(self):
        self.page.locator("button.main-bg.c0[ng-click='confirm()']").click()
        self.等待页面稳定()
        self.page.wait_for_timeout(1000)

    def 验证进入签名确认页(self) -> Dict:
        try:
            self.page.get_by_text("上传签名", exact=True).first.wait_for(state="visible")
            self.page.locator("button.main-bg.c0[ng-click='confirm()']").wait_for(state="visible")
            return {"success": True, "message": "进入了签名确认页"}
        except Exception as e:
            return {"success": False, "message": str(e)}
