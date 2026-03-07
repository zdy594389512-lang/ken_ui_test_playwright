# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: manager_common_components.py
@time: 2026-03-06 14:21
"""
from playwright.sync_api import Page

from config import logger


class ManagerCommonComponents:

    def __init__(self, page: Page):
        self.page = page

    def 管理端_日历选择组件(self, year, month, day):
        """
        日历组件
        :param year:
        :param month:
        :param day:
        :param page: playwright的page对象
        """
        # 定位日历展示的当前年份选择器
        current_year_locator = self.page.locator(".el-date-picker__header-label").filter(has_text="年").nth(1)

        # 定位日历展示的当前月份选择器
        month_locator = self.page.locator(".el-date-picker__header-label").filter(has_text="月").nth(1)

        # 处理年份选择
        current_year = int(current_year_locator.inner_text().strip().split(" ")[0])
        year_diff = year - current_year

        # 处理月份选择
        current_month = int(month_locator.inner_text().strip().replace("月", ""))
        month_diff = month - current_month

        if year_diff != 0:
            logger.info(f"需要选择的年份：{year}，当前年份：{current_year}，差异：{year_diff}")
            year_button = self.page.get_by_role("button", name="前一年") if year_diff < 0 else self.page.get_by_role(
                "button", name="后一年")
            for _ in range(abs(year_diff)):
                year_button.click()
                self.page.wait_for_timeout(300)

        if month_diff != 0:
            logger.info(f"需要选择的月份：{month}，当前月份：{current_month}，差异：{month_diff}")
            month_button = self.page.get_by_role("button", name="上个月") if month_diff < 0 else self.page.get_by_role(
                "button", name="下个月")
            for _ in range(abs(month_diff)):
                month_button.click()
                self.page.wait_for_timeout(300)

        # 选择日期
        day_locator = current_year_locator.locator("..").locator("..").locator(".available").get_by_text(f"{str(day)}",
                                                                                                         exact=True)
        day_locator.first.click()

    def 管理端_下拉列表待选择组件(self, option_text: str):
        """
        下拉列表待选择组件
        :param dropdown_selector: 下拉列表选择器
        :param option_text: 待选择的选项文本
        """
        self.page.get_by_role("option", name=option_text).click()

    def 管理端_门店选择组件(self, shop_text: str):
        """
        门店选择组件
        :param shop_text: 待选择的门店文本
        """
        shop_search_input = self.page.get_by_role("textbox", name="请输入组织名称、编号")
        select_shop_option = self.page.get_by_label("选择组织").get_by_text(shop_text, exact=True)

        # 点击搜索框
        shop_search_input.click()

        # 输入门店名
        try:
            shop_search_input.fill(shop_text)
            select_shop_option.click()
        except Exception as e:
            logger.error(f"门店选择组件-选择门店失败：{str(e)}")
            raise

    def 管理端_跟进销售_服务_员工_选择组件(self, employee_text: str):
        """
        员工选择组件
        :param employee_text: 待选择的员工文本
        """
        employee_search_input = self.page.get_by_role("textbox", name="搜索 姓名\\手机号")
        select_employee_option = self.page.get_by_text(employee_text).locator("..").locator("..").locator("span").nth(0)
        # close_dialog_button = self.page.get_by_role("button", name="关闭此对话框")
        confirm_button = self.page.get_by_role("button", name="确认")

        # 点击搜索框
        employee_search_input.click()

        try:
            # 输入员工名（按门店查接口）
            employee_search_input.fill(employee_text)
            self.page.wait_for_load_state(state="networkidle")
            self.page.wait_for_timeout(300)
            # 点击勾选
            select_employee_option.click()
            self.page.wait_for_timeout(300)
            # 点击确认按钮
            confirm_button.click()
            self.page.wait_for_timeout(300)
            # 网络稳定交给外面处理
        except Exception as e:
            logger.error(f"员工选择组件-选择员工失败：{str(e)}")
            raise

    def 管理端_主跟员工_选择组件_ori(self, employee_text: str):
        """
        员工选择组件
        :param employee_text: 待选择的员工文本
        """
        employee_search_input = self.page.get_by_role("textbox", name="搜索 姓名\\工号")
        # select_employee_option = self.page.get_by_role("cell", name=employee_text, exact=True)
        select_employee_option = self.page.get_by_text(employee_text).locator("..").locator("..").locator("span").nth(0)
        close_dialog_button = self.page.get_by_role("button", name="关闭此对话框")

        # 点击搜索框
        employee_search_input.click()

        try:
            # 输入员工名（按门店查接口）
            employee_search_input.fill(employee_text)
            self.page.wait_for_load_state(state="networkidle")
            self.page.wait_for_timeout(300)
            # 点击勾选
            select_employee_option.click()
            self.page.wait_for_timeout(300)
            # 点击关闭对话框
            close_dialog_button.click()
            self.page.wait_for_timeout(300)
            # 网络稳定交给外面处理
        except Exception as e:
            logger.error(f"员工选择组件-选择员工失败：{str(e)}")
            raise

    def 管理端_跟进销售_服务_员工_选择组件_ori(self, employee_text: str):
        """
        跟进销售-服务-员工选择组件
        :param employee_text: 待选择的员工文本
        """
        employee_search_input = self.page.get_by_role("textbox", name="搜索 姓名\\手机号")
        select_employee_option = self.page.get_by_text(employee_text, exact=True)
        # 点击搜索框
        employee_search_input.click()

        # 输入员工名
        try:
            employee_search_input.fill(employee_text)
            self.page.wait_for_load_state(state="networkidle")
            self.page.wait_for_timeout(300)
            select_employee_option.click()
            # 网络稳定交给外面处理
        except Exception as e:
            logger.error(f"跟进销售-服务-员工选择组件-选择员工失败：{str(e)}")
            raise

    def 管理端_主跟员工_选择组件(self, employee_text: str):
        """
        跟进销售-服务-员工选择组件
        :param employee_text: 待选择的员工文本
        """
        employee_search_input = self.page.get_by_role("textbox", name="搜索 姓名\\工号")
        select_employee_option = self.page.get_by_text(employee_text, exact=True)
        # 点击搜索框
        employee_search_input.click()

        # 输入员工名
        try:
            employee_search_input.fill(employee_text)
            self.page.wait_for_load_state(state="networkidle")
            self.page.wait_for_timeout(300)
            select_employee_option.click()
            self.page.wait_for_timeout(200)
            # 网络稳定交给外面处理
        except Exception as e:
            logger.error(f"跟进销售-服务-员工选择组件-选择员工失败：{str(e)}")
            raise
