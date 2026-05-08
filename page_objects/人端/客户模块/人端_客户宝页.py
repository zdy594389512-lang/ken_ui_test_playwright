# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 人端_客户宝页.py
@time: 2026-03-12
"""
from driver.base_page import BasePage


class 人端客户宝页(BasePage):
    """人端客户宝页面"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 搜索区域
        self.搜索框 = page.get_by_role("searchbox", name="请输入姓名、手机、卡号搜索")
        self.添加客户按钮 = page.locator("img[alt='添加客户']")

        # 客户分类标签
        self.动态标签 = page.get_by_text("动态", exact=True)
        self.新客标签 = page.get_by_text("新客", exact=True)
        self.生日标签 = page.get_by_text("生日", exact=True)
        self.卡券标签 = page.get_by_text("卡券", exact=True)
        self.拓新标签 = page.get_by_text("拓新", exact=True)
        self.沉睡标签 = page.get_by_text("沉睡", exact=True)
        self.流失标签 = page.get_by_text("流失", exact=True)
        self.品项标签 = page.get_by_text("品项", exact=True)

        # 筛选区域
        self.全部客户筛选 = page.get_by_text("全部客户", exact=True)
        self.我的收藏筛选 = page.get_by_text("我的收藏", exact=True)
        self.到店次数排序 = page.get_by_text("到店次数", exact=True)
        self.筛选按钮 = page.get_by_text("筛选", exact=True)

        # 客户列表
        self.客户列表容器 = page.locator(".customer-list, .list-container, [class*='list']").first

        # 底部导航
        self.客户宝按钮 = page.get_by_role("button", name="客户宝")

    def 验证在客户宝页(self) -> bool:
        """验证当前在客户宝页面"""
        try:
            # 等待页面稳定
            self.等待页面稳定()
            self.搜索框.wait_for(state="visible")
            self.添加客户按钮.wait_for(state="visible")
            return True
        except:
            return False

    def 搜索客户(self, keyword: str):
        """搜索客户"""
        self.搜索框.fill(keyword)
        self.搜索框.press("Enter")
        self.等待页面稳定()

    def 点击添加客户(self):
        """点击添加客户按钮"""
        self.添加客户按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 点击客户姓名(self, customer_name: str):
        """点击指定客户姓名进入详情页"""
        customer_element = self.page.get_by_text(customer_name, exact=True).first
        customer_element.click()
        self.等待页面稳定()

    def 获取客户列表(self) -> list:
        """获取客户列表数据"""
        customers = []
        # 查找所有客户姓名元素
        name_elements = self.page.locator("text=黄金会员").locator("..")
        for element in name_elements.all():
            try:
                name = element.locator("text").first.inner_text()
                customers.append(name)
            except:
                pass
        return customers

    def 点击收藏按钮(self, customer_name: str):
        """点击指定客户的收藏按钮"""
        # 先找到客户行，然后点击收藏
        customer_row = self.page.locator("text").filter(has_text=customer_name).locator("..")
        favorite_btn = customer_row.locator("img[alt='收藏'], img[alt='not-favorites']").first
        favorite_btn.click()
        self.等待页面稳定()
