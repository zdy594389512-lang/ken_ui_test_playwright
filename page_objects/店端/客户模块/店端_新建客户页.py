# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 店端_新建客户页.py
@time: 2026-03-09
@description: 店端新建客户页 - 使用店端通用组件
"""
from config import logger
from driver.base_page import BasePage


class 店端新建客户页(BasePage):
    """店端新建客户页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # ========== 元素定位器（按功能区域分组） ==========

        # 基本信息区域
        self.姓名输入 = page.get_by_role("textbox", name="请输入姓名")
        # 使用父元素定位性别下拉框，避免使用nth索引
        self.性别下拉 = page.locator('.el-form-item').filter(
            has=page.locator('.el-form-item__label:has-text("姓名")')
        ).locator('.el-select').first
        self.国家代码下拉 = page.locator(".el-select").nth(1)
        self.手机号输入 = page.locator("text=手机").locator("..").get_by_placeholder("请输入")

        # 生日区域
        self.历法下拉 = page.locator(".el-select").nth(2)
        self.生日日期选择 = page.get_by_role("combobox", name="请选择公历生日")

        # 来源区域 - 使用父元素定位，避免placeholder拦截点击
        self.来源下拉 = page.locator('.el-form-item').filter(
            has=page.locator('.el-form-item__label:has-text("来源")')
        ).locator('.el-select')

        # 卡号区域
        self.卡号输入 = page.get_by_role("textbox", name="卡号")

        # 家人态度区域 - 使用父元素定位radio组，然后通过label文本点击（使用精确匹配）
        # 消费家人是否知情 - 点击label而不是radio input
        知情区域 = page.locator('.el-form-item').filter(has=page.locator('.el-form-item__label:has-text("消费家人是否知情")'))
        self.家人知情_知情 = 知情区域.get_by_text("知情", exact=True)
        self.家人知情_不知情 = 知情区域.get_by_text("不知情", exact=True)
        self.家人知情_不确定 = 知情区域.get_by_text("不确定", exact=True)

        # 消费家人是否支持 - 点击label而不是radio input
        支持区域 = page.locator('.el-form-item').filter(has=page.locator('.el-form-item__label:has-text("消费家人是否支持")'))
        self.家人支持_支持 = 支持区域.get_by_text("支持", exact=True)
        self.家人支持_不支持 = 支持区域.get_by_text("不支持", exact=True)
        self.家人支持_不确定 = 支持区域.get_by_text("不确定", exact=True)

        # 员工选择区域
        self.推荐人输入 = page.get_by_role("textbox", name="推荐人")
        self.主跟员工输入 = page.get_by_role("textbox", name="* 主跟员工")
        self.跟进销售输入 = page.get_by_role("textbox", name="* 跟进销售")
        self.跟进服务输入 = page.get_by_role("textbox", name="* 跟进服务")

        # 备注区域
        self.备注输入 = page.get_by_role("textbox", name="备注")

        # 操作按钮区域
        self.取消按钮 = page.get_by_role("button", name="取消")
        self.保存按钮 = page.get_by_role("button", name="保存")

    # ========== 原子操作 ==========

    def 输入姓名(self, 姓名: str):
        """输入姓名"""
        self.姓名输入.fill(姓名)

    def 填写姓名(self, 姓名: str):
        """填写姓名（复合操作）"""
        self.输入姓名(姓名)
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 点击性别下拉(self):
        """点击性别下拉框"""
        self.性别下拉.click()

    def 选择性别选项(self, 性别: str):
        """选择性别选项"""
        # 使用下拉框选项的特定定位器，避免匹配到多个元素
        self.page.locator('.el-select-dropdown__item').filter(has_text=性别).click()

    def 输入手机号(self, 手机号: str):
        """输入手机号"""
        self.手机号输入.fill(手机号)

    def 填写手机号(self, 手机号: str):
        """填写手机号（复合操作）"""
        self.输入手机号(手机号)
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 点击生日日期选择框(self):
        """点击生日日期选择框"""
        self.生日日期选择.click()

    def 点击来源下拉(self):
        """点击来源下拉框"""
        self.来源下拉.click()

    def 选择来源选项(self, 来源: str):
        """选择来源选项"""
        # 使用下拉框选项的特定定位器，避免匹配到多个元素
        self.page.locator('.el-select-dropdown__item').filter(has_text=来源).click()

    def 点击主跟员工输入框(self):
        """点击主跟员工输入框"""
        self.主跟员工输入.click()

    def 点击跟进销售输入框(self):
        """点击跟进销售输入框"""
        self.跟进销售输入.click()

    def 点击跟进服务输入框(self):
        """点击跟进服务输入框"""
        self.跟进服务输入.click()

    def 点击确认按钮(self):
        """点击确认按钮"""
        self.page.get_by_role("button", name="确认").click()

    def 输入备注(self, 备注: str):
        """输入备注"""
        self.备注输入.fill(备注)

    def 点击保存按钮(self):
        """点击保存按钮"""
        self.保存按钮.click()

    def 点击取消按钮(self):
        """点击取消按钮"""
        self.取消按钮.click()

    # ========== 复合操作（操作+等待） ==========

    def 选择性别(self, 性别: str):
        """选择性别（包含等待）"""
        self.点击性别下拉()
        self.选择性别选项(性别)
        self.等待页面稳定()

    def 选择公历生日(self, year: int, month: int, day: int):
        """选择公历生日（包含等待）"""
        self.点击生日日期选择框()
        self.等待页面稳定()
        # 使用管理端日历组件（通用组件）
        self.manager_common_components.管理端_日历选择组件(year, month, day)
        self.等待页面稳定()

    def 选择来源(self, 来源: str):
        """选择客户来源（包含等待）"""
        self.点击来源下拉()
        self.等待页面稳定()
        self.选择来源选项(来源)
        self.等待页面稳定()

    def 选择家人知情(self, 知情: str):
        """选择消费家人是否知情（包含等待）"""
        if 知情 == "知情":
            self.家人知情_知情.click()
        elif 知情 == "不知情":
            self.家人知情_不知情.click()
        else:
            self.家人知情_不确定.click()
        self.等待页面稳定()

    def 选择家人支持(self, 支持: str):
        """选择消费家人是否支持（包含等待）"""
        if 支持 == "支持":
            self.家人支持_支持.click()
        elif 支持 == "不支持":
            self.家人支持_不支持.click()
        else:
            self.家人支持_不确定.click()
        self.等待页面稳定()

    def 选择主跟员工(self, 员工姓名: str):
        """选择主跟员工（使用店端组件）"""
        logger.info(f"选择主跟员工：{员工姓名}")
        self.点击主跟员工输入框()
        self.等待页面稳定()
        # 使用店端组件
        self.shop_common_components.店端_主跟员工选择组件(员工姓名)
        self.等待页面稳定()

    def 选择跟进销售(self, 员工姓名: str):
        """选择跟进销售（使用店端组件）"""
        logger.info(f"选择跟进销售：{员工姓名}")
        self.点击跟进销售输入框()
        self.等待页面稳定()
        # 使用店端组件（组件内部已包含确认按钮点击）
        self.shop_common_components.店端_多选员工选择组件([员工姓名])
        self.等待页面稳定()

    def 选择跟进服务(self, 员工姓名: str):
        """选择跟进服务（使用店端组件）"""
        logger.info(f"选择跟进服务：{员工姓名}")
        self.点击跟进服务输入框()
        self.等待页面稳定()
        # 使用店端组件（组件内部已包含确认按钮点击）
        self.shop_common_components.店端_多选员工选择组件([员工姓名])
        self.等待页面稳定()

    def 填写备注(self, 备注: str):
        """填写备注（包含等待）"""
        self.输入备注(备注)
        self.等待页面稳定()

    def 点击保存(self):
        """点击保存（包含等待页面加载）"""
        self.点击保存按钮()
        # 等待网络请求完成，给页面跳转时间
        self.page.wait_for_load_state("networkidle")
        # 额外等待一下确保页面跳转完成
        self.page.wait_for_timeout(2000)

    def 点击取消(self):
        """点击取消（包含等待页面加载）"""
        self.点击取消按钮()
        self.page.wait_for_load_state("networkidle")

    # ========== 数据获取 ==========

    def 验证在新建客户页(self) -> bool:
        """验证当前在新建客户页面"""
        return "/customer/save" in self.page.url and self.保存按钮.is_visible()
