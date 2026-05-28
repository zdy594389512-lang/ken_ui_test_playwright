# -*- coding: utf-8 -*-
"""
人端-收银-结算页
"""
from typing import Dict

from driver.base_page import BasePage


class 人端_收银_结算页(BasePage):
    """人端-收银-结算页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.结算页标题 = page.get_by_text("收银结算", exact=True)
        self.整单支付按钮 = page.get_by_text("整单支付", exact=True)
        self.确认收银按钮 = page.get_by_text("确认收银", exact=True)
        self.支付选择区域_确认支付_按钮 = page.locator("#paymentsDialogRef").get_by_text("确认", exact=True)

    def 验证在人端_收银_结算页(self) -> Dict:
        try:
            self.结算页标题.wait_for(state="visible")
            self.整单支付按钮.wait_for(state="visible")
            self.确认收银按钮.wait_for(state="visible")
            return {"success": True, "message": "进入了收银结算页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 整单支付(self, 支付方式: str = "微信"):
        self.整单支付按钮.click()
        self.等待页面稳定()
        self.选择支付方式并点击确认(支付方式)

    def 验证疗程卡支付已生效(self) -> Dict:
        try:
            内容 = self.获取页面正文()
            for 关键字 in ["疗程卡支付", "应付总额", "￥0.00"]:
                if 关键字 not in 内容:
                    raise AssertionError(f"收银结算页未包含：{关键字}")
            return {"success": True, "content": 内容}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 选择支付方式并点击确认(self, 支付方式: str):
        支付区域 = self.page.get_by_text("添加支付", exact=True).locator("../../..")
        支付方式_map = {
            "现金": 支付区域.locator("ons-row").filter(has_text="现金支付").locator("input"),
            "支付宝": 支付区域.locator("ons-row").filter(has_text="支付宝支付").locator("input"),
            "微信": 支付区域.locator("ons-row").filter(has_text="微信支付").locator("input"),
            "pos": 支付区域.locator("ons-row").filter(has_text="POS刷卡").locator("input"),
            "充值余额": 支付区域.locator("ons-row").filter(has_text="充值余额支付").locator("input"),
            "赠送余额": 支付区域.locator("ons-row").filter(has_text="赠送余额支付").locator("input"),
        }
        if 支付方式 not in 支付方式_map:
            raise AssertionError(f"不支持的支付方式：{支付方式}")
        支付方式_map[支付方式].click()
        self.支付选择区域_确认支付_按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 点击进入业绩分配(self):
        self.page.get_by_text("业绩分配", exact=True).locator("../..").locator(
            "ons-col[ng-click='toTempAchievement(curItem)']"
        ).last.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 确认收银并提交(self):
        self.确认收银按钮.last.click()
        self.等待提交成功并进入订单详情()

    def 等待提交成功并进入订单详情(self, timeout_ms: int = 30000):
        for _ in range(max(1, timeout_ms // 200)):
            if self._订单详情页已可见():
                self._等待提交成功弹窗消失()
                return
            if self._提交成功提示已可见():
                self._关闭提交成功提示()
                if self._订单详情页已可见():
                    self._等待提交成功弹窗消失()
                    return
            self.page.wait_for_timeout(200)
        raise AssertionError("确认收银后未进入订单详情页")

    def 获取页面正文(self) -> str:
        return self.page.locator("body").inner_text()

    def _订单详情页已可见(self) -> bool:
        try:
            return self.page.get_by_text("订单详情", exact=True).first.is_visible()
        except Exception:
            return False

    def _提交成功提示已可见(self) -> bool:
        for 提示 in self.page.get_by_text("提交成功", exact=True).all():
            try:
                if 提示.is_visible():
                    return True
            except Exception:
                pass
        return False

    def _关闭提交成功提示(self):
        close_candidates = [
            self.page.locator("ons-alert-dialog:visible").filter(has_text="提交成功").first.get_by_text("关闭", exact=True),
            self.page.locator("ons-dialog:visible").filter(has_text="提交成功").first.get_by_text("关闭", exact=True),
            self.page.get_by_text("关闭", exact=True),
        ]
        for candidate in close_candidates:
            try:
                if candidate.count() > 0 and candidate.first.is_visible():
                    candidate.first.click()
                    self._等待提交成功弹窗消失()
                    return
            except Exception:
                pass

    def _等待提交成功弹窗消失(self, timeout_ms: int = 5000):
        self.page.locator("ons-alert-dialog:visible").filter(
            has_text="提交成功"
        ).first.wait_for(state="hidden", timeout=timeout_ms)
        self.page.locator("ons-dialog:visible").filter(
            has_text="提交成功"
        ).first.wait_for(state="hidden", timeout=timeout_ms)
        self.page.locator(".alert-dialog-mask:visible").first.wait_for(
            state="hidden", timeout=timeout_ms
        )
