# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_开卡_起始页.py
@time: 2026-04-15 09:40
"""
from typing import Dict

from config import logger
from driver.base_page import BasePage


class 人端_开卡_起始页(BasePage):
    """人端-开卡-起始页面"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 页面标题
        self.开卡_起始页_标题 = page.locator("#openCardIndex").get_by_text("开卡")

        # 客户区域
        self.客户名称 = page.locator(".customer-card .zt-m-title")

        # 门店与日期
        self.业务门店 = page.locator("ons-list.jz-margin.is-s-round div").locator("ons-col[ng-click='toSelectShop()']")

        # 开单内容

        # 底部区域
        self.添加商品 = page.get_by_text("添加商品", exact=True)
        self.商品总金额 = page.get_by_text("总计", exact=True).locator("../span").filter(has_text="￥")
        self.提交按钮 = page.get_by_text("提交", exact=True)

    def 验证在人端_开卡_起始页(self) -> Dict:
        """验证当前在人端_开卡_起始页"""
        try:
            self.开卡_起始页_标题.wait_for(state="visible")
            self.客户名称.wait_for(state="visible")
            self.添加商品.wait_for(state="visible")
            起始页_标题 = self.开卡_起始页_标题.inner_text()
            exp_title = '开卡'
            assert 起始页_标题 == exp_title, f"页面的标题不是:【{exp_title}】，而是【{起始页_标题}】"
            logger.info("成功进入了:人端_开卡_起始页")
            return {'success': True, 'message': "进入了开卡_起始页"}
        except Exception as e:
            return {'success': False, 'message': e}

    def 点击进入_添加商品页(self) -> bool:
        """点击_添加商品按钮"""
        try:
            self.添加商品.click()
            self.等待页面稳定()
            return True
        except Exception as e:
            return False

    def 获取已加入订单的商品总金额(self) -> str:
        """获取已加入订单的商品总金额"""
        try:
            return self.商品总金额.inner_text().replace("￥", "")
        except Exception as e:
            return f"获取商品总金额失败，测试失败，错误信息:{e}"

    def 提交开卡订单(self) -> bool:
        """提交开卡订单 """
        try:
            self.提交按钮.click()
            self.等待页面稳定()
            return True
        except Exception as e:
            return False
