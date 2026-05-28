# -*- coding: utf-8 -*-
"""
人端-收银-订单详情页
"""
import re
from typing import Dict

from driver.base_page import BasePage


class 人端_收银_订单详情页(BasePage):
    """人端-收银-订单详情页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.详情页_标题 = page.get_by_text("订单详情", exact=True)
        self.消耗确认按钮 = page.locator("ons-button").filter(has_text="消耗确认")
        self.订单状态行 = page.locator(".jz-padding.jz-white-bg.jz-flex-between-center")
        self.客户信息区域 = page.locator(".customer-card.jz-flex-middle")

    def 验证在人端_收银_订单详情页(self) -> Dict:
        try:
            self.详情页_标题.wait_for(state="visible")
            self.page.get_by_text("收银单", exact=True).wait_for(state="visible")
            return {"success": True, "message": "进入了收银订单详情页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 获取订单详情内容(self) -> str:
        return self.page.locator("body").inner_text()

    def 获取客户信息(self) -> str:
        return self.客户信息区域.inner_text()

    def 获取订单状态行信息(self) -> str:
        return self.订单状态行.inner_text()

    def 验证订单已完成且可撤销(self) -> Dict:
        内容 = self.获取订单详情内容()
        包含独立撤销按钮 = re.search(r"(^|\n)撤销($|\n)", 内容) is not None
        return {
            "success": "已完成" in 内容 and "收银单" in 内容 and 包含独立撤销按钮 and "撤销重录" in 内容,
            "content": 内容,
            "status_text": self.获取订单状态行信息(),
        }

    def 点击消耗确认(self):
        self.等待弹窗遮罩消失()
        self.消耗确认按钮.first.wait_for(state="visible", timeout=10000)
        self.消耗确认按钮.first.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 验证消耗已签名确认(self) -> Dict:
        内容 = self.获取订单详情内容()
        状态行内容 = self.获取订单状态行信息()
        return {
            "success": (
                "已完成" in 状态行内容
                and "收银单" in 内容
                and "密码确认" in 内容
                and "客户签名" in 内容
                and not self._存在可见消耗确认按钮()
            ),
            "content": 内容,
            "status_text": 状态行内容,
        }

    def _存在可见消耗确认按钮(self) -> bool:
        for 按钮 in self.消耗确认按钮.all():
            try:
                if 按钮.is_visible():
                    return True
            except Exception:
                pass
        return False

    def 等待弹窗遮罩消失(self, timeout_ms: int = 5000):
        self.page.locator("ons-alert-dialog:visible").first.wait_for(
            state="hidden", timeout=timeout_ms
        )
        self.page.locator(".alert-dialog-mask:visible").first.wait_for(
            state="hidden", timeout=timeout_ms
        )
