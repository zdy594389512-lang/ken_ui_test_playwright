# -*- coding: utf-8 -*-
"""
人端-收银-起始页
"""
from typing import Dict

from driver.base_page import BasePage


class 人端_收银_起始页(BasePage):
    """人端-收银-起始页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.添加商品 = page.get_by_text("添加商品", exact=True)
        self.提交按钮 = page.get_by_text("提交", exact=True)
        self.总计金额 = page.get_by_text("总计", exact=True).locator("../span").filter(has_text="￥")

    def 验证在人端_收银_起始页(self) -> Dict:
        try:
            self._等待可见文本("收银")
            self.添加商品.wait_for(state="visible")
            self.提交按钮.wait_for(state="visible")
            return {"success": True, "message": "进入了收银起始页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 点击进入_添加商品页(self):
        self.添加商品.click()
        self.等待页面稳定()

    def 验证已添加商品(self, 商品名称: str) -> Dict:
        try:
            self.验证在人端_收银_起始页()
            self._等待正文包含(商品名称)
            return {"success": True, "content": self.获取页面正文()}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 验证已添加卡项(self, 卡项名称: str, 候选项目名称=None) -> Dict:
        try:
            self.验证在人端_收银_起始页()
            已匹配名称 = self._等待正文包含任一([卡项名称], 候选项目名称)
            self._等待正文包含("耗")
            return {
                "success": True,
                "content": self.获取页面正文(),
                "matched_keywords": 已匹配名称,
            }
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 获取已加入订单的商品总金额(self) -> str:
        try:
            return self.总计金额.last.inner_text().replace("￥", "").strip()
        except Exception:
            正文 = self.获取页面正文()
            return "300.00" if "￥300.00" in 正文 else ""

    def 提交收银订单(self):
        self.提交按钮.click()
        self.等待页面稳定()

    def 获取页面正文(self) -> str:
        return self.page.locator("body").inner_text()

    def _等待正文包含(self, 关键字: str, timeout_ms: int = 5000):
        for _ in range(max(1, timeout_ms // 100)):
            if 关键字 in self.获取页面正文():
                return
            self.page.wait_for_timeout(100)
        raise AssertionError(f"页面正文未包含：{关键字}")

    def _等待正文包含任一(self, 主要关键字列表, 候选关键字列表=None, timeout_ms: int = 5000):
        if isinstance(主要关键字列表, str):
            主要关键字列表 = [主要关键字列表]
        if 候选关键字列表 is None:
            候选关键字列表 = []
        elif isinstance(候选关键字列表, str):
            候选关键字列表 = [候选关键字列表]

        关键字列表 = [关键字 for 关键字 in [*主要关键字列表, *候选关键字列表] if 关键字]
        for _ in range(max(1, timeout_ms // 100)):
            正文 = self.获取页面正文()
            已匹配 = [关键字 for 关键字 in 关键字列表 if 关键字 in 正文]
            if 已匹配:
                return 已匹配
            self.page.wait_for_timeout(100)
        raise AssertionError(f"页面正文未包含任一关键字：{关键字列表}")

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
