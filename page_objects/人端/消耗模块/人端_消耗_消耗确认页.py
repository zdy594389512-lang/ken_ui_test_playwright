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
        self.补写签名轨迹()

    def 点击签名确认(self):
        for 第几次 in range(2):
            self.page.locator("button.main-bg.c0[ng-click='confirm()']").click()
            self.等待页面稳定()
            self.page.wait_for_timeout(1000)
            if not self._签名内容为空提示已可见():
                return
            self._关闭当前提示()
            if 第几次 == 0:
                self.补写签名轨迹(必须成功=True)
                continue
            raise AssertionError("签名确认失败：签名内容仍为空")

    def 验证进入签名确认页(self) -> Dict:
        try:
            self.page.get_by_text("上传签名", exact=True).first.wait_for(state="visible")
            self.page.locator("button.main-bg.c0[ng-click='confirm()']").wait_for(state="visible")
            return {"success": True, "message": "进入了签名确认页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 补写签名轨迹(self, 必须成功: bool = False) -> bool:
        try:
            签名画布 = self.page.locator("canvas").first
            签名画布.wait_for(state="visible", timeout=3000)
            画布范围 = 签名画布.bounding_box()
            if not 画布范围:
                raise AssertionError("未获取到签名画布范围")

            起点_x = 画布范围["x"] + 画布范围["width"] * 0.35
            起点_y = 画布范围["y"] + 画布范围["height"] * 0.45
            中点_x = 画布范围["x"] + 画布范围["width"] * 0.55
            中点_y = 画布范围["y"] + 画布范围["height"] * 0.55
            终点_x = 画布范围["x"] + 画布范围["width"] * 0.72
            终点_y = 画布范围["y"] + 画布范围["height"] * 0.42

            self.page.mouse.move(起点_x, 起点_y)
            self.page.mouse.down()
            self.page.mouse.move(中点_x, 中点_y, steps=8)
            self.page.mouse.move(终点_x, 终点_y, steps=8)
            self.page.mouse.up()
            self.page.wait_for_timeout(300)
            return True
        except Exception as e:
            if 必须成功:
                raise AssertionError(f"补写签名轨迹失败：{str(e)}") from e
            return False

    def _签名内容为空提示已可见(self) -> bool:
        try:
            return self.page.get_by_text("签名内容不能为空", exact=True).first.is_visible()
        except Exception:
            return False

    def _关闭当前提示(self):
        close_candidates = [
            self.page.locator("ons-alert-dialog:visible").first.get_by_text("关闭", exact=True),
            self.page.locator("ons-dialog:visible").first.get_by_text("关闭", exact=True),
            self.page.get_by_text("关闭", exact=True),
        ]
        for candidate in close_candidates:
            try:
                if candidate.count() > 0 and candidate.first.is_visible():
                    candidate.first.click()
                    self.page.locator("ons-alert-dialog:visible").first.wait_for(
                        state="hidden", timeout=5000
                    )
                    self.page.locator(".alert-dialog-mask:visible").first.wait_for(
                        state="hidden", timeout=5000
                    )
                    return
            except Exception:
                pass
        raise AssertionError("当前提示出现后，未找到关闭入口")
