# -*- coding: utf-8 -*-
"""
人端-收银-商品选择页
"""
from typing import Dict

from driver.base_page import BasePage


class 人端_收银_商品选择页(BasePage):
    """人端-收银-商品选择页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.顶部标题 = page.get_by_text("选择收银内容", exact=True)
        self.商品搜索框 = page.locator(".jz-default-bg.jz-padding").get_by_role("searchbox")
        self.商品页签 = page.get_by_text("商品", exact=True)
        self.卡项页签 = page.get_by_text("卡项", exact=True)
        self.确定按钮 = page.locator("ons-button:visible").filter(has_text="确定")
        self.已选产品数目 = page.locator("#select-num")
        self.折扣弹窗 = page.get_by_text("选择折扣", exact=True)

    def 验证在人端_收银_商品选择页(self) -> Dict:
        try:
            self.顶部标题.wait_for(state="visible")
            self.商品搜索框.wait_for(state="visible")
            self._等待可见文本("商品")
            self._等待可见文本("卡项")
            return {"success": True, "message": "进入了收银商品选择页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 搜索商品(self, 商品名称: str):
        self.商品搜索框.first.click()
        self.商品搜索框.first.clear()
        self.商品搜索框.first.fill(商品名称)
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 在搜索结果中_获取待选商品的条数(self) -> int:
        return self.page.locator("div.jz-card.jz-line-height-normal.ng-scope").count()

    def 在待选商品列表中_获取目标商品的类型(self, 商品名称: str) -> str:
        return self.page.get_by_text(商品名称, exact=True).first.locator("../..").locator("ons-col div span").nth(0).inner_text()

    def 在待选商品列表中_获取目标商品的价格(self, 商品名称: str) -> str:
        商品价格 = self.page.get_by_text(商品名称, exact=True).first.locator("../..").locator("ons-col").filter(has_text="￥")
        return 商品价格.inner_text().replace("￥", "").strip()

    def 在待选商品列表中_添加目标商品(self, 商品名称: str):
        self.page.get_by_text(商品名称, exact=True).first.locator("../..").locator(".mz-icon.icon-add").click()
        self.等待页面稳定()
        self.商品折扣选择处理()
        self.page.wait_for_timeout(500)

    def 判断折扣选择弹窗是否出现(self) -> bool:
        try:
            self.折扣弹窗.wait_for(state="visible", timeout=1000)
            return True
        except Exception:
            return False

    def 商品折扣选择处理(self):
        if self.判断折扣选择弹窗是否出现():
            self.page.locator("#rateDialogRef").get_by_text("确认", exact=True).click()
            self.page.locator("#rateDialogRef").wait_for(state="hidden", timeout=5000)

    def 获取已选商品的数目(self) -> str:
        return self.已选产品数目.inner_text()

    def 点击确定按钮(self):
        self.确定按钮.last.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def _等待可见文本(self, 文本: str, timeout_ms: int = 5000):
        for _ in range(max(1, timeout_ms // 100)):
            for 元素 in self.page.get_by_text(文本, exact=True).all():
                try:
                    if 元素.is_visible():
                        return
                except Exception:
                    pass
            self.page.wait_for_timeout(100)
        raise AssertionError(f"未看到可见文本：{文本}")
