# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_开卡_订单详情页.py
@time: 2026-04-16 09:55
"""
from driver.base_page import BasePage
from dto_and_enum.订单.order_dto import OrderInfo


class 人端_开卡_订单详情页(BasePage):

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        self.详情页_标题 = page.get_by_text("订单详情", exact=True)

        self.开单客户信息区域 = page.locator(".customer-card.jz-flex-middle")

        # 包含 已完成、撤销、撤销重录 等
        self.订单状态行 = page.locator(".jz-padding.jz-white-bg.jz-flex-between-center")

        self.开单内容区域 = page.get_by_text("开单内容", exact=True).locator("../..")
        self.订单信息区域 = page.get_by_text("订单信息", exact=True).locator("../..")

    def 验证在人端_开卡_订单详情页(self):
        """
        验证在人端_开卡_订单详情页
        """
        try:
            self.详情页_标题.wait_for(state="visible")
            self.订单状态行.wait_for(state="visible")
            return {"success": True}
        except Exception as e:
            return {"success": False, "message": str(e)}


    def 获取开单客户信息(self):
        return self.开单客户信息区域.inner_text()

    def 获取开单状态行信息(self):
        return self.订单状态行.inner_text()

    def 获取开单内容(self):
        card_content = self.开单内容区域.locator(":scope > ons-row > ons-row").filter(
            has=self.page.locator("img")).locator(
            "ons-col div.jz-flex-between-center")
        return card_content.inner_text()

    def 获取订单信息(self)->OrderInfo:
        order_info = OrderInfo()
        order_info.order_id = self.订单信息区域.locator("ons-row").nth(1).locator("ons-col.text-right span").inner_text()
        order_info.order_date = self.订单信息区域.locator("ons-row").nth(2).locator("ons-col.text-right span").inner_text()
        order_info.order_type = self.订单信息区域.locator("ons-row").nth(0).locator("ons-col.text-right span").inner_text()
        order_info.order_create_time = self.订单信息区域.locator("ons-row").nth(3).locator("ons-col.text-right span").inner_text()
        order_info.order_create_auth = self.订单信息区域.locator("ons-row").nth(4).locator("ons-col.text-right span").inner_text()
        order_info.order_belong_shop = self.订单信息区域.locator("ons-row").nth(5).locator("ons-col.text-right span").inner_text()
        return order_info
