# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: shop_common_components.py
@time: 2026-03-09
@description: 店端通用组件封装 - 基于CDP分析，使用纯locator操作
"""
from playwright.sync_api import Page

from config import logger


class ShopCommonComponents:
    """店端通用组件封装"""

    def __init__(self, page: Page):
        self.page = page

    def 店端_主跟员工选择组件(self, employee_text: str):
        """
        店端主跟员工选择组件（单选）
        弹窗结构：
        - 标题：选择员工
        - 搜索框：input[placeholder="搜索 姓名\\工号"]
        - 表格列：员工姓名、工号、岗位、职称
        - 选择方式：点击行即可选中并关闭弹窗
        
        参考管理端写法：通过文本定位到父级的父级再定位目标元素
        
        :param employee_text: 待选择的员工姓名
        """
        try:
            # 搜索框 - 使用get_by_role定位
            employee_search_input = self.page.get_by_role("textbox", name="搜索 姓名\\工号")
            
            # 选择员工 - 参考管理端写法：通过文本定位到父级的父级再定位目标元素
            # 先找到包含员工姓名的单元格，然后向上找到行元素
            select_employee_option = self.page.get_by_text(employee_text, exact=True).locator("..").locator("..").locator("td").first
            
            # 点击搜索框并输入员工名
            employee_search_input.click()
            employee_search_input.fill(employee_text)
            self.page.wait_for_load_state(state="networkidle")
            self.page.wait_for_timeout(500)
            
            # 点击选择员工
            select_employee_option.click()
            self.page.wait_for_timeout(300)
            
            # 等待弹窗关闭（点击后弹窗会自动关闭）
            self.page.locator('.el-dialog').filter(
                has=self.page.locator('.el-dialog__title:has-text("选择员工")')
            ).wait_for(state="hidden", timeout=5000)
            
            logger.info(f"主跟员工选择成功：{employee_text}")
        except Exception as e:
            logger.error(f"主跟员工选择组件-选择员工失败：{str(e)}")
            raise

    def 店端_多选员工选择组件(self, employee_names: list):
        """
        店端多选员工选择组件（用于跟进销售、跟进服务）
        弹窗结构：
        - 标题：选择跟进销售 / 选择跟进服务
        - 搜索框：input[placeholder="搜索 姓名\\手机号"]
        - 表格列：checkbox、员工姓名、手机、职称、工号
        - 底部显示：已选X名跟进销售
        - 操作：勾选checkbox后点击确认
        
        :param employee_names: 待选择的员工姓名列表
        """
        try:
            # 等待弹窗出现
            dialog = self.page.locator('.el-dialog').filter(
                has=self.page.locator('.el-dialog__title:has-text("选择")')
            )
            dialog.wait_for(state="visible", timeout=5000)
            
            for employee_name in employee_names:
                # 在表格中查找员工行
                employee_row = dialog.locator('.el-table__body tr').filter(
                    has=self.page.locator('text=' + employee_name)
                ).first
                
                # 等待行可见
                employee_row.wait_for(state="visible", timeout=5000)
                
                # 点击行中的checkbox（第一列）
                checkbox = employee_row.locator('.el-checkbox__input, input[type="checkbox"]').first
                if checkbox.count() > 0:
                    checkbox.click()
                else:
                    # 如果没有找到checkbox，直接点击行
                    employee_row.click()
                
                self.page.wait_for_timeout(200)
            
            # 点击确认按钮
            confirm_button = dialog.locator('button:has-text("确认")')
            confirm_button.click()
            
            # 等待弹窗关闭
            dialog.wait_for(state="hidden", timeout=5000)
            
            logger.info(f"多选员工选择成功：{employee_names}")
        except Exception as e:
            logger.error(f"多选员工选择组件-选择员工失败：{str(e)}")
            raise

    def 店端_下拉列表选择组件(self, option_text: str):
        """
        店端下拉列表选择组件
        下拉选项使用el-select-dropdown，选项使用el-select-dropdown__item
        :param option_text: 待选择的选项文本
        """
        try:
            # 等待下拉选项出现
            option = self.page.locator('.el-select-dropdown__item').filter(has_text=option_text)
            option.wait_for(state="visible", timeout=5000)
            option.click()
            
            # 等待下拉框关闭
            self.page.locator('.el-select-dropdown').wait_for(state="hidden", timeout=5000)
            
            logger.info(f"下拉列表选择成功：{option_text}")
        except Exception as e:
            logger.error(f"下拉列表选择组件-选择失败：{str(e)}")
            raise

    def 店端_单选按钮选择组件(self, radio_name: str, group_label: str = None):
        """
        店端单选按钮选择组件
        :param radio_name: 单选按钮的名称（如"知情"、"支持"）
        :param group_label: 单选按钮组的标签（如"消费家人是否知情"），用于精确定位
        """
        try:
            if group_label:
                # 通过组标签和选项名称定位
                radio = self.page.locator('.el-form-item').filter(
                    has=self.page.locator(f'.el-form-item__label:has-text("{group_label}")')
                ).locator('.el-radio').filter(has_text=radio_name)
            else:
                # 直接通过名称定位
                radio = self.page.get_by_role("radio", name=radio_name)
            
            radio.click()
            self.page.wait_for_timeout(300)
            
            logger.info(f"单选按钮选择成功：{radio_name}")
        except Exception as e:
            logger.error(f"单选按钮选择组件-选择失败：{str(e)}")
            raise

    def 店端_日历选择组件(self, year: int, month: int, day: int):
        """
        店端日历选择组件
        复用管理端的日历组件逻辑，因为店端和管理端使用相同的Element UI日期选择器
        :param year: 年份
        :param month: 月份
        :param day: 日期
        """
        try:
            # 等待日期选择器弹窗出现
            date_picker = self.page.locator('.el-date-picker')
            date_picker.wait_for(state="visible", timeout=5000)
            
            # 定位年份和月份选择器
            year_label = date_picker.locator('.el-date-picker__header-label').filter(has_text="年").first
            month_label = date_picker.locator('.el-date-picker__header-label').filter(has_text="月").first
            
            # 获取当前年份和月份
            current_year_text = year_label.inner_text()
            current_month_text = month_label.inner_text()
            
            current_year = int(current_year_text.replace("年", "").strip())
            current_month = int(current_month_text.replace("月", "").strip())
            
            # 计算年份差
            year_diff = year - current_year
            if year_diff != 0:
                year_button = date_picker.get_by_role("button", name="前一年") if year_diff < 0 else date_picker.get_by_role("button", name="后一年")
                for _ in range(abs(year_diff)):
                    year_button.click()
                    self.page.wait_for_timeout(300)
            
            # 计算月份差
            month_diff = month - current_month
            if month_diff != 0:
                month_button = date_picker.get_by_role("button", name="上个月") if month_diff < 0 else date_picker.get_by_role("button", name="下个月")
                for _ in range(abs(month_diff)):
                    month_button.click()
                    self.page.wait_for_timeout(300)
            
            # 选择日期
            day_cell = date_picker.locator('.el-date-table td.available').filter(has_text=str(day)).first
            day_cell.click()
            
            # 等待日期选择器关闭
            date_picker.wait_for(state="hidden", timeout=5000)
            
            logger.info(f"日历选择成功：{year}-{month}-{day}")
        except Exception as e:
            logger.error(f"日历选择组件-选择失败：{str(e)}")
            raise
