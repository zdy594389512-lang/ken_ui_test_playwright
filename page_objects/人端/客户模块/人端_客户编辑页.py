# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 人端_客户编辑页.py
@time: 2026-03-12
"""
import re
from driver.base_page import BasePage


class 人端客户编辑页(BasePage):
    """人端客户编辑/新建页面"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 顶部区域
        self.返回按钮 = page.locator("div .back-button").first
        self.新建标题 = page.get_by_text("新建客户", exact=True)
        self.编辑标题 = page.get_by_text("编辑客户", exact=True)

        # 表单字段
        self.所属门店 = page.get_by_text("所属门店", exact=True)
        self.客户姓名输入框 = page.get_by_role("textbox", name="请输入").first
        self.手机号输入框 = page.get_by_role("textbox", name="请输入").nth(1)
        self.卡号输入框 = page.get_by_role("textbox", name="请输入").nth(2)

        # 性别选择 - 使用更精确的定位器，避免匹配到多个元素
        self.性别选择框 = page.locator("strong").filter(has_text="性别").locator("../..").locator("ons-col[ng-click='sexScroller.show()']")
        self.性别女 = page.get_by_role("option", name="女")
        self.性别男 = page.get_by_role("option", name="男")
        self.性别选择_确定 = page.locator("div").filter(has_text=re.compile(r"^确定$")).first

        # 生日选择 - 使用更精确的定位器，通过"生日"标签定位
        self.公历选项 = page.get_by_text("公历", exact=True)
        self.农历选项 = page.get_by_text("农历", exact=True)
        self.生日选择 = page.locator("#edit-customer").get_by_text("生日").locator("../..").locator("div")

        # 来源选择 - 使用更精确的定位器
        self.来源选择 = page.locator("div").filter(has_text=re.compile(r"来源$")).locator("span").filter(has_text="请选择")

        # 员工选择字段（主跟员工、跟进销售、跟进服务）
        self.主跟员工选择 = page.get_by_text("主跟员工").locator("../..").locator("span").filter(has_text="请选择")
        self.跟进销售选择 = page.get_by_text("跟进销售").locator("../..").locator("span").filter(has_text="请选择")
        self.跟进服务选择 = page.get_by_text("跟进服务").locator("../..").locator("span").filter(has_text="请选择")

        # 员工选择弹窗
        self.员工选择弹窗标题 = page.get_by_text("选择员工", exact=True)
        self.员工搜索框 = page.get_by_role("searchbox", name="请输入姓名/手机号 搜索员工")
        self.员工确认按钮 = page.get_by_text("确认", exact=True)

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
            return self.新建标题.is_visible()
        except:
            return False

    def 验证在编辑客户页(self) -> bool:
        """验证当前在编辑客户页面"""
        try:
            self.编辑标题.wait_for(state="visible", timeout=5000)
            return True
        except:
            return False

    def 填写客户姓名(self, name: str):
        """填写客户姓名"""
        self.客户姓名输入框.clear()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)
        self.客户姓名输入框.fill(name,force=True)

    def 填写手机号(self, phone: str):
        """填写手机号"""
        self.手机号输入框.fill(phone)

    def 填写卡号(self, card_no: str):
        """填写卡号"""
        self.卡号输入框.fill(card_no)

    def 选择性别(self, gender: str):
        """选择性别"""
        self.性别选择框.click()
        self.等待页面稳定()
        if gender == "女":
            self.性别女.click()
        else:
            self.性别男.click()
        self.性别选择_确定.click()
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

    def 选择生日(self, year: int, month: int, day: int):
        """
        选择生日
        :param year: 年份
        :param month: 月份
        :param day: 日期
        """
        # 点击生日选择区域
        self.生日选择.click()
        self.等待页面稳定()

        # 点击确定按钮（使用默认日期）
        self.page.locator("div[role='button']").filter(has_text=re.compile(r"^确定$")).click()
        self.等待页面稳定()

    def 选择来源(self, source: str):
        """
        选择客户来源
        :param source: 来源名称，如"广告路过"、"老带新"等
        """
        # 点击来源选择
        self.page.locator("strong").filter(has_text="来源").locator("../..").locator("ons-col").filter(has_text="请选择").click()
        self.等待页面稳定()

        # 选择具体的来源
        self.page.locator("#sourceDialogRef").get_by_text(source, exact=True).click()
        self.等待页面稳定()

    def _选择员工(self, employee_name: str):
        """
        内部方法：在员工选择弹窗中选择员工
        :param employee_name: 员工姓名
        """
        # 等待员工选择弹窗
        self.page.wait_for_selector("text=选择员工", state="visible", timeout=5000)

        # 搜索员工
        self.员工搜索框.fill(employee_name)
        self.等待页面稳定()

        # 点击员工
        self.page.locator("div .employee-info").filter(has_text=employee_name).click()
        self.等待页面稳定()

        # # 点击确认
        if self.员工确认按钮.count() > 0:
            self.员工确认按钮.click()
            self.等待页面稳定()

    def 选择主跟员工(self, employee_name: str):
        """
        选择主跟员工
        :param employee_name: 员工姓名
        """
        self.主跟员工选择.click()
        self.等待页面稳定()

        # 选择员工
        self._选择员工(employee_name)

    def 选择跟进销售(self, employee_name: str):
        """
        选择跟进销售
        :param employee_name: 员工姓名
        """
        # 点击跟进销售选择
        self.跟进销售选择.click()
        self.等待页面稳定()

        # 选择员工
        self._选择员工(employee_name)

    def 选择跟进服务(self, employee_name: str):
        """
        选择跟进服务
        :param employee_name: 员工姓名
        """
        # 点击跟进服务选择
        self.跟进服务选择.click()
        self.等待页面稳定()

        # 选择员工
        self._选择员工(employee_name)

