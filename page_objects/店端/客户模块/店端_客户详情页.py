# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 店端_客户详情页.py
@time: 2026-03-09
"""

from driver.base_page import BasePage


class 店端客户详情页(BasePage):
    """店端客户详情页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 客户基本信息
        self.客户姓名 = page.locator(".customer-name, h1, .name").first
        self.客户姓名 = page.locator(".col .flex-column .flex-middle").nth(0).locator("span").nth(0)
        self.会员等级 = page.locator(".col .flex-column .flex-middle").nth(0).locator("span").nth(1)
        self.年龄 = page.locator(".col .flex-column .flex-middle").nth(0).locator("span").nth(3)
        self.手机号 = page.locator("text=1").first
        self.门店名称 = page.get_by_text("伊丽汇")
        self.客户头像 = page.locator(".col.flex-center")

        # Tab页签
        self.客户信息Tab = page.get_by_role("tab", name="客户信息")
        self.客户资产Tab = page.get_by_role("tab", name="客户资产")

        # 基础信息区域
        self.客户ID = page.get_by_text("客户ID").locator("..").locator("text=/\\d+/")
        self.公历生日 = page.get_by_text("公历生日").locator("..").locator("text=/\\d{4}-\\d{1,2}-\\d{1,2}/")
        self.来源渠道 = page.get_by_text("来源渠道").locator("..").locator("text").nth(1)
        self.跟进销售 = page.get_by_text("跟进销售").locator("..").locator("text").nth(1)
        self.跟进服务 = page.get_by_text("跟进服务").locator("..").locator("text").nth(1)

        # 操作按钮 - 店端没有编辑按钮，需要点击客户头像进入编辑页
        self.编辑按钮 = page.get_by_role("button", name="编辑")

    def 点击客户头像进入编辑页(self):
        """点击客户头像进入编辑客户页面
        店端特有：详情页没有编辑按钮，必须点击头像才能编辑
        """
        self.客户头像.click()
        self.等待页面稳定()
        # 等待编辑页面加载完成
        self.page.wait_for_selector('text=编辑客户', timeout=1000)

    def 验证在客户详情页(self) -> bool:
        """验证当前在客户详情页面
        支持两种URL模式：
        1. /customer/detail/xxx - 详情页
        2. /customer/save?customerId=xxx - 保存后的编辑页（也显示客户详情）
        """
        url = self.page.url
        # return "/customer/detail/" in url or ("/customer/save" in url and "customerId=" in url) # 不能在save页面判断
        return "/customer/detail/" in url

    def 获取客户姓名(self) -> str:
        """获取客户姓名
        兼容两种页面：
        1. /customer/detail/xxx - 详情页
        2. /customer/save?customerId=xxx - 保存后的编辑页
        """
        # 尝试多种方式获取客户姓名
        # 方式1：通过输入框获取（编辑页面）
        name_input = self.page.locator('input[placeholder="请输入客户姓名"], input[name="customerName"]').first
        if name_input.count() > 0 and name_input.is_visible():
            return name_input.input_value() or name_input.get_attribute("value") or ""

        # 方式2：通过标题获取（详情页面）
        try:
            return self.客户姓名.inner_text(timeout=3000)
        except Exception:
            pass

        # 方式3：通过页面文本获取
        try:
            # 查找包含"客户姓名"或类似文本的元素
            name_element = self.page.locator('.customer-name, .el-form-item__content:has-text("客户") input, h1').first
            if name_element.is_visible():
                return name_element.inner_text(timeout=3000)
        except Exception:
            pass

        return ""

    def 获取客户年龄(self) -> str:
        """获取客户年龄"""
        return self.年龄.inner_text()

    def 获取手机号(self) -> str:
        """获取手机号"""
        return self.手机号.inner_text()

    def 点击客户信息Tab(self):
        """点击客户信息Tab"""
        self.客户信息Tab.click()
        self.等待页面稳定()

    def 点击客户资产Tab(self):
        """点击客户资产Tab"""
        self.客户资产Tab.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(800)

    def 获取会员级别(self) -> str:
        """获取会员级别"""
        try:
            # 尝试从页面中获取会员级别文本
            level_element = self.page.locator(".member-level, .vip-level, [class*='level']").first
            if level_element.is_visible():
                return level_element.inner_text().strip()
            # 备选：从包含"会员"的文本中获取
            level_text = self.page.get_by_text("会员").first.inner_text()
            return level_text.strip()
        except:
            return ""

    def 获取客户状态(self) -> str:
        """获取客户状态"""
        try:
            # 尝试从页面中获取状态文本
            status_element = self.page.locator(".customer-status, .status-tag, [class*='status']").first
            if status_element.is_visible():
                return status_element.inner_text().strip()
            return ""
        except:
            return ""

    def 点击显示所有余额(self):
        """点击显示所有余额（眼睛图标）"""
        try:
            # 点击1个眼睛图标
            eye_icon = self.page.locator(".el-statistic__head > .svg-icon").first
            if eye_icon:
                eye_icon.click()
                self.page.wait_for_timeout(300)

            # eye_icons = self.page.locator(".eye-icon, [class*='eye'], .el-icon-view").all()
            # for icon in eye_icons:
            #     if icon.is_visible():
            #         icon.click()
            #         self.page.wait_for_timeout(300)
        except:
            pass

    def 获取卡项余额(self) -> str:
        """获取卡项余额数值"""
        try:
            balance_element = self.page.locator(".el-statistic, .statistic-item ").filter(
                has=self.page.locator(".el-statistic__head:has-text('卡项余额')")).locator("span").nth(1)

            return balance_element.inner_text().strip()
        except:
            return ""

    def 获取充值余额(self) -> str:
        """获取充值余额数值"""
        try:
            balance_element = self.page.locator(".el-statistic, .statistic-item ").filter(
                has=self.page.locator(".el-statistic__head:has-text('充值余额')")).locator("span").nth(1)
            return balance_element.inner_text().strip()
        except:
            return ""

    def 获取赠送余额(self) -> str:
        """获取赠送余额数值"""
        try:
            balance_element = self.page.locator(".el-statistic, .statistic-item ").filter(
                has=self.page.locator(".el-statistic__head:has-text('赠送余额')")).locator("span").nth(1)
            return balance_element.inner_text().strip()
        except:
            return ""

    def 获取积分(self) -> str:
        """获取积分数值"""
        try:
            points_element = self.page.locator(".el-statistic, .statistic-item ").filter(
                has=self.page.locator(".el-statistic__head:has-text('积分')")).locator("span")

            return points_element.inner_text().strip()
        except:
            return ""

    def 获取优惠券数量(self) -> str:
        """获取优惠券数量"""
        try:
            coupons_element = self.page.locator(".el-statistic, .statistic-item ").filter(
                has=self.page.locator(".el-statistic__head:has-text('优惠券')")).locator("span")
            return coupons_element.inner_text().strip()
        except:
            return ""
