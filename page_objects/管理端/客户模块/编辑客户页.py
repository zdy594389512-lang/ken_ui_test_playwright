# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 编辑客户页.py
@time: 2026-03-04
"""
from config import logger
from driver.base_page import BasePage


class 编辑客户页(BasePage):
    """编辑客户页（也用于新增客户）"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 基本信息
        self.门店输入 = page.get_by_role("textbox", name="门店")
        self.姓名输入 = page.get_by_role("textbox", name="请输入姓名")
        self.性别下拉 = page.get_by_label("姓名", exact=True).get_by_text("性别", exact=True)
        # self.国家地区下拉 = page.get_by_role("combobox", name="中国大陆")
        self.手机号输入 = page.locator("text=手机").locator("..//div").get_by_placeholder("请输入")

        # 生日
        # self.生日类型下拉 = page.locator("label").filter(has_text="生日").locator("..").locator(".el-select").first
        self.生日日期选择 = page.get_by_role("combobox", name="请选择公历生日")
        # self.生日年月日 = page.get_by_text("生日", exact=True).locator("..//div").locator("..//input").nth(1)

        # 客户来源
        self.来源下拉 = page.get_by_text("来源", exact=True).locator("..").get_by_text("请选择", exact=True)

        # 卡号
        self.卡号输入 = page.get_by_role("textbox", name="卡号")

        # 家人态度
        self.家人知情_知情 = page.get_by_text("消费家人是否知情").locator("..").get_by_text("知情", exact=True)
        self.家人知情_不知情 = page.get_by_text("消费家人是否知情").locator("..").get_by_text("不知情", exact=True)
        self.家人知情_不确定 = page.get_by_text("消费家人是否知情").locator("..").get_by_text("不确定", exact=True)

        self.家人支持_支持 = page.get_by_text("家人是否支持").locator("..").get_by_text("支持", exact=True)
        self.家人支持_不支持 = page.get_by_text("家人是否支持").locator("..").get_by_text("不支持", exact=True)
        self.家人支持_不确定 = page.get_by_text("家人是否支持").locator("..").get_by_text("不确定", exact=True)

        # 员工选择
        self.推荐人输入 = page.get_by_text("推荐人▶").get_by_role("textbox", name="推荐人")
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
        self.等待页面稳定()
        # 选择日历
        self.manager_common_components.管理端_日历选择组件(year, month, day)
        self.等待页面稳定()

    def 填写客户基本信息(self, 姓名, 手机号, 生日, 来源):
        """填写客户基本信息"""
        self.姓名输入.fill(姓名)
        self.手机号输入.fill(手机号)
        self.选择公历生日(int(生日.split("-")[0]), int(生日.split("-")[1]), int(生日.split("-")[2]))
        self.来源下拉.click()
        self.manager_common_components.管理端_下拉列表待选择组件(来源)
        self.等待页面稳定()

    def 选择门店(self, 门店):
        self.门店输入.click()
        self.等待页面稳定()
        self.manager_common_components.管理端_门店选择组件(门店)
        self.等待页面稳定()

    def 选择性别(self, gender):
        """选择性别"""
        self.性别下拉.click()
        self.page.get_by_text(gender).click()
        self.等待页面稳定()

    def 选择家人知情(self, 知情):
        """选择消费家人是否知情"""
        if 知情 == "知情":
            self.家人知情_知情.click()
        elif 知情 == "不知情":
            self.家人知情_不知情.click()
        else:
            self.家人知情_不确定.click()
        self.等待页面稳定()

    def 选择家人支持(self, 支持):
        """选择消费家人是否支持"""
        if 支持 == "支持":
            self.家人支持_支持.click()
        elif 支持 == "不支持":
            self.家人支持_不支持.click()
        else:
            self.家人支持_不确定.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(300)

    def 选择员工(self, 员工类型, 员工姓名):
        """选择员工（主跟员工、跟进销售、跟进服务）"""
        if 员工类型 == "主跟员工":
            logger.info(f"选择主跟员工：{员工姓名}")
            self.主跟员工输入.click()
            self.等待页面稳定()
            self.manager_common_components.管理端_主跟员工_选择组件(员工姓名)
        elif 员工类型 == "跟进销售":
            logger.info(f"选择跟进销售：{员工姓名}")
            self.跟进销售输入.click()
            self.等待页面稳定()
            self.manager_common_components.管理端_跟进销售_服务_员工_选择组件(员工姓名)
        elif 员工类型 == "跟进服务":
            logger.info(f"选择跟进服务：{员工姓名}")
            self.跟进服务输入.click()
            self.等待页面稳定()
            self.manager_common_components.管理端_跟进销售_服务_员工_选择组件(员工姓名)

        self.等待页面稳定()
        self.page.wait_for_timeout(300)

    def 填写备注(self, 备注):
        """填写备注"""
        self.备注输入.fill(备注)
        self.page.wait_for_load_state("networkidle")

    def 点击保存(self):
        """点击保存按钮"""
        self.保存按钮.click()
        self.page.wait_for_load_state("networkidle")

    def 点击取消(self):
        """点击取消按钮"""
        self.取消按钮.click()
        self.page.wait_for_load_state("networkidle")

    def 验证在编辑页(self) -> bool:
        """验证当前在编辑页"""
        self.page.wait_for_url("**/customer/save*")
        return True
