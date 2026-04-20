# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_开卡_商品添加页.py
@time: 2026-04-15 11:42
"""
import time
from typing import Dict

from config import logger
from driver.base_page import BasePage


class 人端_开卡_商品添加页(BasePage):

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.顶部标题 = page.get_by_text("选择开卡内容")
        self.商品搜索框 = page.locator(".jz-default-bg.jz-padding").get_by_role("searchbox")
        self.产品分类_按钮 = page.locator(".select-box")
        self.折扣弹窗 = page.get_by_text("选择折扣", exact=True)
        self.确定按钮 = page.locator("ons-button").filter(has_text="确定")
        self.已选产品数目 = page.locator("#select-num")

    def 验证在人端_开卡_商品添加页(self) -> Dict:
        """验证在人端_开卡_商品添加页"""
        try:
            # 增加显式等待，确保元素加载完成
            self.顶部标题.wait_for(state="visible")
            self.商品搜索框.wait_for(state="visible")
            self.产品分类_按钮.wait_for(state="visible")
            商品添加页_标题 = self.顶部标题.inner_text()

            exp_title = '选择开卡内容'
            assert 商品添加页_标题 == exp_title, f"页面的标题不是:【{exp_title}】，而是【{商品添加页_标题}】"
            logger.info("成功进入了:人端_开卡_商品添加页")
            return {'success': True, 'message': "进入了商品添加页"}
        except Exception as e:
            return {'success': False, 'message': e}

    def 搜索产品(self, 产品名称: str):
        self.商品搜索框.click()
        self.商品搜索框.clear()
        self.商品搜索框.fill(产品名称, force=True)
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 在搜索结果中_获取待选产品的条数(self) -> int:
        return self.page.locator("div.jz-card.jz-line-height-normal.ng-scope").count()

    def 在待选产品列表中_获取目标产品的类型(self, 产品名称: str) -> str:
        product_type = self.page.get_by_text(产品名称, exact=True).locator("../..").locator("ons-col div span").nth(0)
        return product_type.inner_text()

    def 在待选产品列表中_获取目标产品的价格(self, 产品名称: str) -> str:
        # ￥300.00
        product_price = self.page.get_by_text(产品名称, exact=True).locator("../..").locator("ons-col").filter(
            has_text="￥")
        return product_price.inner_text().replace('￥', "")

    def 在待选产品列表中_添加目标产品(self, 产品名称: str):
        self.page.get_by_text(产品名称, exact=True).locator("../..").locator(".mz-icon.icon-add").click()
        self.等待页面稳定()
        self.选择折扣()
        self.等待页面稳定()
        self.page.wait_for_timeout(600)
        logger.info(f"成功添加了商品:【{产品名称}】")

    def 在折扣选择弹窗中_选折扣(self,折扣: str=""):
        if 折扣 == "":
            # 选择不适用折扣，直接确定
            self.page.locator("#rateDialogRef").get_by_text("确认").click()
            pass
        else:
            # 其他折扣类型，待实现
            pass

    def 选择折扣(self, 折扣: str=""):
        if self.判断折扣选择弹窗是否出现():
            self.在折扣选择弹窗中_选折扣(折扣)
        else:
            # 没出现折扣选择弹窗,不用做什么事情
            pass

    def 判断折扣选择弹窗是否出现(self) -> bool:
        try:
            self.折扣弹窗.wait_for(state="visible",timeout=1000)
            logger.info("折扣选择弹窗出现了")
            return True
        except:
            logger.info("折扣选择弹窗没有出现。。")
            return False


    def 获取已选产品的数目(self):
        return self.已选产品数目.inner_text()

    def 点击确定按钮(self):
        self.确定按钮.click()
        self.等待页面稳定()
