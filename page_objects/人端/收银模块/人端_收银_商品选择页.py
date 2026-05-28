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
        self._目标商品(商品名称).wait_for(state="visible", timeout=10000)

    def 切换到卡项页签(self):
        self._点击可见文本("卡项")
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 搜索卡项(self, 卡项名称: str):
        self.商品搜索框.first.click()
        self.商品搜索框.first.clear()
        self.商品搜索框.first.fill(卡项名称)
        self.等待页面稳定()
        self._等待加载圆圈消失()
        self._目标卡项(卡项名称).wait_for(state="visible", timeout=10000)

    def 在搜索结果中_获取待选商品的条数(self) -> int:
        return self.page.locator("div.jz-card.jz-line-height-normal.ng-scope").count()

    def 在待选商品列表中_获取目标商品条数(self, 商品名称: str) -> int:
        try:
            self._目标商品(商品名称).wait_for(state="visible", timeout=10000)
            return 1
        except Exception:
            return 0

    def 在待选商品列表中_获取目标商品的类型(self, 商品名称: str) -> str:
        return self._目标商品(商品名称).locator("ons-col div span").nth(0).inner_text().strip()

    def 在待选商品列表中_获取目标商品的价格(self, 商品名称: str) -> str:
        商品价格 = self._目标商品(商品名称).locator("ons-col").filter(has_text="￥")
        return 商品价格.inner_text().replace("￥", "").strip()

    def 在待选商品列表中_添加目标商品(self, 商品名称: str):
        self._目标商品(商品名称).locator(".mz-icon.icon-add").click()
        self.等待页面稳定()
        self.商品折扣选择处理()
        self.page.wait_for_timeout(500)

    def 在待选卡项列表中_获取目标卡项条数(self, 卡项名称: str) -> int:
        return len(self._等待可见目标卡项列表(卡项名称))

    def 在待选卡项列表中_添加目标卡项(self, 卡项名称: str):
        最后错误 = ""
        for _ in range(30):
            try:
                if self._获取已选数量值() > 0:
                    return

                self._等待加载圆圈消失(timeout_ms=2000)
                目标卡项 = self._第一个可见目标卡项(卡项名称)
                if 目标卡项 is None:
                    self.page.wait_for_timeout(200)
                    continue

                目标卡项.locator("ons-col[ng-click*='selectOrderAsset']").first.click(timeout=3000)
                self._等待加载圆圈消失(timeout_ms=5000)
                self._等待已选数量大于0(timeout_ms=3000)
                self.page.wait_for_timeout(300)
                return
            except Exception as e:
                最后错误 = str(e)
                self.page.wait_for_timeout(200)
        raise AssertionError(f"选择卡项后，已选数量未大于 0，最后错误：{最后错误}")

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
        return self._可见已选数量元素().inner_text()

    def 获取已选数量(self) -> str:
        return self._可见已选数量元素().inner_text()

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

    def _点击可见文本(self, 文本: str):
        for 元素 in self.page.get_by_text(文本, exact=True).all():
            try:
                if 元素.is_visible():
                    元素.click()
                    return
            except Exception:
                pass
        raise AssertionError(f"未找到可点击的可见文本：{文本}")

    def _目标商品(self, 商品名称: str):
        return self.page.get_by_text(商品名称, exact=True).first.locator(
            "xpath=ancestor::*[contains(@class, 'jz-card')][1]"
        )

    def _目标卡项(self, 卡项名称: str):
        return self.page.get_by_text(卡项名称, exact=True).first.locator(
            "xpath=ancestor::*[contains(@class, 'jz-card')][1]"
        )

    def _可见目标卡项列表(self, 卡项名称: str):
        可见卡项 = []
        for 标题 in self.page.get_by_text(卡项名称, exact=True).all():
            try:
                卡片 = 标题.locator("xpath=ancestor::*[contains(@class, 'jz-card')][1]")
                if 卡片.is_visible():
                    可见卡项.append(卡片)
            except Exception:
                pass
        return 可见卡项

    def _第一个可见目标卡项(self, 卡项名称: str):
        for 标题 in self.page.get_by_text(卡项名称, exact=True).all():
            try:
                卡片 = 标题.locator("xpath=ancestor::*[contains(@class, 'jz-card')][1]")
                if 卡片.is_visible():
                    return 卡片
            except Exception:
                pass
        return None

    def _等待可见目标卡项列表(self, 卡项名称: str, timeout_ms: int = 10000):
        for _ in range(max(1, timeout_ms // 100)):
            可见卡项 = self._可见目标卡项列表(卡项名称)
            if 可见卡项:
                return 可见卡项
            self._等待加载圆圈消失(timeout_ms=500)
            self.page.wait_for_timeout(100)
        raise AssertionError(f"未找到可见卡项：{卡项名称}")

    def _可见已选数量元素(self):
        for 元素 in self.已选产品数目.all():
            try:
                if 元素.is_visible():
                    return 元素
            except Exception:
                pass
        return self.已选产品数目.last

    def _获取已选数量值(self) -> int:
        return int((self._可见已选数量元素().inner_text() or "0").strip())

    def _等待已选数量大于0(self, timeout_ms: int = 3000):
        for _ in range(max(1, timeout_ms // 100)):
            try:
                if self._获取已选数量值() > 0:
                    return
            except Exception:
                pass
            self.page.wait_for_timeout(100)
        raise AssertionError("选择卡项后，已选数量未大于 0")

    def _等待加载圆圈消失(self, timeout_ms: int = 10000):
        for _ in range(max(1, timeout_ms // 100)):
            有可见加载 = False
            for 元素 in self.page.locator(".circular").all():
                try:
                    if 元素.is_visible():
                        有可见加载 = True
                        break
                except Exception:
                    pass
            if not 有可见加载:
                return
            self.page.wait_for_timeout(100)
        raise AssertionError("等待加载圆圈消失超时")
