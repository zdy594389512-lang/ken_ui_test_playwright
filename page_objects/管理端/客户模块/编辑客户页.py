# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 编辑客户页.py
@time: 2026-03-04
"""
from driver.base_page import BasePage


class 编辑客户页 (BasePage):
    """编辑客户页（也用于新增客户）"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 基本信息
        self.门店输入 = page.get_by_role("textbox", name="门店")
        self.姓名输入 = page.get_by_role("textbox", name="请输入姓名")
        self.性别下拉 = page.locator("label").filter(has_text="性别").locator("..").locator(".el-select")
        self.国家地区下拉 = page.get_by_role("combobox", name="中国大陆")
        self.手机号输入 = page.locator("text=手机").locator("..//div").get_by_placeholder("请输入")

        # 生日
        self.生日类型下拉 = page.locator("label").filter(has_text="生日").locator("..").locator(".el-select").first
        self.生日日期选择 = page.get_by_role("combobox", name="请选择公历生日")
        self.生日年月日 = page.get_by_text("生日", exact=True).locator("..//div").locator("..//input").nth(1)

        # 客户来源
        self.来源下拉 = page.get_by_role("combobox", name="* 来源")

        # 卡号
        self.卡号输入 = page.get_by_role("textbox", name="卡号")

        # 家人态度
        self.家人知情知情 = page.get_by_role("radio", name="知情")
        self.家人知情不知情 = page.get_by_role("radio", name="不知情")
        self.家人知情不确定 = page.get_by_role("radio", name="不确定")

        self.家人支持支持 = page.get_by_role("radio", name="支持")
        self.家人支持不支持 = page.get_by_role("radio", name="不支持")
        self.家人支持不确定 = page.get_by_role("radio", name="不确定")

        # 员工选择
        self.推荐人输入 = page.get_by_role("textbox", name="推荐人")
        self.主跟员工输入 = page.get_by_role("textbox", name="* 主跟员工")
        self.跟进销售输入 = page.get_by_role("textbox", name="* 跟进销售")
        self.跟进服务输入 = page.get_by_role("textbox", name="* 跟进服务")

        # 备注和密码
        self.备注输入 = page.get_by_role("textbox", name="备注")
        self.登录密码输入 = page.get_by_role("textbox", name="登录密码")
        self.交易密码输入 = page.get_by_role("textbox", name="交易密码")

        # 历史消费金额
        self.历史消费金额输入 = page.get_by_role("spinbutton", name="历史消费金额 (系统前)")

        # 操作按钮
        self.取消按钮 = page.get_by_role("button", name="取消")
        self.保存按钮 = page.get_by_role("button", name="保存")

    def 选择公历生日(self, year: int, month: int, day: int):
        """选择公历生日"""
        # 点击日期选择框
        self.生日日期选择.click()

        # 处理年份选择
        current_year = int(self.page.locator(".el-date-picker__header-label").nth(0).inner_text().strip().split(" ")[0])
        year_diff = year - current_year
        year_button = self.page.locator(
            ".d-arrow-left.el-picker-panel__icon-btn").first if year_diff < 0 else self.page.locator(
            ".d-arrow-right.el-picker-panel__icon-btn").first
        for _ in range(abs(year_diff)):
            year_button.click()
            self.page.wait_for_timeout(300)

        # 处理月份选择
        current_month = int(
            self.page.locator(".el-date-picker__header-label").nth(1).inner_text().strip().replace("月", ""))
        month_diff = month - current_month
        month_button = self.page.locator(
            ".arrow-left.el-picker-panel__icon-btn") if month_diff < 0 else self.page.locator(
            ".arrow-right.el-picker-panel__icon-btn")
        for _ in range(abs(month_diff)):
            month_button.click()
            self.page.wait_for_timeout(300)

        # 选择日期
        self.page.locator(f".el-date-table__row .el-date-table-cell__text:has-text('{day}')").first.click()
        self.page.wait_for_load_state("networkidle")

    def 填写客户基本信息 (self, 姓名,手机号,生日,来源):
        """填写客户基本信息"""
        self.姓名输入.fill(姓名)
        self.手机号输入.fill(手机号)

        # self.生日日期选择.click()
        # self.等待页面稳定("load")
        # self.page.get_by_text(生日).click()
        # self.生日年月日.fill(生日)

        self.选择公历生日(int(生日.split("-")[0]), int(生日.split("-")[1]), int(生日.split("-")[2]))



        self.page.wait_for_load_state("networkidle")
        self.来源下拉.click()
        self.page.wait_for_load_state("networkidle")
        self.page.get_by_text(来源).click()
        self.page.wait_for_load_state("networkidle")

    def 选择性别 (self, gender):
        """选择性别"""
        self.性别下拉.click()
        self.page.wait_for_load_state("networkidle")
        self.page.get_by_text(gender).click()
        self.page.wait_for_load_state("networkidle")

    def 选择家人知情 (self, 知情):
        """选择消费家人是否知情"""
        if 知情 == "知情":
            self.家人知情知情.click()
        elif 知情 == "不知情":
            self.家人知情不知情.click()
        else:
            self.家人知情不确定.click()
        self.page.wait_for_load_state("networkidle")

    def 选择家人支持 (self, 支持):
        """选择消费家人是否支持"""
        if 支持 == "支持":
            self.家人支持支持.click()
        elif 支持 == "不支持":
            self.家人支持不支持.click()
        else:
            self.家人支持不确定.click()
        self.page.wait_for_load_state("networkidle")

    def 选择员工 (self, 员工类型,员工姓名):
        """选择员工（主跟员工、跟进销售、跟进服务）"""
        if 员工类型 == "主跟员工":
            self.主跟员工输入.click()
        elif 员工类型 == "跟进销售":
            self.跟进销售输入.click()
        elif 员工类型 == "跟进服务":
            self.跟进服务输入.click()
        
        self.page.wait_for_load_state("networkidle")
        self.page.get_by_text(员工姓名).click()
        self.page.wait_for_load_state("networkidle")

    def 填写备注 (self, 备注):
        """填写备注"""
        self.备注输入.fill(备注)
        self.page.wait_for_load_state("networkidle")

    def 点击保存 (self):
        """点击保存按钮"""
        self.保存按钮.click()
        self.page.wait_for_load_state("networkidle")

    def 点击取消 (self):
        """点击取消按钮"""
        self.取消按钮.click()
        self.page.wait_for_load_state("networkidle")

    def 验证在编辑页 (self) -> bool:
        """验证当前在编辑页"""
        self.page.wait_for_url("**/customer/save*")
        return True
