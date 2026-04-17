# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 人端_客户详情页.py
@time: 2026-03-12
"""
from driver.base_page import BasePage


class 人端客户详情页(BasePage):
    """人端客户详情页面"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 顶部区域
        self.返回按钮 = page.locator("div .back-button").first
        self.页面标题 = page.get_by_text("客户详情", exact=True)
        self.联系历史Tab = page.get_by_text("联系历史", exact=True)

        # 客户基本信息
        self.客户姓名 = page.locator("div .customer-name").locator("span").nth(0)
        self.会员等级 = page.locator("div .customer-name").locator("span").nth(1)
        self.收藏按钮 = page.locator("img[alt='收藏']")
        self.客户状态 = page.get_by_text("有效客户", exact=True)

        # 快捷操作按钮
        self.预约按钮 = page.locator(".customer-operation").get_by_text("预约", exact=True)
        self.收银按钮 = page.locator(".customer-operation").get_by_text("收银", exact=True)
        self.开卡按钮 = page.locator(".customer-operation").get_by_text("开卡", exact=True)
        self.消耗按钮 = page.locator(".customer-operation").get_by_text("消耗", exact=True)
        self.退换按钮 = page.locator(".customer-operation").get_by_text("退换", exact=True)
        self.退款按钮 = page.locator(".customer-operation").get_by_text("退款", exact=True)
        self.跟进按钮 = page.locator(".customer-operation").get_by_text("跟进", exact=True)
        self.核销按钮 = page.locator(".customer-operation").get_by_text("核销", exact=True)

        # 客户资产
        self.客户资产标题 = page.locator("#asset").get_by_text("客户资产")
        self.余额 = page.get_by_text("余额", exact=True)
        self.积分 = page.get_by_text("积分", exact=True)
        self.优惠券 = page.get_by_text("优惠券", exact=True)
        self.卡项 = page.get_by_text("卡项", exact=True)

        # 底部操作
        self.电话按钮 = page.get_by_text("电话", exact=True)
        self.短信按钮 = page.get_by_text("短信", exact=True)

    def 验证在客户详情页(self) -> bool:
        """验证当前在客户详情页面"""
        try:
            # 增加显式等待，确保元素加载完成
            self.页面标题.wait_for(state="visible", timeout=5000)
            self.客户资产标题.wait_for(state="visible", timeout=5000)
            return True
        except:
            return False

    def 获取客户姓名(self) -> str:
        """获取客户姓名"""
        try:
            # 客户姓名在页面标题下方的第一个StaticText
            return self.客户姓名.inner_text()
        except:
            return ""

    def 点击返回(self):
        """点击返回按钮"""
        self.返回按钮.click()
        self.等待页面稳定()

    def 点击客户姓名进入编辑(self):
        """点击客户姓名进入编辑页"""
        # 客户姓名可点击进入编辑
        self.客户姓名.click()
        self.等待页面稳定()

    def 点击收藏(self):
        """点击收藏按钮"""
        self.收藏按钮.click()
        self.等待页面稳定()

    def 获取会员等级(self) -> str:
        """获取会员等级"""
        try:
            return self.会员等级.inner_text()
        except:
            return ""

    def 获取客户资产信息(self) -> dict:
        """获取客户资产信息"""
        asset_info = {}
        try:
            # 余额
            balance_element = self.page.get_by_text("余额").locator("..")
            asset_info['余额'] = balance_element.inner_text()

            # 积分
            points_element = self.page.get_by_text("积分").locator("..")
            asset_info['积分'] = points_element.inner_text()

            # 优惠券
            coupon_element = self.page.get_by_text("优惠券").locator("..")
            asset_info['优惠券'] = coupon_element.inner_text()

            # 卡项
            card_element = self.page.get_by_text("卡项").locator("..")
            asset_info['卡项'] = card_element.inner_text()
        except:
            pass
        return asset_info
