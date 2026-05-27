# -*- coding: utf-8 -*-
"""
人端-消耗-卡项选择页
"""
from typing import Dict

from driver.base_page import BasePage


class 人端_消耗_卡项选择页(BasePage):
    """人端-消耗-卡项选择页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.顶部标题 = page.get_by_text("选择开单内容", exact=True)
        self.已选卡项数目 = page.locator("#select-num")
        self.确定按钮 = page.locator("ons-button").filter(has_text="确定")

    def 验证在人端_消耗_卡项选择页(self) -> Dict:
        try:
            self.顶部标题.wait_for(state="visible")
            self._可见搜索框().wait_for(state="visible")
            return {"success": True, "message": "进入了消耗卡项选择页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def _可见搜索框(self):
        for searchbox in self.page.get_by_role("searchbox").all():
            try:
                if searchbox.is_visible():
                    return searchbox
            except Exception:
                pass
        return self.page.get_by_role("searchbox").first

    def 搜索卡项(self, 卡项名称: str):
        搜索框 = self._可见搜索框()
        搜索框.click()
        搜索框.fill(卡项名称, force=True)
        self.等待页面稳定()
        self.page.get_by_text(卡项名称, exact=True).first.wait_for(state="visible", timeout=10000)

    def 在待选卡项列表中_获取目标卡项条数(self, 卡项名称: str) -> int:
        try:
            self._目标卡项(卡项名称).wait_for(state="visible", timeout=10000)
            return 1
        except Exception:
            return 0

    def 在待选卡项列表中_添加目标卡项(self, 卡项名称: str):
        目标卡项 = self._目标卡项(卡项名称)
        目标卡项.wait_for(state="visible", timeout=10000)
        目标卡项.locator("ons-col[ng-click*='selectOrderAsset']").first.click()
        self.等待页面稳定()
        self._等待已选卡项数目大于0()
        self.page.wait_for_timeout(300)

    def _目标卡项(self, 卡项名称: str):
        return self.page.get_by_text(卡项名称, exact=True).first.locator(
            "xpath=ancestor::*[contains(@class, 'jz-card')][1]"
        )

    def 获取已选卡项数目(self) -> str:
        return self.已选卡项数目.inner_text()

    def _等待已选卡项数目大于0(self, timeout_ms: int = 3000):
        retry_count = max(1, timeout_ms // 100)
        for _ in range(retry_count):
            try:
                selected_num = int((self.已选卡项数目.inner_text() or "0").strip())
                if selected_num > 0:
                    return
            except Exception:
                pass
            self.page.wait_for_timeout(100)

    def 点击确定按钮(self):
        self.确定按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(300)
