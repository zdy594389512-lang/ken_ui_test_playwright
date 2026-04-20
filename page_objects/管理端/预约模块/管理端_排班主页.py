# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: 管理端_排班主页.py
@time: 2026-04-17
"""
from datetime import date, timedelta

from playwright.sync_api import Locator, expect

from config import logger
from driver.base_page import BasePage


class 管理端排班主页(BasePage):
    """管理端员工排班主页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.员工排班入口 = page.get_by_text("员工排班", exact=True)

    @property
    def 批量排班按钮(self) -> Locator:
        return self.page.get_by_role("button", name="批量排班").or_(
            self.page.get_by_text("批量排班", exact=True)
        ).first

    def _获取排班设置输入框(self):
        candidate_locators = [
            self.page.get_by_text("排班设置", exact=False).locator(
                "xpath=following::input[not(@type='hidden')][1]"
            ).first,
            self.page.get_by_text("排班设置", exact=False).locator(
                "xpath=following::*[@role='combobox'][1]"
            ).first,
            self.page.locator(".el-form-item").filter(
                has=self.page.get_by_text("排班设置", exact=False)
            ).locator("input").first,
        ]

        last_error = None
        for locator in candidate_locators:
            try:
                locator.wait_for(state="visible", timeout=5000)
                return locator
            except Exception as e:
                last_error = e
        raise last_error

    def 进入员工排班页面(self):
        self.员工排班入口.click()
        self.等待页面稳定()

    def 选择排班设置门店(self, shop_name: str):
        input_locator = self._获取排班设置输入框()
        input_locator.click()
        input_locator.fill(shop_name)
        self.page.wait_for_timeout(800)

        option = self.page.get_by_role("option", name=shop_name)
        if option.count() == 0:
            option = self.page.locator(".el-select-dropdown__item").filter(has_text=shop_name).first
        option.click()
        self.等待页面稳定()
        logger.info(f"已选择排班设置门店: {shop_name}")

    def 批量排班(self, employee_names: list[str], shift_name: str = "通班"):
        start_date = date.today()
        end_date = start_date + timedelta(days=30)
        start_text = start_date.strftime("%Y-%m-%d")
        end_text = end_date.strftime("%Y-%m-%d")

        dialog = self.打开批量排班弹窗()
        self._填写日期范围(dialog, start_text, end_text)
        self._选择班次(dialog, shift_name)
        self._选择服务人员(dialog, employee_names)
        self._点击确定(dialog)
        logger.info(
            f"批量排班完成，开始日期: {start_text}，结束日期: {end_text}，班次: {shift_name}，服务人员: {employee_names}"
        )

    def 打开批量排班弹窗(self) -> Locator:
        self.批量排班按钮.wait_for(state="visible", timeout=10000)
        self.批量排班按钮.click()
        dialog = self._获取弹窗("批量排班")
        dialog.wait_for(state="visible", timeout=10000)
        expect(dialog.locator(".el-dialog__title")).to_contain_text("批量排班")
        return dialog

    def 验证在员工排班页面(self) -> bool:
        return self.员工排班入口.count() > 0

    def 验证已选门店(self, shop_name: str) -> bool:
        return self.page.get_by_text(shop_name, exact=False).count() > 0

    def _获取弹窗(self, title_text: str) -> Locator:
        return self.page.locator(".el-dialog").filter(
            has=self.page.locator(f'.el-dialog__title:has-text("{title_text}")')
        ).last

    def _获取日期范围面板(self) -> Locator:
        panel = self.page.locator(".el-picker-panel.el-date-range-picker").last
        panel.wait_for(state="visible", timeout=5000)
        return panel

    def _读取面板年月(self, panel: Locator, calendar_index: int) -> tuple[int, int]:
        header = panel.locator(".el-date-range-picker__header").nth(calendar_index)
        header_text = header.inner_text().replace("年", "-").replace("月", "")
        year_text, month_text = [part.strip() for part in header_text.split("-", 1)]
        return int(year_text), int(month_text)

    def _切换面板到目标月份(self, panel: Locator, calendar_index: int, target_date: date):
        prev_buttons = panel.locator("button.el-picker-panel__icon-btn.el-icon-arrow-left")
        next_buttons = panel.locator("button.el-picker-panel__icon-btn.el-icon-arrow-right")
        prev_year_buttons = panel.locator("button.el-picker-panel__icon-btn.el-icon-d-arrow-left")
        next_year_buttons = panel.locator("button.el-picker-panel__icon-btn.el-icon-d-arrow-right")

        for _ in range(24):
            current_year, current_month = self._读取面板年月(panel, calendar_index)
            if (current_year, current_month) == (target_date.year, target_date.month):
                return

            current_total = current_year * 12 + current_month
            target_total = target_date.year * 12 + target_date.month

            if target_total < current_total:
                if target_date.year < current_year and prev_year_buttons.count() > calendar_index:
                    prev_year_buttons.nth(calendar_index).click()
                else:
                    prev_buttons.nth(calendar_index).click()
            else:
                if target_date.year > current_year and next_year_buttons.count() > calendar_index:
                    next_year_buttons.nth(calendar_index).click()
                else:
                    next_buttons.nth(calendar_index).click()
            self.page.wait_for_timeout(200)

        raise AssertionError(f"日期面板未切换到目标月份: {target_date}")

    def _点击面板日期(self, panel: Locator, calendar_index: int, target_date: date):
        table = panel.locator("table.el-date-table").nth(calendar_index)
        day_cell = table.locator("td.available").filter(has_text=str(target_date.day)).first
        day_cell.wait_for(state="visible", timeout=5000)
        day_cell.click()
        self.page.wait_for_timeout(300)

    def _通过日期面板选择范围(self, start_input: Locator, start_date: date, end_date: date):
        start_input.click()
        panel = self._获取日期范围面板()
        self._切换面板到目标月份(panel, 0, start_date)
        self._点击面板日期(panel, 0, start_date)
        self._切换面板到目标月份(panel, 1, end_date)
        self._点击面板日期(panel, 1, end_date)

        try:
            panel.wait_for(state="hidden", timeout=5000)
        except Exception:
            confirm_button = panel.get_by_role("button", name="确定")
            if confirm_button.count() > 0:
                confirm_button.click()
                panel.wait_for(state="hidden", timeout=5000)

    def _填写日期范围(self, dialog: Locator, start_text: str, end_text: str):
        start_input = dialog.get_by_placeholder("开始日期")
        end_input = dialog.get_by_placeholder("结束日期")

        if start_input.count() == 0 or end_input.count() == 0:
            inputs = dialog.locator("input")
            if inputs.count() < 2:
                raise AssertionError("批量排班日期范围输入框不足 2 个")
            start_input = inputs.nth(0)
            end_input = inputs.nth(1)

        start_date = date.fromisoformat(start_text)
        end_date = date.fromisoformat(end_text)
        self._通过日期面板选择范围(start_input, start_date, end_date)
        expect(start_input).to_have_value(start_text)
        expect(end_input).to_have_value(end_text)

    def _选择班次(self, dialog: Locator, shift_name: str):
        shift_button = dialog.get_by_role("button", name=shift_name)
        if shift_button.count() == 0:
            shift_button = dialog.get_by_text(shift_name, exact=True).first
        shift_button.wait_for(state="visible", timeout=5000)
        shift_button.click()
        self.page.wait_for_timeout(300)
        logger.info(f"已选择班次: {shift_name}")

    def _选择服务人员(self, dialog: Locator, employee_names: list[str]):
        selected_count = dialog.get_by_text("已选(", exact=False).first

        for index, employee_name in enumerate(employee_names, start=1):
            employee_text = dialog.get_by_text(employee_name, exact=True).first
            employee_text.wait_for(state="visible", timeout=5000)
            employee_text.scroll_into_view_if_needed()

            candidate_checkboxes = [
                employee_text.locator(
                    "xpath=ancestor::tr[1]//span[contains(@class,'el-checkbox__inner')]"
                ).first,
                employee_text.locator(
                    "xpath=preceding::span[contains(@class,'el-checkbox__inner')][1]"
                ).first,
                employee_text.locator(
                    "xpath=ancestor::*[self::div or self::label or self::li][1]//span[contains(@class,'el-checkbox__inner')]"
                ).first,
            ]

            clicked = False
            for checkbox in candidate_checkboxes:
                try:
                    if checkbox.count() > 0:
                        checkbox.wait_for(state="visible", timeout=1500)
                        checkbox.click(force=True)
                        clicked = True
                        break
                except Exception:
                    continue

            if not clicked:
                employee_text.click(force=True)

            self.page.wait_for_timeout(400)
            if selected_count.count() > 0:
                expect(selected_count).to_contain_text(f"已选({index})")

        logger.info(f"已选择服务人员: {employee_names}")

    def _点击确定(self, dialog: Locator):
        confirm_button = dialog.get_by_role("button", name="确定")
        if confirm_button.count() == 0:
            confirm_button = dialog.locator('button:has-text("确定")').first
        confirm_button.click()
        self.page.wait_for_timeout(500)

        tip_dialog = self.page.locator(".el-message-box").filter(
            has=self.page.locator('.el-message-box__title:has-text("提示")')
        )
        if tip_dialog.count() > 0 and tip_dialog.first.is_visible():
            second_confirm = tip_dialog.get_by_role("button", name="确定")
            if second_confirm.count() == 0:
                second_confirm = tip_dialog.locator('button:has-text("确定")').last
            second_confirm.click()
            tip_dialog.wait_for(state="hidden", timeout=5000)

        dialog.wait_for(state="hidden", timeout=10000)
        self.等待页面稳定()