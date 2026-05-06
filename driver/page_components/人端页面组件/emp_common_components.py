# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: emp_common_components.py
@time: 2026-04-20 16:27
"""
from typing import Dict

from playwright.sync_api import Page

from config import logger


class EmpCommonComponents:

    def __init__(self, page: Page):
        self.page = page

    def select_in_wheel(self, current_selected_button, target_value: int):
        next_year_button = current_selected_button.locator("+ *")
        prev_year_button = current_selected_button.locator("xpath=/preceding-sibling::*[1]")

        current_value = int(current_selected_button.inner_text().strip())
        _diff = target_value - current_value
        logger.info(f"需要选择：{target_value}，当前：{current_value}，差异：{_diff}")

        if _diff != 0:
            year_button = prev_year_button if _diff < 0 else next_year_button
            for _ in range(abs(_diff)):
                year_button.click()
                self.page.wait_for_timeout(300)

        # 选择结果确认：
        current_value = int(current_selected_button.inner_text().strip())
        return current_value == target_value

    def 人端预约日期选择器(self, year: str, month: str, day: str) -> Dict:
        """移动端选择预约日期
        :param year: 年，如 '2026'
        :param month: 月，如 '04'
        :param day: 日，如 '18'
        :return: {"success": bool, "message": str}
        """
        confirm_button = self.page.get_by_role("button", name="确定")
        try:
            # 确保弹窗存在（等待“确定”按钮出现）
            self.page.get_by_role("button", name="确定").wait_for(state="visible", timeout=5000)

            # 定位三个滚轮容器（根据 class 区分）
            year_wheel = confirm_button.locator("../../..").locator("div.mbsc-sc-whl-w.mbsc-dt-whl-y").first  # 年
            month_wheel = confirm_button.locator("../../..").locator("div.mbsc-sc-whl-w.mbsc-dt-whl-m").first  # 月
            day_wheel = confirm_button.locator("../../..").locator("div.mbsc-sc-whl-w.mbsc-dt-whl-d").first  # 日

            # 选择年

            # 选择年
            current_year_button = year_wheel.locator("div[aria-selected='true']")
            year_ok = self.select_in_wheel(current_year_button, int(year))
            if not year_ok:
                raise Exception(f"年份 '{year}' 未找到")
            logger.info(f"成功选择了年份: {year}")

            # 选择月
            current_month_button = month_wheel.locator("div[aria-selected='true']").nth(1)
            month_ok = self.select_in_wheel(current_month_button, int(month))
            if not month_ok:
                raise Exception(f"月份 '{month}' 未找到")
            logger.info(f"成功选择了月份: {month}")

            # 选择日
            current_day_button = day_wheel.locator("div[aria-selected='true']")
            day_ok = self.select_in_wheel(current_day_button, int(day))
            if not day_ok:
                raise Exception(f"日期 '{day}' 未找到")
            logger.info(f"成功选择了日期: {day}")

            return {"success": True, "message": f"成功选择日期: {year}-{month}-{day}"}

        except Exception as e:
            logger.error(f"选择日期失败: {e}", exc_info=True)
            return {"success": False, "message": str(e)}
