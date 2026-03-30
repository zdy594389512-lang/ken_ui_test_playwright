# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 人端_客户编辑页.py
@time: 2026-03-12
"""
from driver.base_page import BasePage


class 人端客户编辑页(BasePage):
    """人端客户编辑/新建页面"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 顶部区域
        self.返回按钮 = page.locator("img[alt='ios-back-button-icon']")
        self.新建标题 = page.get_by_text("新建客户", exact=True)
        self.编辑标题 = page.get_by_text("编辑客户", exact=True)

        # 表单字段
        self.所属门店 = page.get_by_text("所属门店", exact=True)
        self.客户姓名输入框 = page.get_by_role("textbox", name="请输入").first
        self.手机号输入框 = page.get_by_role("textbox", name="请输入").nth(1)
        self.卡号输入框 = page.get_by_role("textbox", name="请输入").nth(2)

        # 性别选择
        self.性别女 = page.get_by_text("女", exact=True)
        self.性别男 = page.get_by_text("男", exact=True)

        # 生日选择
        self.公历选项 = page.get_by_text("公历", exact=True)
        self.农历选项 = page.get_by_text("农历", exact=True)
        self.生日选择 = page.get_by_text("请选择", exact=True)

        # 知情/支持选择
        self.知情选项 = page.get_by_text("知情", exact=True)
        self.不知情选项 = page.get_by_text("不知情", exact=True)
        self.不确定知情选项 = page.get_by_text("不确定", exact=True).first
        self.支持选项 = page.get_by_text("支持", exact=True)
        self.不支持选项 = page.get_by_text("不支持", exact=True)
        self.不确定支持选项 = page.get_by_text("不确定", exact=True).nth(1)

        # 保存按钮
        self.确认新建按钮 = page.get_by_text("确认新建", exact=True)
        self.确认修改按钮 = page.get_by_text("确认修改", exact=True)

    def 验证在新建客户页(self) -> bool:
        """验证当前在新建客户页面"""
        try:
            return self.新建标题.is_visible(timeout=5000)
        except:
            return False

    def 验证在编辑客户页(self) -> bool:
        """验证当前在编辑客户页面"""
        try:
            return self.编辑标题.is_visible(timeout=5000)
        except:
            return False

    def 填写客户姓名(self, name: str):
        """填写客户姓名"""
        self.客户姓名输入框.fill(name)

    def 填写手机号(self, phone: str):
        """填写手机号"""
        self.手机号输入框.fill(phone)

    def 填写卡号(self, card_no: str):
        """填写卡号"""
        self.卡号输入框.fill(card_no)

    def 选择性别(self, gender: str):
        """选择性别"""
        if gender == "女":
            self.性别女.click()
        else:
            self.性别男.click()
        self.等待页面稳定()

    def 选择知情状态(self, status: str):
        """选择消费家人是否知情"""
        if status == "知情":
            self.知情选项.click()
        elif status == "不知情":
            self.不知情选项.click()
        else:
            self.不确定知情选项.click()
        self.等待页面稳定()

    def 选择支持状态(self, status: str):
        """选择消费家人是否支持"""
        if status == "支持":
            self.支持选项.click()
        elif status == "不支持":
            self.不支持选项.click()
        else:
            self.不确定支持选项.click()
        self.等待页面稳定()

    def 点击确认新建(self):
        """点击确认新建按钮"""
        self.确认新建按钮.click()
        self.等待页面稳定()

    def 点击确认修改(self):
        """点击确认修改按钮"""
        self.确认修改按钮.click()
        self.等待页面稳定()

    def 点击返回(self):
        """点击返回按钮"""
        self.返回按钮.click()
        self.等待页面稳定()
