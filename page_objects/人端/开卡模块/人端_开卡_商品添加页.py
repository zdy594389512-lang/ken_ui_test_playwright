# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_开卡_商品添加页.py
@time: 2026-04-15 11:42
"""
import re
from typing import Dict, List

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
        # 折扣区域
        self.折扣区域标题 = self.page.get_by_text("折扣", exact=True)
        # 套卡项目列表区域
        self.套卡项目列表区域标题 = self.page.locator(".jz-left-margin.jz-top-margin").first
        self.可购买项目列表 = self.套卡项目列表区域标题.locator("..").locator("ons-col").filter(has_not_text="x")
        self.套卡项目列表区域的确认按钮 = self.套卡项目列表区域标题.locator("../..").locator("ons-button").filter(has_text="确认")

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
        """
        调用1次，则点1次，添加数量x1
        """
        self.page.get_by_text(产品名称, exact=True).locator("../..").locator(".mz-icon.icon-add").click()
        self.等待页面稳定()

        # 商品折扣选择
        # self.商品折扣选择处理("黄金会员")
        self.商品折扣选择处理()

        # 任选套卡的特殊处理
        if "任选套卡" in 产品名称 :
            # 按套卡要求，选中的套卡里待购买的项目
            self.任选套卡_购买项目_选择处理()

        self.等待页面稳定()
        self.page.wait_for_timeout(600)
        logger.info(f"成功添加了商品:【{产品名称}】")

    def 判断某项折扣选按钮是否被选中(self) -> bool:
        try:
            self.折扣弹窗.wait_for(state="visible", timeout=1000)
            logger.info("折扣选择弹窗出现了")
            return True
        except:
            logger.info("折扣选择弹窗没有出现。。")
            return False

    def 选中_对应折扣按钮(self, 折扣: str):
        # 折扣按钮
        折扣按钮 = self.折扣区域标题.locator("..").locator("ons-col").filter(has_text=折扣)
        折扣按钮.click()

    def 在折扣选择弹窗中_选折扣(self, 折扣: str = ""):
        if 折扣 == "":
            # 不使用折扣，直接点确定
            self.page.locator("#rateDialogRef").get_by_text("确认").click()
            pass
        else:
            # 获取当前有哪些折扣可选
            all_discounts = self.折扣区域标题.locator("..").locator("ons-col").filter(has_not_text="折扣:").all()
            all_discounts_name = [i.inner_text() for i in all_discounts]
            logger.info(f"当前页面，提供的可选折扣为【{all_discounts_name}】")
            # 如果所选折扣在页面上，是可选的
            if 折扣 in all_discounts_name:
                # 点选 对应的 折扣按钮
                self.选中_对应折扣按钮(折扣)
                # 选好折扣后，点确定
                self.page.locator("#rateDialogRef").get_by_text("确认").click()
                logger.info(f"选择了折扣【{折扣}】，并点击确定")
            else:
                raise AssertionError(f"传入待选折扣-【{折扣}】,不在页面可选折扣中：{all_discounts_name}")

    def 商品折扣选择处理(self, 折扣: str = ""):
        if self.判断折扣选择弹窗是否出现():
            self.在折扣选择弹窗中_选折扣(折扣)
        else:
            # 没出现折扣选择弹窗,不用做什么事情
            pass

    def 在任选套卡的待购买列表中_选中对应项目(self,项目名:str):
        # 到时候再实现
        pass

    def 在任选套卡的待购买列表中_选中前N个项目(self):
        # 解析任选套卡，需要选择几个项目
        purchase_num = 0
        title_text = self.套卡项目列表区域标题.inner_text()
        match = re.search(r'选择(\d+)个', title_text)
        if match:
            purchase_num = int(match.group(1))
        if purchase_num == 0:
            # 无需购买项目
            return

        # 按要求选择 N 个项目
        logger.info(f"按套卡要求，准备选择【{purchase_num}】个待购买的项目")
        items_list = [i for i in self.可购买项目列表.all()]
        item_names = [i.inner_text() for i in self.可购买项目列表.all()]
        logger.info(f"任选套卡中的可购买项目列表【{item_names}】")
        for i in range(purchase_num):
            # 选项目
            items_list[i].click()
            # 等待icon被选中了
            items_list[i].locator("i[ng-show='line.selected']:not(.ng-hide)").wait_for()
            self.page.wait_for_timeout(200)

    def 任选套卡_购买项目_选择处理(self,套卡待选项目列表:List = None):
        if 套卡待选项目列表:
            for item_name in 套卡待选项目列表:
                # 在任选套卡的待购买列表中_选中对应项目 -- 用到再实现
                self.在任选套卡的待购买列表中_选中对应项目(item_name)
        else:
            # 没有指定待购买项目，则按套卡要求，选中前N个项目即可
            self.在任选套卡的待购买列表中_选中前N个项目()

        # 选完购买项目后，点击确定
        logger.info(f"在任选套卡的待购买列表中_选中项目后，并点击 确认")
        self.套卡项目列表区域的确认按钮.click()
        self.page.wait_for_timeout(200)
        # self.page.locator("ons-button").filter(has_text="确认")
        # self.page.locator("#promotionLineDialogRef").get_by_text("确认")



    def 判断折扣选择弹窗是否出现(self) -> bool:
        try:
            self.折扣弹窗.wait_for(state="visible", timeout=1000)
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
