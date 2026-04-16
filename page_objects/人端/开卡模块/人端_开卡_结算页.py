# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_开卡_结算页.py
@time: 2026-04-15 17:01
"""
from config import logger
from driver.base_page import BasePage


class 人端_开卡_结算页(BasePage):
    """
    人端_开卡_结算页
    """

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        self.结算页标题 = page.get_by_text("开卡结算", exact=True)
        self.应付金额 = page.get_by_text("应付总额", exact=True).locator("../span").filter(has_text="￥")

        self.业绩分配_选择按钮 = page.get_by_text("业绩分配", exact=True).locator("../..").locator(
            "ons-col[ng-click='toTempAchievement(curItem)']")

        self.支付方式_选择按钮 = page.get_by_text("支付方式", exact=True).locator("../..").locator(
            "ons-col[ng-click='showPaymentsDialog(curItem)']")

        self.订单备注_选择按钮 = page.get_by_text("订单备注", exact=True).locator("../..").locator("ons-col.text-right")

        self.支付选择区域_确认支付_按钮 = page.locator("#paymentsDialogRef").get_by_text("确认")

        self.整单支付_按钮 = page.get_by_text("整单支付", exact=True)
        self.确认开卡_按钮 = page.get_by_text("确认开卡")

    def 验证在人端_开卡_结算页(self):
        """
        验证是否在人端_开卡_结算页
        """
        try:
            self.结算页标题.wait_for(state="visible")
            self.业绩分配_选择按钮.wait_for(state="visible")
            self.支付方式_选择按钮.wait_for(state="visible")
            结算页_标题 = self.结算页标题.inner_text()
            exp_title = '开卡结算'
            assert 结算页_标题 == exp_title, f"页面的标题不是:【{exp_title}】，而是【{结算页_标题}】"
            logger.info("成功进入了:人端_开卡_结算页")
            return {'success': True, 'message': "进入了开卡_结算页"}
        except Exception as e:
            return {'success': False, 'message': e}

    def 点击进入业绩分配(self):
        """
        点击进入业绩分配
        """
        self.业绩分配_选择按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(100)

    def 点击进入支付方式选择(self):
        """
        点击进入支付方式选择
        """
        self.支付方式_选择按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(100)

    def 选择支付方式并点击填充金额(self, pay_type: str):
        """
        选择支付方式并点击填充金额
        """
        pay_area = self.page.get_by_text("添加支付", exact=True).locator("../../..")

        pay_type_map = {
            "现金": pay_area.locator("ons-row").filter(has_text="现金支付").locator("input"),
            "支付宝": pay_area.locator("ons-row").filter(has_text="支付宝支付").locator("input"),
            "微信": pay_area.locator("ons-row").filter(has_text="微信支付").locator("input"),
            "pos": pay_area.locator("ons-row").filter(has_text="POS刷卡").locator("input"),
            "充值余额": pay_area.locator("ons-row").filter(has_text="充值余额支付").locator("input"),
            "赠送余额": pay_area.locator("ons-row").filter(has_text="赠送余额支付").locator("input"),
        }

        if pay_type in pay_type_map:
            pay_type_map[pay_type].click()
            self.等待页面稳定()
            self.page.wait_for_timeout(100)
        else:
            logger.error(f"选择的支付方式【{pay_type}】不存在")
            raise Exception(f"选择的支付方式【{pay_type}】不存在")

        self.支付选择区域_确认支付_按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(100)


    def 确认开卡并提交(self):
        """
        确认开卡并提交
        """
        self.确认开卡_按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(100)

