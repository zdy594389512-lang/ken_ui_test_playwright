import re
import time
from typing import List, Dict

from config import logger
from driver.base_page import BasePage


class 商品列表页(BasePage):
    """商品列表页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 筛选条件
        self.商品名称或价格 = page.get_by_role("combobox", name="商品名称/价格")
        self.产品品牌 = page.get_by_role("combobox", name="产品品牌")
        self.配料状态 = page.get_by_role("combobox", name="配料状态")
        self.上架状态 = page.get_by_label("商品列表").get_by_text("上架状态")

        # 操作按钮
        self.查询按钮 = page.get_by_role("button", name="查询")

        # 页签
        self.全部页签 = page.get_by_role("tab", name="商品列表")
        self.基础护理页签 = page.get_by_role("tab", name="商品列表")
        self.产品页签 = page.get_by_role("tab", name="商品列表")
        self.促销卡页签 = page.get_by_role("tab", name="商品列表")
        self.储值卡页签 = page.get_by_role("tab", name="商品列表")

        # 分页
        self.上一页按钮 = page.get_by_role("button", name="上一页")
        self.下一页按钮 = page.get_by_role("button", name="下一页")
        self.每页条数下拉 = page.get_by_role("combobox", name="10 条/页")
        self.末页数 = page.get_by_role("listitem").nth(-1)

        # ===== 促销类型选择 =====
        self.次卡选项 = page.locator('//div[normalize-space(text())="次卡"]')
        self.组合卡选项 = page.locator('//div[normalize-space(text())="组合卡"]')
        self.任选次卡选项 = page.locator('//div[normalize-space(text())="任选次卡"]')
        self.任选套卡选项 = page.locator('//div[normalize-space(text())="任选套卡"]')
        self.不限次卡选项 = page.locator('//div[normalize-space(text())="不限次卡"]')


    def 点击新增按钮(self):
        """点击新增商品按钮"""
        self.page.get_by_role("button", name="新建商品").click()
        self.等待页面稳定("load")

    def 点击查询(self):
        """点击查询按钮"""
        self.查询按钮.click()
        self.等待页面稳定()

    def 验证在商品列表页(self) -> bool:
        """验证当前在商品列表页"""
        self.page.wait_for_url("**/product/list")
        return True

    def 获取商品列表数据(self) -> List[Dict[str, str]]:
        """获取商品列表数据"""
        rows = self.page.locator("tbody tr").all()
        product_list = []
        for row in rows:
            tds = row.locator("td")
            if tds.count() >= 15:
                product_data = {
                    "商品名称": tds.nth(0).inner_text().strip(),
                    "商品分类": tds.nth(1).inner_text().strip(),
                    "品牌": tds.nth(2).inner_text().strip(),
                    "售价": tds.nth(4).inner_text().strip(),
                    "门店可售": tds.nth(5).inner_text().strip(),
                    "合作项目": tds.nth(7).inner_text().strip(),
                }
                logger.info(f"获取商品数据: {product_data}")
                product_list.append(product_data)
        return product_list
    def 选择产品品牌(self, productBrand):
        self.产品品牌.click()
        self.page.get_by_role("option", name=productBrand).click()
        self.查询按钮.click()
        self.等待页面稳定()

    def 选择配料状态(self, status):
        self.page.get_by_role("button", name="更多筛选").click()
        self.page.locator("div").filter(has_text=re.compile(r"^配料状态配料状态$")).get_by_role("img").click()
        self.page.get_by_role("option", name=status).click()
        self.page.get_by_role("button", name="查询").click()
        if status =='有配料':
           self.page.locator("div").filter(has_text=re.compile(r"^配料状态有配料$")).get_by_role("img").click()
        else:
            self.page.locator("div").filter(has_text=re.compile(r"^配料状态无配料$")).get_by_role("img").click()
        self.page.get_by_role("button", name="收起").click()
        self.等待页面稳定()

    def 输入商品名称_价格(self, price):
        self.page.get_by_role("textbox", name="商品名称/价格").click()
        self.page.get_by_role("textbox", name="商品名称/价格").fill(price)
        self.查询按钮.click()
        self.等待页面稳定()

    def 选择上架状态(self, status):
        self.page.get_by_role("button", name="更多筛选").click()
        self.page.locator("div").filter(has_text=re.compile(r"^上架状态上架状态$")).get_by_role("img").click()
        self.page.get_by_role("option", name=status).click()
        self.page.get_by_role("button", name="查询").click()
        if status == '已上架':
            self.page.locator("div").filter(has_text=re.compile(r"^上架状态已上架$")).get_by_role("img").click()
        else:
            self.page.locator("div").filter(has_text=re.compile(r"^上架状态已下架$")).get_by_role("img").click()
        self.page.get_by_role("button", name="收起").click()
        self.等待页面稳定()

    def 选择是否允许改价(self, status):
        self.page.get_by_role("button", name="更多筛选").click()
        self.page.locator("div").filter(has_text=re.compile(r"^是否允许改价是否允许改价$")).get_by_role("img").click()
        self.page.get_by_role("option", name=status).click()
        self.page.get_by_role("button", name="查询").click()
        if status == '是':
            self.page.locator("div").filter(has_text=re.compile(r"^是否允许改价是$")).get_by_role("img").click()
        else:
            self.page.locator("div").filter(has_text=re.compile(r"^是否允许改价否$")).get_by_role("img").click()
        self.page.get_by_role("button", name="收起").click()
        self.等待页面稳定()

    def 选择小程序展示(self, status):
        self.page.get_by_role("button", name="更多筛选").click()
        self.page.locator("div").filter(has_text=re.compile(r"^小程序展示小程序展示$")).get_by_role(
            "img").click()
        self.page.get_by_role("option", name=status).click()
        self.page.get_by_role("button", name="查询").click()
        if status == '是':
            self.page.locator("div").filter(has_text=re.compile(r"^小程序展示是$")).get_by_role("img").click()
        else:
            self.page.locator("div").filter(has_text=re.compile(r"^小程序展示否$")).get_by_role("img").click()
        self.page.get_by_role("button", name="收起").click()
        self.等待页面稳定()

    def 选择可售门店(self, status):
        self.page.get_by_role("button", name="更多筛选").click()
        self.page.locator("div").filter(has_text=re.compile(r"^可售门店可售门店$")).get_by_role(
            "img").click()
        self.page.get_by_role("option", name=status).click()
        self.page.get_by_role("button", name="查询").click()
        if status == '伊丽汇广州店U':
            self.page.locator("div").filter(has_text=re.compile(r"^可售门店伊丽汇广州店U$")).get_by_role("img").click()
        else:
            self.page.locator("div").filter(has_text=re.compile(r"^可售门店美众云2.0$")).get_by_role("img").click()
        self.page.get_by_role("button", name="收起").click()
        self.等待页面稳定()

    def 选择可耗门店(self, status):
        self.page.get_by_role("button", name="更多筛选").click()
        self.page.locator("div").filter(has_text=re.compile(r"^可耗门店可耗门店$")).get_by_role(
            "img").click()
        self.page.get_by_role("option", name=status).click()
        self.page.get_by_role("button", name="查询").click()
        if status == '伊丽汇广州店U':
            self.page.locator("div").filter(has_text=re.compile(r"^可耗门店伊丽汇广州店U$")).get_by_role(
                "img").click()
        else:
            self.page.locator("div").filter(has_text=re.compile(r"^可耗门店美众云2.0$")).get_by_role("img").click()
        self.page.get_by_role("button", name="收起").click()
        self.等待页面稳定()

    def 选择次卡类型(self):
        """选择次卡商品类型"""
        logger.info("选择次卡类型")
        self.次卡选项.click()
        self.等待页面稳定()

    def 选择组合卡类型(self):
        """选择组合卡商品类型"""
        logger.info("选择组合卡类型")
        self.组合卡选项.click()
        self.等待页面稳定()

    def 选择任选次卡类型(self):
        """选择任选次卡商品类型"""
        logger.info("选择任选次卡类型")
        self.任选次卡选项.click()
        self.等待页面稳定()

    def 选择任选套卡类型(self):
        """选择任选套卡商品类型"""
        logger.info("选择任选套卡类型")
        self.任选套卡选项.click()
        self.等待页面稳定()

    def 选择不限次卡类型(self):
        """选择不限次卡商品类型"""
        logger.info("选择不限次卡类型")
        self.不限次卡选项.click()
        self.等待页面稳定()