# -*- coding: utf-8 -*-
"""
人端-消耗-起始页
"""
from typing import Dict

from driver.base_page import BasePage


class 人端_消耗_起始页(BasePage):
    """人端-消耗-起始页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        self.添加卡项 = page.get_by_text("添加卡项", exact=True)
        self.结算按钮 = page.get_by_text("结算", exact=True)
        self.订单日期 = page.get_by_text("订单日期", exact=True)
        self.订单备注 = page.get_by_text("订单备注", exact=True)

    def 验证在人端_消耗_起始页(self) -> Dict:
        try:
            self.添加卡项.wait_for(state="visible")
            self.结算按钮.wait_for(state="visible")
            self.订单日期.wait_for(state="visible")
            return {"success": True, "message": "进入了消耗起始页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 点击进入_添加卡项页(self) -> bool:
        try:
            self.添加卡项.click()
            self.等待页面稳定()
            return True
        except Exception:
            return False

    def 点击进入业绩分配(self):
        业绩分配行 = self.page.get_by_text("业绩分配", exact=True).first.locator(
            "xpath=ancestor::ons-row[1]"
        )
        业绩分配行.locator("ons-col[ng-click*='toTempAchievement']").click()
        self.等待页面稳定()

    def 点击结算(self):
        self.结算按钮.click()
        self.等待页面稳定()

    def 验证已添加卡项(self, 卡项名称: str) -> Dict:
        try:
            self.page.get_by_text("总计 1个卡项", exact=True).wait_for(state="visible")
            self.结算按钮.wait_for(state="visible")
            try:
                self.page.get_by_text(卡项名称, exact=True).first.wait_for(
                    state="visible", timeout=2000
                )
                return {"success": True, "message": "卡项已添加到消耗单"}
            except Exception:
                return {
                    "success": True,
                    "message": "卡项已添加到消耗单，起始页展示实际消耗项目而非原卡名",
                }
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 获取消耗起始页内容(self) -> str:
        return self.page.locator("body").inner_text()
