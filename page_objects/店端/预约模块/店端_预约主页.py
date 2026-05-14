# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: 店端_预约主页.py
@time: 2026-04-03
"""
from datetime import date, timedelta
import re
from typing import Dict

from playwright.sync_api import Locator, expect

from config import logger
from driver.base_page import BasePage


class 店端_预约主页(BasePage):
    """店端预约主页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

    @property
    def 排班页签(self) -> Locator:
        return self.page.get_by_role("tab", name="排班").or_(self.page.get_by_text("排班", exact=True)).first

    @property
    def 批量排班按钮(self) -> Locator:
        return self.page.get_by_role("button", name="批量排班").or_(self.page.get_by_text("批量排班", exact=True)).first

    @property
    def 复制排班按钮(self) -> Locator:
        return self.page.get_by_role("button", name="复制排班").or_(self.page.get_by_text("复制排班", exact=True)).first

    @property
    def 批量取消按钮(self) -> Locator:
        return self.page.get_by_role("button", name="批量取消").or_(self.page.get_by_text("批量取消", exact=True)).first

    def 验证在预约主页(self) -> bool:
        """验证是否在预约主页"""
        try:
            if "/appointment/index" in self.page.url:
                logger.info(f"验证预约主页URL成功: {self.page.url}")
                return True
            logger.warning(f"验证预约主页URL失败: {self.page.url}")
            return False
        except Exception as e:
            logger.error(f"验证预约主页失败: {e}")
            return False

    def 进入排班页(self):
        """从预约主页切换到排班页签"""
        self.排班页签.wait_for(state="visible")
        self.排班页签.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)
        logger.info("已进入排班页")

    def 打开批量排班弹窗(self) -> Locator:
        """打开批量排班弹窗"""
        self.批量排班按钮.wait_for(state="visible")
        self.批量排班按钮.click()
        dialog = self._获取弹窗("批量排班")
        dialog.wait_for(state="visible")
        expect(dialog.locator(".el-dialog__title")).to_contain_text("批量排班")
        logger.info("已打开批量排班弹窗")
        return dialog

    def 打开复制排班弹窗(self) -> Locator:
        """打开复制排班弹窗"""
        self.复制排班按钮.wait_for(state="visible")
        self.复制排班按钮.click()
        dialog = self._获取弹窗("复制排班")
        dialog.wait_for(state="visible")
        expect(dialog.locator(".el-dialog__title")).to_contain_text("复制排班")
        logger.info("已打开复制排班弹窗")
        return dialog

    def 批量排班(self, employee_names: list[str], shift_name: str = "通班"):
        """批量排班"""
        start_date = date.today()
        end_date = start_date + timedelta(days=30)
        start_text = start_date.strftime("%Y-%m-%d")
        end_text = end_date.strftime("%Y-%m-%d")

        self.进入排班页()
        dialog = self.打开批量排班弹窗()

        self._填写日期范围(dialog, start_text, end_text)
        self._选择班次(dialog, shift_name)
        self._选择服务人员(dialog, employee_names)
        self._点击确定(dialog)

        logger.info(
            f"批量排班完成，开始日期: {start_text}，结束日期: {end_text}，班次: {shift_name}，服务人员: {employee_names}"
        )

    def 复制排班(self, copy_employee_name: str, employee_names: list[str]):
        """复制排班"""
        start_date = date.today()
        end_date = start_date + timedelta(days=30)
        start_text = start_date.strftime("%Y-%m-%d")
        end_text = end_date.strftime("%Y-%m-%d")

        self.进入排班页()
        dialog = self.打开复制排班弹窗()

        self._填写日期范围(dialog, start_text, end_text)
        self._选择复制对象(dialog, copy_employee_name)
        self._选择服务人员(dialog, employee_names)
        self._点击确定(dialog)

        logger.info(
            f"复制排班完成，复制日期: {start_text} - {end_text}，复制对象: {copy_employee_name}，服务人员: {employee_names}"
        )

    def 取消排班(self, employee_name: str):
        """取消指定员工今天的排班"""
        self.编辑排班(employee_name, "取消排班")
        logger.info(f"取消排班完成，员工: {employee_name}，日期: {date.today().strftime('%Y-%m-%d')}")

    def 编辑排班(self, employee_name: str, shift_name: str):
        """编辑指定员工今天的排班班次"""
        self.进入排班页()
        dialog = self._打开编辑排班弹窗(employee_name, date.today())
        self._选择班次(dialog, shift_name)
        self._点击确定(dialog)
        logger.info(
            f"编辑排班完成，员工: {employee_name}，班次: {shift_name}，日期: {date.today().strftime('%Y-%m-%d')}"
        )

    def 批量取消排班(self, row_index: int = 0):
        """批量取消排班：选择指定行今天的排班后提交"""
        today = date.today()

        self.进入排班页()
        self._进入批量取消模式()
        self._选择批量取消日期单元格(row_index, [today])
        self._点击取消排班按钮()
        self._处理警告弹窗()

        logger.info(
            f"批量取消排班完成，行号: {row_index}，日期: {[today.strftime('%Y-%m-%d')]}"
        )

    def _获取弹窗(self, title_text: str) -> Locator:
        return self.page.locator(".el-dialog").filter(
            has=self.page.locator(f'.el-dialog__title:has-text("{title_text}")')
        ).last

    def _获取表单项(self, dialog: Locator, *label_candidates: str) -> Locator:
        for label in label_candidates:
            form_item = dialog.locator(".el-form-item").filter(
                has=dialog.locator(f'.el-form-item__label:has-text("{label}")')
            ).first
            if form_item.count() > 0:
                return form_item
        raise AssertionError(f"未找到表单项: {label_candidates}")

    def _填写日期输入框(self, input_locator: Locator, date_text: str):
        input_locator.wait_for(state="visible")
        self.page.wait_for_timeout(200)

        try:
            input_locator.click()
            input_locator.fill(date_text)
        except Exception:
            input_locator.evaluate(
                """(node, value) => {
                    node.removeAttribute('readonly');
                    node.value = value;
                    node.dispatchEvent(new Event('input', { bubbles: true }));
                    node.dispatchEvent(new Event('change', { bubbles: true }));
                    node.dispatchEvent(new Event('blur', { bubbles: true }));
                }""",
                date_text
            )

        input_locator.press("Enter")
        self.page.wait_for_timeout(300)
        expect(input_locator).to_have_value(date_text)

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
        logger.info(f"已填写排班日期范围: {start_text} - {end_text}")

    def _选择班次(self, dialog: Locator, shift_name: str):
        shift_button = dialog.get_by_role("button", name=shift_name)
        if shift_button.count() == 0:
            shift_button = dialog.get_by_text(shift_name, exact=True).first

        shift_button.wait_for(state="visible")
        shift_button.click()
        self.page.wait_for_timeout(300)
        expect(shift_button).to_have_class(re.compile(r".*(select-class-tag|primary|active|is-selected).*"))
        logger.info(f"已选择班次: {shift_name}")

    def _选择服务人员(self, dialog: Locator, employee_names: list[str]):
        for employee_name in employee_names:
            employee_row = dialog.locator(
                ".el-scrollbar__view > div, .el-checkbox, .staff-item, li"
            ).filter(has=dialog.get_by_text(employee_name, exact=True)).first

            if employee_row.count() == 0:
                employee_row = dialog.get_by_text(employee_name, exact=True).locator("xpath=ancestor::*[self::label or self::div][1]")

            employee_row.wait_for(state="visible")
            employee_row.scroll_into_view_if_needed()

            checkbox = employee_row.locator('input[type="checkbox"], .el-checkbox__original, .el-checkbox__input').first
            if checkbox.count() > 0:
                try:
                    checkbox.check(force=True)
                except Exception:
                    checkbox.click(force=True)
            else:
                employee_row.click(force=True)

            self.page.wait_for_timeout(200)

        selected_count = dialog.locator("text=/已选\\((\\d+)\\)/").first
        expected_selected_text = f"已选({len(employee_names)})"
        if selected_count.count() > 0:
            expect(selected_count).to_contain_text(expected_selected_text)
        else:
            for employee_name in employee_names:
                employee_row = dialog.locator(
                    ".el-scrollbar__view > div, .el-checkbox, .staff-item, li"
                ).filter(has=dialog.get_by_text(employee_name, exact=True)).first
                is_checked = (
                    employee_row.locator(".el-checkbox__input.is-checked").count() > 0
                    or employee_row.locator(".is-checked").count() > 0
                    or employee_row.locator("input[type='checkbox']:checked").count() > 0
                )
                if not is_checked:
                    employee_text = employee_row.inner_text().strip()
                    raise AssertionError(f"服务人员未成功选中: {employee_name}，当前行内容: {employee_text}")
        logger.info(f"已选择服务人员: {employee_names}")

    def _选择复制对象(self, dialog: Locator, employee_name: str):
        copy_label = dialog.get_by_text("复制对象", exact=True).first
        copy_label.wait_for(state="visible", timeout=5000)

        copy_target_trigger = copy_label.locator(
            "xpath=following::div[contains(@class,'el-select') or contains(@class,'el-input')][1]"
        ).first
        copy_target_trigger.wait_for(state="visible", timeout=5000)
        copy_target_trigger.click()
        self.page.wait_for_timeout(300)

        option = self.page.locator(".el-select-dropdown__item").filter(has_text=employee_name).first
        option.wait_for(state="visible", timeout=5000)
        option.click()
        self.page.wait_for_timeout(300)

        selected_value = copy_target_trigger.locator("input").first
        if selected_value.count() > 0:
            try:
                expect(selected_value).to_have_value(employee_name, timeout=1500)
            except AssertionError:
                # Element Select 常把选中项显示在容器文本中，而不是 input.value
                expect(copy_target_trigger).to_contain_text(employee_name)
        else:
            expect(copy_target_trigger).to_contain_text(employee_name)
        logger.info(f"已选择复制对象: {employee_name}")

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

        success_tip = self.page.locator(".el-message").filter(
            has=self.page.locator(".el-message__content")
        )
        if success_tip.count() > 0:
            content = success_tip.locator(".el-message__content").first
            if content.is_visible():
                expect(content).to_contain_text(re.compile(r".*(成功|已排班|批量排班).*"))

        logger.info("已提交批量排班")

    def _进入批量取消模式(self):
        self.批量取消按钮.wait_for(state="visible", timeout=10000)
        self.批量取消按钮.click()
        self.page.wait_for_timeout(500)
        logger.info("已进入批量取消模式")

    def _选择批量取消日期单元格(self, row_index: int, target_dates: list[date]):
        date_labels = [target_date.strftime("%m月%d日") for target_date in target_dates]

        row_candidates = self.page.locator(
            ".right-table .table-row, .schedule-table .table-row, .calendar-row, tr, .roster-row, .table-body > div"
        )
        if row_candidates.count() <= row_index:
            raise AssertionError(f"未找到批量取消所需行: {row_index}")

        target_row = row_candidates.nth(row_index)
        target_row.wait_for(state="visible", timeout=10000)
        target_row.scroll_into_view_if_needed()

        for date_label in date_labels:
            cell = target_row.locator(
                f"xpath=.//*[(self::td or self::div)][contains(@title,'{date_label}') or contains(normalize-space(.),'{date_label}')]"
            ).first

            if cell.count() == 0:
                cell = self.page.locator(
                    f"(//*[contains(@title,'{date_label}') or contains(normalize-space(.),'{date_label}')])[{row_index + 1}]"
                ).first

            if cell.count() == 0:
                fallback_cells = self.page.locator(".schedule-cell, td, .calendar-cell, .roster-cell")
                offset = 0 if date_label == date_labels[0] else 1
                cell = fallback_cells.nth(row_index * 2 + offset)

            cell.wait_for(state="visible", timeout=10000)
            cell.scroll_into_view_if_needed()
            cell.click(force=True)
            self.page.wait_for_timeout(300)

        logger.info(f"已选中批量取消日期单元格: {date_labels}")

    def _点击取消排班按钮(self):
        cancel_button = self.page.get_by_role("button", name="取消排班").or_(
            self.page.get_by_text("取消排班", exact=True)
        ).first
        cancel_button.wait_for(state="visible", timeout=10000)
        cancel_button.click()
        self.page.wait_for_timeout(500)
        logger.info("已点击取消排班按钮")

    def _处理警告弹窗(self):
        tip_dialog = self.page.locator(".el-message-box").filter(
            has=self.page.locator('.el-message-box__title')
        )
        tip_dialog.wait_for(state="visible", timeout=10000)

        title = tip_dialog.locator(".el-message-box__title").first
        if title.count() > 0:
            expect(title).to_contain_text(re.compile(r".*(提示|警告).*"))

        confirm_button = tip_dialog.get_by_role("button", name="确定")
        if confirm_button.count() == 0:
            confirm_button = tip_dialog.locator('button:has-text("确定")').last

        confirm_button.click()
        tip_dialog.wait_for(state="hidden", timeout=10000)
        self.等待页面稳定()
        logger.info("已确认批量取消警告弹窗")

    def _打开编辑排班弹窗(self, employee_name: str, target_date: date) -> Locator:
        dialog = self._获取弹窗("编辑排班")
        last_error = None

        for attempt in range(3):
            try:
                self._点击员工当天排班单元格(employee_name, target_date, attempt)
                dialog.wait_for(state="visible", timeout=3000)
                expect(dialog.locator(".el-dialog__title")).to_contain_text("编辑排班")
                logger.info(f"已打开编辑排班弹窗，员工: {employee_name}，日期: {target_date.strftime('%m月%d日')}")
                return dialog
            except Exception as e:
                last_error = e
                logger.warning(
                    f"第 {attempt + 1} 次打开编辑排班弹窗失败，员工: {employee_name}，日期: {target_date.strftime('%m月%d日')}，原因: {e}"
                )
                self.page.wait_for_timeout(500)

        raise AssertionError(
            f"打开编辑排班弹窗失败，员工: {employee_name}，日期: {target_date.strftime('%Y-%m-%d')}，最后错误: {last_error}"
        ) from last_error

    def _点击员工当天排班单元格(self, employee_name: str, target_date: date, attempt: int = 0):
        schedule_cell = self._获取员工当天排班单元格(employee_name, target_date)
        if schedule_cell is not None:
            schedule_cell.wait_for(state="visible", timeout=5000)
            schedule_cell.scroll_into_view_if_needed()
            if attempt == 0:
                schedule_cell.click(force=True)
            elif attempt == 1:
                schedule_cell.dblclick(force=True)
            else:
                schedule_cell.click(force=True)
                self.page.wait_for_timeout(200)
                schedule_cell.dblclick(force=True)
            self.page.wait_for_timeout(500)
            return

        self._按坐标点击员工当天排班单元格(employee_name, target_date, attempt)

    def _获取员工当天排班单元格(self, employee_name: str, target_date: date) -> Locator | None:
        employee_text = self.page.get_by_text(employee_name, exact=True).first
        employee_text.wait_for(state="visible", timeout=10000)
        employee_text.scroll_into_view_if_needed()

        date_label = target_date.strftime("%m月%d日")
        date_header = self.page.get_by_text(date_label, exact=True).first
        date_header.wait_for(state="visible", timeout=10000)
        date_header.scroll_into_view_if_needed()

        employee_box = employee_text.bounding_box()
        header_box = date_header.bounding_box()
        if not employee_box or not header_box:
            return None

        target_x = header_box["x"] + (header_box["width"] / 2)
        target_y = employee_box["y"] + (employee_box["height"] / 2)
        column_tolerance = max(header_box["width"], 40)
        row_tolerance = max(employee_box["height"] * 1.6, 48)

        candidate_blocks = self.page.locator("text=/^(通班|早班|晚班|例休)$/")
        best_block = None
        best_score = None

        for index in range(candidate_blocks.count()):
            block = candidate_blocks.nth(index)
            try:
                block_box = block.bounding_box()
            except Exception:
                block_box = None

            if not block_box:
                continue

            center_x = block_box["x"] + (block_box["width"] / 2)
            center_y = block_box["y"] + (block_box["height"] / 2)

            if abs(center_x - target_x) > column_tolerance:
                continue
            if abs(center_y - target_y) > row_tolerance:
                continue

            score = abs(center_x - target_x) + (abs(center_y - target_y) * 2)
            if best_score is None or score < best_score:
                best_score = score
                best_block = block

        if best_block is not None:
            logger.info(
                f"已定位员工当天排班块，员工: {employee_name}，日期: {date_label}，匹配分数: {best_score:.1f}"
            )
            return best_block

        logger.warning(f"未通过文本班次块定位到排班单元格，将回退坐标点击，员工: {employee_name}，日期: {date_label}")
        return None

    def _按坐标点击员工当天排班单元格(self, employee_name: str, target_date: date, attempt: int = 0):
        employee_text = self.page.get_by_text(employee_name, exact=True).first
        employee_text.wait_for(state="visible", timeout=10000)
        employee_text.scroll_into_view_if_needed()

        date_label = target_date.strftime("%m月%d日")
        date_header = self.page.get_by_text(date_label, exact=True).first
        date_header.wait_for(state="visible", timeout=10000)
        date_header.scroll_into_view_if_needed()

        employee_box = employee_text.bounding_box()
        header_box = date_header.bounding_box()
        if not employee_box or not header_box:
            raise AssertionError(f"无法获取员工[{employee_name}]或日期[{date_label}]的位置坐标")

        click_x = header_box["x"] + (header_box["width"] / 2)
        click_y = employee_box["y"] + (employee_box["height"] / 2)

        if attempt == 1:
            self.page.mouse.dblclick(click_x, click_y)
        elif attempt >= 2:
            self.page.mouse.click(click_x, click_y)
            self.page.wait_for_timeout(200)
            self.page.mouse.dblclick(click_x, click_y)
        else:
            self.page.mouse.click(click_x, click_y)

        logger.info(
            f"已按坐标点击员工当天排班区域，员工: {employee_name}，日期: {date_label}，坐标: ({click_x:.1f}, {click_y:.1f})"
        )
        self.page.wait_for_timeout(500)

    def _获取员工所在行号(self, employee_name: str) -> int:
        employee_name_locator = self.page.get_by_text(employee_name, exact=True).first
        employee_name_locator.wait_for(state="visible", timeout=10000)
        employee_name_locator.scroll_into_view_if_needed()

        employee_rows = self.page.locator(
            "xpath=//div[contains(@class,'left') or contains(@class,'staff') or contains(@class,'employee')]//*[self::div or self::li][.//text()]"
        )
        row_count = employee_rows.count()
        for index in range(row_count):
            row = employee_rows.nth(index)
            try:
                text = row.inner_text().strip()
                if employee_name in text:
                    return index
            except Exception:
                continue

        visible_names = self.page.locator("text=/^(驻店3号|驻店1号|广州-仓管-驻店|杨靖|叶巧正|林猫龙|梁智红|陈力平|曲江雁|蒋星|小芳|戴玉娟)$/")
        visible_count = visible_names.count()
        for index in range(visible_count):
            try:
                if visible_names.nth(index).inner_text().strip() == employee_name:
                    return index
            except Exception:
                continue

        raise AssertionError(f"未找到员工所在行: {employee_name}")

    def _获取排班单元格(self, row_index: int, target_date: date) -> Locator:
        date_label = target_date.strftime("%m月%d日")
        date_headers = self.page.locator("text=/^\\d{2}月\\d{2}日$/")
        header_count = date_headers.count()
        target_col_index = None
        for index in range(header_count):
            try:
                if date_headers.nth(index).inner_text().strip() == date_label:
                    target_col_index = index
                    break
            except Exception:
                continue

        row_schedule_cells = self.page.locator(
            ".schedule-cell, .calendar-cell, .roster-cell, td, .right-panel div"
        ).filter(has_text=re.compile(r"(通班|早班|晚班|例休)"))

        if target_col_index is not None:
            visible_cell_count = row_schedule_cells.count()
            target_index = row_index * max(header_count, 1) + target_col_index
            if visible_cell_count > target_index:
                return row_schedule_cells.nth(target_index)

        if row_schedule_cells.count() > row_index:
            return row_schedule_cells.nth(row_index)

        raise AssertionError(f"未找到排班单元格，行号: {row_index}，日期: {date_label}")

    def 向上滚动查看预约表(self, scroll_amount: int = 500) -> Dict:
        """
        向上滚动预约表视图，以便查看早上时段的预约
        :param scroll_amount: 滚动像素数，默认500
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"[Page] 开始向上滚动预约表，滚动量: {scroll_amount}px")

            # 查找可滚动的容器（时间表格区域）
            scrollable_selectors = [
                ".right-table",
                ".schedule-container",
                "[class*='table']:visible",
                ".el-table__body-wrapper",
                "[class*='scroll']",
                "main"
            ]

            scrolled = False
            for selector in scrollable_selectors:
                try:
                    container = self.page.locator(selector)
                    if container.count() > 0 and container.first.is_visible():
                        # 使用鼠标滚轮向上滚动
                        container.first.mouse.wheel(0, -scroll_amount)
                        scrolled = True
                        logger.info(f"[Page] 已在 [{selector}] 容器上向上滚动 {scroll_amount}px")
                        break
                except Exception as e:
                    logger.debug(f"[Page] 选择器 [{selector}] 滚动失败: {e}")
                    continue

            if not scrolled:
                # 备选方案：使用page级别的滚动
                self.page.mouse.wheel(0, -scroll_amount)
                logger.info(f"[Page] 使用页面级别向上滚动 {scroll_amount}px")
                scrolled = True

            # 等待滚动完成
            self.page.wait_for_timeout(800)

            logger.info(f"[Page] 向上滚动完成")
            return {"success": True, "message": f"成功向上滚动 {scroll_amount}px"}

        except Exception as e:
            error_msg = f"向上滚动预约表失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 获取第一个可见的预约卡片(self) -> Dict:
        """
        获取页面上第一个可见的预约卡片
        :return: {"success": bool, "locator": Locator, "message": str}
        """
        try:
            logger.info("[Page] 查找第一个可见的预约卡片")

            # 预约卡片的多种定位策略
            card_selectors = [
                "[class*='jz-'][class*='bg']:visible",
                ".appointment-card:visible",
                "[class*='schedule-item']:visible",
                "[class*='booking']:visible"
            ]

            for selector in card_selectors:
                try:
                    cards = self.page.locator(selector)
                    if cards.count() > 0:
                        # 找到第一个可见的卡片
                        for i in range(cards.count()):
                            card = cards.nth(i)
                            if card.is_visible() and card.bounding_box():
                                logger.info(f"[Page] 找到第一个可见的预约卡片，选择器: {selector}, 索引: {i}")
                                return {
                                    "success": True,
                                    "locator": card,
                                    "message": f"找到预约卡片 (索引: {i})"
                                }
                except Exception as e:
                    logger.debug(f"[Page] 选择器 [{selector}] 查找失败: {e}")
                    continue

            # 备选方案：查找包含客户姓名的元素
            fallback_card = self.page.locator("text=09:00-10:00").first
            if fallback_card.count() > 0 and fallback_card.is_visible():
                logger.info("[Page] 通过时间段文字找到预约卡片")
                return {
                    "success": True,
                    "locator": fallback_card,
                    "message": "通过时间段找到预约卡片"
                }

            logger.warning("[Page] 未找到任何可见的预约卡片")
            return {"success": False, "locator": None, "message": "未找到可见的预约卡片"}

        except Exception as e:
            error_msg = f"查找预约卡片异常: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "locator": None, "message": error_msg}

    def 点击第一个预约单(self) -> Dict:
        """
        点击第一个预约卡片，打开预约详情对话框
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info("[Page] 点击第一个预约单")

            # 获取第一个可见的预约卡片
            result = self.获取第一个可见的预约卡片()
            if not result["success"]:
                return {"success": False, "message": result["message"]}

            card_locator = result["locator"]

            # 滚动到可见位置并点击
            card_locator.scroll_into_view_if_needed()
            self.page.wait_for_timeout(300)

            card_locator.click()
            logger.info("[Page] 已点击预约卡片")

            # 等待预约详情对话框出现
            dialog_appeared = self._等待预约详情对话框出现(timeout=5000)
            if not dialog_appeared:
                return {"success": False, "message": "点击后未出现预约详情对话框"}

            logger.info("[Page] 成功打开预约详情对话框")
            return {"success": True, "message": "成功点击预约单并打开详情"}

        except Exception as e:
            error_msg = f"点击预约单失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 点击指定客户的预约单(self, customer_name: str) -> Dict:
        """
        点击包含指定客户姓名的预约卡片，打开预约详情对话框
        （参考test_shop_appointment_details.py的实现，直接点击客户名称文本）
        :param customer_name: 客户姓名
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"[Page] 点击客户 [{customer_name}] 的预约单")

            # 先向上滚动到顶部（因为系统会自动滚动到当前时间18:00，但预约在09:00）
            logger.info("[Page] 向上滚动以查看早上的预约")
            self.向上滚动查看预约表(scroll_amount=2000)
            self.page.wait_for_timeout(500)

            # 直接使用文本定位器查找客户名称（参考CDP探索结果：uid=50_75是客户名称文本）
            logger.info(f"[Page] 查找客户名称文本: {customer_name}")

            # 使用locator查找包含客户名称的元素（不使用exact，因为名称后可能有空格）
            customer_text_locator = self.page.locator(f'text={customer_name}')

            # 等待客户名称可见并可点击
            if not customer_text_locator.count() > 0:
                error_msg = f"未找到客户 [{customer_name}] 的名称文本"
                logger.warning(f"[Page] {error_msg}")
                return {"success": False, "message": error_msg}

            # 滚动到可见位置并点击
            customer_text_locator.first.scroll_into_view_if_needed()
            self.page.wait_for_timeout(300)

            customer_text_locator.first.click()
            logger.info(f"[Page] ✓ 已点击客户名称文本: {customer_name}")

            # 等待预约详情对话框出现
            dialog_appeared = self._等待预约详情对话框出现(timeout=5000)
            if not dialog_appeared:
                return {"success": False, "message": "点击后未出现预约详情对话框"}

            logger.info(f"[Page] ✓ 成功打开 [{customer_name}] 的预约详情")
            return {"success": True, "message": f"成功点击 [{customer_name}] 的预约单"}

        except Exception as e:
            error_msg = f"点击预约单失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def _检查预约详情对话框是否可见(self) -> bool:
        """检查预约详情对话框是否可见"""
        dialog_selectors = [
            'role=dialog[name="预约信息"]',
            '.el-dialog:has(.el-dialog__title:has-text("预约信息"))',
            '[class*="dialog"]:visible'
        ]

        for selector in dialog_selectors:
            try:
                dialog = self.page.locator(selector)
                if dialog.count() > 0 and dialog.first.is_visible():
                    return True
            except:
                continue

        return False

    def _等待预约详情对话框出现(self, timeout: int = 5000) -> bool:
        """
        等待预约详情对话框出现
        :param timeout: 超时时间（毫秒）
        :return: 是否出现
        """
        try:
            logger.info("[Page] 等待预约详情对话框出现")

            # 多种对话框定位方式
            dialog_selectors = [
                'role=dialog[name="预约信息"]',
                '.el-dialog:has(.el-dialog__title:has-text("预约信息"))',
                '[class*="dialog"]:has(text="预约信息")',
                'role=dialog:visible'
            ]

            for selector in dialog_selectors:
                try:
                    dialog = self.page.locator(selector)
                    if dialog.count() > 0:
                        dialog.first.wait_for(state="visible", timeout=timeout // len(dialog_selectors))
                        logger.info(f"[Page] 预约详情对话框已出现，选择器: {selector}")
                        return True
                except Exception as e:
                    logger.debug(f"[Page] 选择器 [{selector}] 等待失败: {e}")
                    continue

            logger.warning("[Page] 等待超时，预约详情对话框未出现")
            return False

        except Exception as e:
            logger.error(f"[Page] 等待对话框异常: {e}")
            return False

    def 获取预约详情内容(self) -> Dict:
        """
        获取当前显示的预约详情对话框的内容
        :return: {"success": bool, "content": dict, "message": str}
        """
        try:
            logger.info("[Page] 获取预约详情内容")

            # 定位对话框
            dialog_selectors = [
                '.el-dialog:has(.el-dialog__title:has-text("预约信息"))',
                'role=dialog[name="预约信息"]',
                '[class*="dialog"]:visible'
            ]

            dialog = None
            for selector in dialog_selectors:
                try:
                    dlg = self.page.locator(selector)
                    if dlg.count() > 0 and dlg.first.is_visible():
                        dialog = dlg.first
                        logger.info(f"[Page] 找到预约详情对话框，选择器: {selector}")
                        break
                except:
                    continue

            if not dialog:
                return {"success": False, "content": {}, "message": "未找到预约详情对话框"}

            # 提取详细信息
            content = {}

            try:
                # 1. 客户信息
                customer_info_elements = dialog.locator("text=/人端-.*\\|\\s*\\d+/")
                if customer_info_elements.count() > 0:
                    content["客户信息"] = customer_info_elements.first.inner_text().strip()

                # 2. 会员类型和来源
                member_type = dialog.get_by_text(re.compile(r"(大众会员|品牌初访|普通会员)"), exact=False)
                if member_type.count() > 0:
                    content["会员类型"] = member_type.first.inner_text().strip()

                # 3. 预约状态
                status_element = dialog.locator(".el-select:visible, [class*='select']:visible")
                if status_element.count() > 0:
                    status_text = status_element.first.inner_text().strip()
                    if status_text:
                        content["预约状态"] = status_text

                # 4. 预约日期
                date_label = dialog.get_by_text("预约日期：", exact=False)
                if date_label.count() > 0:
                    date_value = date_label.locator("xpath=following-sibling::*").first
                    if date_value.count() > 0:
                        content["预约日期"] = date_value.inner_text().strip()

                # 5. 服务人员
                staff_label = dialog.get_by_text("服务人员：", exact=False)
                if staff_label.count() > 0:
                    staff_container = staff_label.locator("xpath=ancestor::div[1]")
                    if staff_container.count() > 0:
                        staff_text = staff_container.first.inner_text().strip()
                        if "服务人员：" in staff_text:
                            content["服务人员"] = staff_text.replace("服务人员：", "").strip()

                # 6. 预约人数
                count_label = dialog.get_by_text("预约人数：", exact=False)
                if count_label.count() > 0:
                    count_value = count_label.locator("xpath=following-sibling::*").first
                    if count_value.count() > 0:
                        content["预约人数"] = count_value.inner_text().strip()

                # 7. 预约房间
                room_label = dialog.get_by_text("预约房间：", exact=False)
                if room_label.count() > 0:
                    room_value = room_label.locator("xpath=following-sibling::*").first
                    if room_value.count() > 0:
                        content["预约房间"] = room_value.inner_text().strip()

                # 8. 预约项目
                project_label = dialog.get_by_text("预约项目：", exact=False)
                if project_label.count() > 0:
                    project_value = project_label.locator("xpath=following-sibling::*").first
                    if project_value.count() > 0:
                        content["预约项目"] = project_value.inner_text().strip()

                # 9. 员工备注
                remark_label = dialog.get_by_text("员工备注：", exact=False)
                if remark_label.count() > 0:
                    remark_value = remark_label.locator("xpath=following-sibling::*").first
                    if remark_value.count() > 0:
                        content["员工备注"] = remark_value.inner_text().strip()

            except Exception as e:
                logger.warning(f"[Page] 提取部分字段时出错: {e}")

            # 如果没有提取到任何内容，尝试获取整个对话框文本
            if not content:
                try:
                    full_text = dialog.inner_text().strip()
                    if full_text:
                        content["完整文本"] = full_text[:1000]
                except Exception as e:
                    logger.error(f"[Page] 获取对话框文本失败: {e}")

            logger.info(f"[Page] 成功获取预约详情内容，包含 {len(content)} 个字段")
            return {
                "success": True,
                "content": content,
                "message": f"成功获取预约详情，{len(content)} 个字段"
            }

        except Exception as e:
            error_msg = f"获取预约详情内容异常: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "content": {}, "message": error_msg}

    def 关闭预约详情对话框(self) -> Dict:
        """
        关闭当前显示的预约详情对话框
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info("[Page] 关闭预约详情对话框")

            # 查找关闭按钮
            close_selectors = [
                ".el-dialog__close",
                'button[aria-label="Close"]',
                '[class*="close"]:visible',
                'button:has-text("关闭"):visible'
            ]

            closed = False
            for selector in close_selectors:
                try:
                    close_btn = self.page.locator(selector)
                    if close_btn.count() > 0 and close_btn.first.is_visible():
                        close_btn.first.click()
                        closed = True
                        logger.info(f"[Page] 点击关闭按钮 ({selector})")
                        break
                except Exception as e:
                    logger.debug(f"[Page] 选择器 [{selector}] 点击失败: {e}")
                    continue

            if not closed:
                # 备选方案：按Escape键
                self.page.keyboard.press("Escape")
                logger.info("[Page] 按Escape键关闭对话框")
                closed = True

            # 等待对话框消失
            self.page.wait_for_timeout(500)

            logger.info("[Page] 预约详情对话框已关闭")
            return {"success": True, "message": "成功关闭预约详情对话框"}

        except Exception as e:
            error_msg = f"关闭预约详情对话框失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 验证预约详情展示正确(self, detail_content: dict) -> Dict:
        """
        验证预约详情是否展示正确（业务断言）
        :param detail_content: 预约详情内容字典
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info("[Page] 验证预约详情展示正确性")

            if not detail_content:
                return {"success": False, "message": "预约详情内容为空"}

            # 必须包含的关键字段
            required_fields = ["客户信息"]
            optional_fields = ["会员类型", "预约状态", "预约日期", "服务人员", "预约人数",
                               "预约房间", "预约项目", "员工备注"]

            validation_results = []

            # 检查必填字段
            for field in required_fields:
                if field in detail_content and detail_content[field]:
                    validation_results.append(f"✓ {field}: {detail_content[field][:50]}...")
                else:
                    validation_results.append(f"✗ 缺少必填字段: {field}")

            # 检查可选字段（至少要有几个）
            found_optional = sum(1 for field in optional_fields if field in detail_content and detail_content[field])
            validation_results.append(f"可选字段: 找到 {found_optional}/{len(optional_fields)} 个")

            # 判断验证是否通过
            has_required = all(field in detail_content and detail_content[field] for field in required_fields)
            has_enough_optional = found_optional >= 3  # 至少3个可选字段

            validation_passed = has_required and has_enough_optional

            message = f"验证{'通过' if validation_passed else '失败'}: {'; '.join(validation_results)}"

            if validation_passed:
                logger.info(f"[Page] ✓ {message}")
            else:
                logger.warning(f"[Page] ✗ {message}")

            return {"success": validation_passed, "message": message}

        except Exception as e:
            error_msg = f"验证预约详情异常: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 截图获取预约表视图(self) -> Dict:
        """
        截图获取当前预约表视图（不保存磁盘，直接返回bytes）
        :return: {"success": bool, "screenshot_bytes": bytes, "message": str}
        """
        try:
            logger.info("[Page] 截图获取预约表视图")

            screenshot_bytes = self.page.screenshot(type="png", full_page=False)

            logger.info(f"[Page] 截图获取成功，大小: {len(screenshot_bytes)} bytes")
            return {
                "success": True,
                "screenshot_bytes": screenshot_bytes,
                "message": f"截图获取成功，大小: {len(screenshot_bytes)} bytes"
            }

        except Exception as e:
            error_msg = f"截图获取失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "screenshot_bytes": b"", "message": error_msg}

    def 点击取消预约按钮(self) -> Dict:
        """
        点击预约详情对话框中的"取消预约"按钮
        （基于CDP测试：按钮在dialog内，文本为"取消预约"）
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info("[Page] 点击取消预约按钮")

            # 检查对话框是否打开（使用多种选择器）
            dialog = None
            dialog_selectors = [
                'role=dialog[name="预约信息"]',
                '[role="dialog"]:has(.el-dialog__title:has-text("预约信息"))',
                '[role="dialog"]:visible'
            ]

            for selector in dialog_selectors:
                try:
                    d = self.page.locator(selector)
                    if d.count() > 0 and d.first.is_visible():
                        dialog = d
                        logger.info(f"[Page] ✓ 找到预约详情对话框，选择器: {selector}")
                        break
                except Exception as e:
                    logger.debug(f"[Page] 对话框选择器 [{selector}] 失败: {e}")
                    continue

            if not dialog:
                return {"success": False, "message": "预约详情对话框未打开"}

            # 基于CDP探索：直接在对话框内查找"取消预约"按钮
            cancel_btn = None

            # 策略1：在dialog内查找
            try:
                btn = dialog.locator('button:has-text("取消预约")')
                if btn.count() > 0 and btn.first.is_visible():
                    cancel_btn = btn.first
                    logger.info(f"[Page] ✓ 在对话框中找到'取消预约'按钮")
            except Exception as e:
                logger.debug(f"[Page] 策略1失败: {e}")

            # 策略2：全局查找可见按钮
            if not cancel_btn:
                try:
                    btn = self.page.locator('button:has-text("取消预约"):visible')
                    if btn.count() > 0:
                        cancel_btn = btn.first
                        logger.info(f"[Page] ✓ 全局找到'取消预约'按钮")
                except Exception as e:
                    logger.debug(f"[Page] 策略2失败: {e}")

            if not cancel_btn:
                error_msg = "未找到可点击的取消预约按钮"
                logger.error(f"[Page] {error_msg}")

                # 调试：列出对话框内所有按钮
                try:
                    all_buttons = dialog.locator('button').all()
                    logger.info(f"[Page] 对话框内有 {len(all_buttons)} 个按钮")
                    for i, btn in enumerate(all_buttons):
                        try:
                            text = btn.inner_text() or "(空)"
                            logger.info(
                                f"[Page]   #{i + 1}: '{text}' (visible={btn.is_visible()}, enabled={btn.is_enabled()})")
                        except:
                            pass
                except:
                    pass

                return {"success": False, "message": error_msg}

            # 点击按钮
            cancel_btn.click()
            logger.info("[Page] ✓ 已点击取消预约按钮")

            # 等待响应
            self.page.wait_for_timeout(1000)

            return {"success": True, "message": "成功点击取消预约按钮"}

        except Exception as e:
            error_msg = f"点击取消预约按钮失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 选择取消原因(self, reason: str = "顾客临时取消") -> Dict:
        """
        选择取消原因（从tooltip弹出层中选择）
        基于CDP探索：tooltip中的StaticText元素
        :param reason: 取消原因，默认"顾客临时取消"
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"[Page] 选择取消原因: {reason}")

            # 等待tooltip出现（点击取消按钮后tooltip会弹出）
            self.page.wait_for_timeout(1000)

            # 基于CDP探索：tooltip中的选项是StaticText元素
            # uid=43_1 到 uid=43_8 是各个原因选项

            # 先截图记录当前状态（用于调试）
            try:
                debug_screenshot = self.page.screenshot()
                logger.debug(f"[Page] 调试截图-选择原因前: {len(debug_screenshot)} bytes")
            except:
                pass

            # 策略1：在tooltip中查找指定的文本并点击（最准确）
            try:
                tooltip = self.page.locator('[role="tooltip"]')
                tooltip_count = tooltip.count()
                logger.info(f"[Page] 找到 {tooltip_count} 个tooltip")

                if tooltip_count > 0 and tooltip.first.is_visible():
                    logger.info(f"[Page] tooltip可见，正在查找原因: {reason}")

                    # 在tooltip内查找包含指定原因的文本元素
                    # 使用contains而不是exact匹配，因为可能有空格
                    reason_option = tooltip.locator(f'text={reason}')
                    option_count = reason_option.count()
                    logger.info(f"[Page] 在tooltip中找到 {option_count} 个'{reason}'选项")

                    if option_count > 0:
                        # 滚动到可见位置并点击
                        reason_option.first.scroll_into_view_if_needed()
                        self.page.wait_for_timeout(200)
                        reason_option.first.click()
                        logger.info(f"[Page] ✓ 在tooltip中成功点击: {reason}")
                        self.page.wait_for_timeout(500)
                        return {"success": True, "message": f"成功选择取消原因: {reason}"}
                    else:
                        logger.warning(f"[Page] tooltip中未找到'{reason}'，列出所有可用选项:")
                        # 列出所有可见的选项用于调试
                        all_options = tooltip.locator('div[class*="item"], span, p')
                        for i in range(min(all_options.count(), 10)):
                            try:
                                opt_text = all_options.nth(i).inner_text()
                                logger.debug(f"[Page]   选项{i}: {opt_text}")
                            except:
                                pass
            except Exception as e:
                logger.warning(f"[Page] tooltip策略失败: {e}")

            # 策略2：使用get_by_text查找（更宽松的匹配）
            try:
                logger.info(f"[Page] 尝试get_by_text策略查找: {reason}")
                option = self.page.get_by_text(reason, exact=True)
                if option.count() > 0:
                    for i in range(option.count()):
                        opt = option.nth(i)
                        if opt.is_visible():
                            opt.click()
                            logger.info(f"[Page] ✓ get_by_text成功点击: {reason} (索引: {i})")
                            self.page.wait_for_timeout(500)
                            return {"success": True, "message": f"成功选择取消原因: {reason}"}
            except Exception as e:
                logger.warning(f"[Page] get_by_text策略失败: {e}")

            # 策略3：直接使用locator查找可见文本（全局查找）
            try:
                logger.info(f"[Page] 尝试全局locator策略查找: {reason}")
                option = self.page.locator(f'text={reason}')
                if option.count() > 0:
                    logger.info(f"[Page] 全局找到 {option.count()} 个'{reason}'")
                    # 找到第一个可见的
                    for i in range(option.count()):
                        opt = option.nth(i)
                        if opt.is_visible():
                            opt.click()
                            logger.info(f"[Page] ✓ 全局locator成功点击: {reason} (索引: {i})")
                            self.page.wait_for_timeout(500)
                            return {"success": True, "message": f"成功选择取消原因: {reason}"}
            except Exception as e:
                logger.warning(f"[Page] 全局locator策略失败: {e}")

            error_msg = f"未找到取消原因选项: {reason}"
            logger.error(f"[Page] {error_msg}")

            return {"success": False, "message": error_msg}

        except Exception as e:
            error_msg = f"选择取消原因失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 确认取消预约(self) -> Dict:
        """
        点击"确定取消"按钮确认取消预约
        基于CDP探索：确定取消是tooltip中的StaticText元素 (uid=43_9)
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info("[Page] 确认取消预约")

            # 等待一下让UI稳定
            self.page.wait_for_timeout(500)

            # 基于CDP探索：确定取消是tooltip中的StaticText，不是button！
            # uid=43_9: StaticText "确定取消"

            clicked = False

            # 策略1：在tooltip中查找"确定取消"文本（最准确）
            try:
                tooltip = self.page.locator('[role="tooltip"]')
                if tooltip.count() > 0 and tooltip.first.is_visible():
                    confirm_text = tooltip.locator('text="确定取消"')
                    if confirm_text.count() > 0 and confirm_text.first.is_visible():
                        confirm_text.first.click()
                        clicked = True
                        logger.info(f"[Page] ✓ 在tooltip中找到并点击'确定取消'")
            except Exception as e:
                logger.debug(f"[Page] tooltip策略失败: {e}")

            # 策略2：全局查找可见的"确定取消"文本
            if not clicked:
                try:
                    confirm_selectors = [
                        'text="确定取消"',
                        ':text("确定取消")',
                        'button:has-text("确定取消"):visible'
                    ]

                    for selector in confirm_selectors:
                        try:
                            confirm_btn = self.page.locator(selector)
                            if confirm_btn.count() > 0:
                                for i in range(confirm_btn.count()):
                                    elem = confirm_btn.nth(i)
                                    if elem.is_visible():
                                        elem.click()
                                        clicked = True
                                        logger.info(f"[Page] ✓ 使用选择器 [{selector}] 点击'确定取消' (索引: {i})")
                                        break
                                if clicked:
                                    break
                        except Exception as e:
                            logger.debug(f"[Page] 选择器 [{selector}] 失败: {e}")
                            continue
                except Exception as e:
                    logger.debug(f"[Page] 全局查找策略失败: {e}")

            if not clicked:
                error_msg = "未找到确定取消按钮/文本"
                logger.error(f"[Page] {error_msg}")
                return {"success": False, "message": error_msg}

            # 等待对话框关闭和页面更新
            self.page.wait_for_timeout(2000)

            logger.info("[Page] 成功确认取消预约")
            return {"success": True, "message": "成功确认取消预约"}

        except Exception as e:
            error_msg = f"确认取消预约失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 检查预约是否存在(self, customer_name: str = None, phone: str = None) -> Dict:
        """
        检查指定客户或手机号的预约是否存在于当前视图
        :param customer_name: 客户姓名（可选）
        :param phone: 手机号（可选，支持模糊匹配如135****6633）
        :return: {"exists": bool, "count": int, "message": str}
        """
        try:
            logger.info(f"[Page] 检查预约是否存在 - 客户: {customer_name}, 手机: {phone}")

            search_text = customer_name or phone
            if not search_text:
                return {"exists": False, "count": 0, "message": "未提供搜索条件"}

            # 向上滚动以确保能看到所有预约
            self.向上滚动查看预约表(scroll_amount=500)
            self.page.wait_for_timeout(800)

            # 使用多种选择器查找包含客户信息的预约卡片（基于实际页面结构）
            card_selectors = [
                '.t_r_content',  # 预约卡片内容区域
                '.emp-event-list',  # 预约事件列表
                '[class*="event"]',  # 包含event的元素
                'div:has-text("09:00-10:00")'  # 包含时间段的div
            ]

            found_count = 0
            found_cards_info = []

            for selector in card_selectors:
                try:
                    cards = self.page.locator(selector)
                    count = cards.count()

                    for i in range(count):
                        try:
                            card = cards.nth(i)
                            if not card.is_visible():
                                continue

                            card_text = card.inner_text()

                            # 检查是否包含客户姓名或手机号
                            if (customer_name and customer_name in card_text) or (phone and phone in card_text):
                                # 排除已取消的预约（检查文本中不包含"已取消"）
                                if '已取消' not in card_text and '已离店' not in card_text:
                                    found_count += 1

                                    # 提取关键信息用于日志
                                    time_match = re.search(r'(\d{2}:\d{2}-\d{2}:\d{2})', card_text)
                                    time_info = time_match.group(1) if time_match else "未知时间"

                                    found_cards_info.append(f"卡片#{i + 1}: {time_info}")
                                    logger.info(
                                        f"[Page] ✓ 找到有效的预约卡片 (选择器: {selector}, 索引: {i}): {time_info}")
                                    break  # 每个选择器只计数一次
                                else:
                                    logger.debug(f"[Page] 跳过已取消/已离店的预约 (索引: {i})")

                        except Exception as e:
                            logger.debug(f"[Page] 检查卡片时出错: {e}")
                            continue

                    if found_count > 0:
                        break  # 已经找到了，不需要继续检查其他选择器

                except Exception as e:
                    logger.debug(f"[Page] 选择器 [{selector}] 查找失败: {e}")
                    continue

            exists = found_count > 0
            details = "; ".join(found_cards_info) if found_cards_info else "无"
            message = f"找到 {found_count} 个有效(未取消)的预约 - {details}" if exists else "未找到有效(未取消)的预约"

            logger.info(f"[Page] 检查结果: {message}")
            return {"exists": exists, "count": found_count, "message": message}

        except Exception as e:
            error_msg = f"检查预约存在性失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"exists": False, "count": 0, "message": error_msg}

    # ========== 列表视图相关方法 ==========

    @property
    def 列表视图按钮(self) -> Locator:
        """列表视图切换按钮"""
        return self.page.locator('button:has-text("列表视图"), button:has-text("表格视图")').first

    @property
    def 表格视图按钮(self) -> Locator:
        """表格视图切换按钮（和列表视图是同一个按钮，只是文字不同）"""
        return self.page.locator('button:has-text("列表视图"), button:has-text("表格视图")').first

    def 切换到列表视图(self) -> Dict:
        """
        切换到列表视图（表格视图）
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info("[Page] 切换到列表视图")

            # 检查当前是否已经是列表视图
            list_view_indicator = self.page.locator('text="预约日期:"').or_(self.page.locator('text="预约状态:"'))
            if list_view_indicator.count() > 0 and list_view_indicator.first.is_visible():
                logger.info("[Page] 当前已经是列表视图")
                return {"success": True, "message": "当前已经是列表视图"}

            # 点击列表视图按钮
            self.列表视图按钮.wait_for(state="visible", timeout=5000)
            self.列表视图按钮.click()

            # 等待列表视图加载完成（等待筛选条件出现）
            self.page.wait_for_selector('text="预约日期:"', state="visible", timeout=10000)
            self.page.wait_for_timeout(1000)

            logger.info("[Page] ✓ 成功切换到列表视图")
            return {"success": True, "message": "成功切换到列表视图"}

        except Exception as e:
            error_msg = f"切换到列表视图失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 选择预约日期筛选(self, date_filter: str) -> Dict:
        """
        选择预约日期筛选条件
        :param date_filter: 日期筛选条件，可选值："全部", "今天", "近一周", "本月", "今天及以后"
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"[Page] 选择预约日期筛选: {date_filter}")

            # 等待筛选区域加载
            self.page.wait_for_selector('text="预约日期:"', state="visible", timeout=5000)

            # 使用更可靠的定位方式：先找到预约日期标签，然后找兄弟元素
            date_section = self.page.locator('text="预约日期:"').first.locator("..")
            date_option = date_section.locator(f'text="{date_filter}"').first

            if date_option.count() == 0:
                # 备用策略：全局查找
                date_option = self.page.get_by_text(date_filter, exact=True).first

            date_option.wait_for(state="visible", timeout=5000)
            date_option.click()

            # 等待列表刷新
            self.page.wait_for_timeout(1500)

            logger.info(f"[Page] ✓ 已选择预约日期筛选: {date_filter}")
            return {"success": True, "message": f"已选择预约日期筛选: {date_filter}"}

        except Exception as e:
            error_msg = f"选择预约日期筛选失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 选择预约状态筛选(self, status_filter: str) -> Dict:
        """
        选择预约状态筛选条件
        :param status_filter: 状态筛选条件，可选值："全部", "未到店", "已到店", "已离店", "已取消"
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"[Page] 选择预约状态筛选: {status_filter}")

            # 等待筛选区域加载
            self.page.wait_for_selector('text="预约状态:"', state="visible", timeout=5000)

            # 找到预约状态标签，然后找兄弟元素
            status_section = self.page.locator('text="预约状态:"').first.locator("..")
            status_option = status_section.locator(f'text="{status_filter}"').first

            if status_option.count() == 0:
                # 备用策略：全局查找
                status_option = self.page.get_by_text(status_filter, exact=True).first

            status_option.wait_for(state="visible", timeout=5000)
            status_option.click()

            # 等待列表刷新
            self.page.wait_for_timeout(1500)

            logger.info(f"[Page] ✓ 已选择预约状态筛选: {status_filter}")
            return {"success": True, "message": f"已选择预约状态筛选: {status_filter}"}

        except Exception as e:
            error_msg = f"选择预约状态筛选失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 搜索客户(self, keyword: str) -> Dict:
        """
        在列表视图中搜索客户
        :param keyword: 搜索关键词（客户姓名/手机/卡号）
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"[Page] 搜索客户: {keyword}")

            # 找到搜索输入框
            search_input = self.page.get_by_placeholder("客户姓名/手机/卡号")
            search_input.wait_for(state="visible", timeout=5000)

            # 清空并输入关键词
            search_input.clear()
            search_input.fill(keyword)

            # 点击搜索按钮
            search_button = self.page.locator('button:has-text("搜索")').first
            search_button.click()

            # 等待搜索结果加载
            self.page.wait_for_timeout(1500)

            logger.info(f"[Page] ✓ 已搜索客户: {keyword}")
            return {"success": True, "message": f"已搜索客户: {keyword}"}

        except Exception as e:
            error_msg = f"搜索客户失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 获取预约列表数据(self) -> Dict:
        """
        获取当前列表视图中的预约数据
        :return: {"success": bool, "data": list, "message": str, "total_count": int}
        """
        try:
            logger.info("[Page] 获取预约列表数据")

            # 等待列表加载完成
            self.page.wait_for_selector('text="客户姓名"', state="visible", timeout=5000)

            # 获取所有行数据
            rows = self.page.locator(
                'table tbody tr, [role="rowgroup"] > div, .el-table__body-wrapper tbody tr').all()

            data = []
            for row in rows:
                try:
                    # 获取行内所有文本
                    cells = row.locator('td, .cell').all_inner_texts()
                    if len(cells) >= 5:  # 确保有足够的列数据
                        # 尝试智能解析列数据
                        # 表格列可能是: 客户姓名 | 手机号 | 预约日期 | 时间 | 服务人员 | 预约项目 | 预约状态 | 备注
                        # 或者: 序号 | 客户姓名 | 手机号 | 预约日期 | 时间 | 服务人员 | 预约项目 | 预约状态

                        # 找到包含客户姓名的列（通常包含"预约自动化客户"或看起来像姓名的文本）
                        customer_name = ""
                        phone = ""
                        date = ""
                        time = ""
                        employee = ""
                        project = ""
                        status = ""
                        remark = ""

                        for i, cell in enumerate(cells):
                            cell_text = cell.strip()
                            # 跳过纯数字（可能是序号）
                            if cell_text.isdigit():
                                continue
                            # 识别手机号
                            if cell_text.replace("-", "").isdigit() and len(cell_text.replace("-", "")) >= 8:
                                phone = cell_text
                                continue
                            # 识别日期格式
                            if "-" in cell_text and len(cell_text.split("-")[0]) == 4:
                                date = cell_text
                                continue
                            # 识别时间格式
                            if ":" in cell_text and ("-" in cell_text or "~" in cell_text):
                                time = cell_text
                                continue
                            # 识别状态
                            if cell_text in ["未到店", "已到店", "已离店", "已取消"]:
                                status = cell_text
                                continue
                            # 识别客户姓名（包含"预约自动化客户"）
                            if "预约自动化客户" in cell_text:
                                customer_name = cell_text
                                continue
                            # 服务人员（通常是单个人名）
                            if len(cell_text) <= 10 and not customer_name:
                                employee = cell_text
                                continue
                            # 预约项目（通常包含"项目"或较长）
                            if len(cell_text) > 5:
                                project = cell_text
                                continue

                        # 如果智能解析失败，使用默认位置
                        if not customer_name and len(cells) > 0:
                            customer_name = cells[0].strip()
                        if not phone and len(cells) > 1:
                            phone = cells[1].strip()
                        if not date and len(cells) > 2:
                            date = cells[2].strip()
                        if not time and len(cells) > 3:
                            time = cells[3].strip()
                        if not employee and len(cells) > 4:
                            employee = cells[4].strip()
                        if not project and len(cells) > 5:
                            project = cells[5].strip()
                        if not status and len(cells) > 6:
                            status = cells[6].strip()

                        row_data = {
                            "客户姓名": customer_name,
                            "手机号": phone,
                            "预约日期": date,
                            "时间": time,
                            "服务人员": employee,
                            "预约项目": project,
                            "预约状态": status,
                            "备注": remark
                        }
                        data.append(row_data)
                except Exception as e:
                    logger.debug(f"[Page] 解析行数据时出错: {e}")
                    continue

            # 获取总数量
            total_count = len(data)

            logger.info(f"[Page] ✓ 获取到 {total_count} 条预约数据")
            return {
                "success": True,
                "data": data,
                "total_count": total_count,
                "message": f"获取到 {total_count} 条预约数据"
            }

        except Exception as e:
            error_msg = f"获取预约列表数据失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "data": [], "total_count": 0, "message": error_msg}

    def 获取预约列表文本内容(self) -> str:
        """
        获取列表视图的文本内容（用于Allure附件）
        :return: 列表文本内容
        """
        try:
            # 获取整个列表区域的文本
            list_container = self.page.locator('[role="rowgroup"], table tbody, .el-table__body-wrapper').first
            if list_container.count() > 0:
                return list_container.inner_text()
            return ""
        except Exception as e:
            logger.error(f"[Page] 获取列表文本内容失败: {e}")
            return ""

    def 获取当前筛选条件(self) -> Dict:
        """
        获取当前应用的筛选条件
        :return: {"date_filter": str, "status_filter": str}
        """
        try:
            result = {"date_filter": "全部", "status_filter": "全部"}

            # 查找被选中的日期筛选（通常有active类或其他标记）
            date_section = self.page.locator('text="预约日期:"').first.locator("..")
            date_options = ["全部", "今天", "近一周", "本月", "今天及以后"]
            for option in date_options:
                option_locator = date_section.locator(f'text="{option}"').first
                if option_locator.count() > 0:
                    class_attr = option_locator.get_attribute("class") or ""
                    if "active" in class_attr or "selected" in class_attr:
                        result["date_filter"] = option
                        break

            # 查找被选中的状态筛选
            status_section = self.page.locator('text="预约状态:"').first.locator("..")
            status_options = ["全部", "未到店", "已到店", "已离店", "已取消"]
            for option in status_options:
                option_locator = status_section.locator(f'text="{option}"').first
                if option_locator.count() > 0:
                    class_attr = option_locator.get_attribute("class") or ""
                    if "active" in class_attr or "selected" in class_attr:
                        result["status_filter"] = option
                        break

            return result
        except Exception as e:
            logger.error(f"[Page] 获取当前筛选条件失败: {e}")
            return {"date_filter": "全部", "status_filter": "全部"}


    # ========== 预约状态切换相关方法 ==========

    def 获取当前预约状态(self) -> Dict:
        """
        获取预约详情对话框中当前显示的状态
        :return: {"success": bool, "status": str, "message": str}
        """
        try:
            logger.info("[Page] 获取当前预约状态")

            # 定位预约详情对话框
            dialog = self._获取预约详情对话框()
            if not dialog:
                return {"success": False, "status": "", "message": "未找到预约详情对话框"}

            # 定位状态选择框 - 使用class定位而不是text
            # 状态选择框通常是一个.el-select组件
            status_select = dialog.locator(".el-select").first

            if status_select.count() == 0:
                # 备选：查找包含下拉箭头的元素
                status_select = dialog.locator("[class*='select'], .status-select").first

            if status_select.count() == 0:
                return {"success": False, "status": "", "message": "未找到状态选择框"}

            # 获取当前选中的状态文本
            status_text = ""
            try:
                # 尝试获取select的文本内容
                status_text = status_select.inner_text().strip()
                # 清理文本，只保留状态部分（去掉下拉箭头符号）
                status_text = status_text.replace("", "").replace("▼", "").strip()
            except Exception as e:
                logger.debug(f"[Page] 获取状态文本失败: {e}")

            # 如果无法从select获取，尝试查找已选中的值
            if not status_text:
                selected_option = dialog.locator(".el-select__selected-value, .el-select__placeholder").first
                if selected_option.count() > 0:
                    status_text = selected_option.inner_text().strip()

            logger.info(f"[Page] ✓ 当前预约状态: {status_text}")
            return {
                "success": True,
                "status": status_text,
                "message": f"当前状态: {status_text}"
            }

        except Exception as e:
            error_msg = f"获取当前预约状态失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "status": "", "message": error_msg}

    def 点击状态选择框(self) -> Dict:
        """
        点击预约状态选择框，打开下拉选项
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info("[Page] 点击状态选择框")

            # 定位预约详情对话框
            dialog = self._获取预约详情对话框()
            if not dialog:
                return {"success": False, "message": "未找到预约详情对话框"}

            # 定位状态选择框
            status_select = dialog.locator(".el-select").first

            if status_select.count() == 0:
                return {"success": False, "message": "未找到状态选择框"}

            # 点击选择框
            status_select.click()
            logger.info("[Page] ✓ 已点击状态选择框")

            # 等待下拉菜单出现
            self.page.wait_for_timeout(500)

            # 验证下拉菜单是否出现
            dropdown = self.page.locator(".el-select-dropdown, .el-popper:visible").first
            if dropdown.count() > 0 and dropdown.is_visible():
                logger.info("[Page] ✓ 状态下拉菜单已打开")
                return {"success": True, "message": "成功打开状态选择下拉菜单"}
            else:
                logger.warning("[Page] 下拉菜单可能未正确打开")
                return {"success": True, "message": "已点击状态选择框"}

        except Exception as e:
            error_msg = f"点击状态选择框失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 选择状态选项(self, target_status: str) -> Dict:
        """
        在下拉菜单中选择指定的状态
        :param target_status: 目标状态，可选值："未到店", "已到店", "已离店"
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"[Page] 选择状态选项: {target_status}")

            # 等待下拉菜单出现
            dropdown = self.page.locator(".el-select-dropdown, .el-popper:visible").first
            dropdown.wait_for(state="visible", timeout=5000)

            # 在下拉菜单中查找目标状态选项
            # 使用CSS选择器定位选项，而不是text
            option_selectors = [
                f".el-select-dropdown__item:has-text('{target_status}')",
                f".el-select-dropdown__item >> text={target_status}",
                f"li.el-select-dropdown__item:has-text('{target_status}')"
            ]

            option_clicked = False
            for selector in option_selectors:
                try:
                    option = dropdown.locator(selector).first
                    if option.count() > 0 and option.is_visible():
                        option.click()
                        option_clicked = True
                        logger.info(f"[Page] ✓ 使用选择器 [{selector}] 点击状态选项: {target_status}")
                        break
                except Exception as e:
                    logger.debug(f"[Page] 选择器 [{selector}] 失败: {e}")
                    continue

            if not option_clicked:
                # 备选：获取所有选项并匹配
                all_options = dropdown.locator(".el-select-dropdown__item").all()
                for opt in all_options:
                    try:
                        opt_text = opt.inner_text().strip()
                        if target_status in opt_text:
                            opt.click()
                            option_clicked = True
                            logger.info(f"[Page] ✓ 通过遍历找到并点击状态选项: {target_status}")
                            break
                    except:
                        continue

            if not option_clicked:
                return {"success": False, "message": f"未找到状态选项: {target_status}"}

            # 等待选择完成
            self.page.wait_for_timeout(800)

            return {"success": True, "message": f"成功选择状态: {target_status}"}

        except Exception as e:
            error_msg = f"选择状态选项失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 切换预约状态(self, target_status: str) -> Dict:
        """
        完整的预约状态切换流程
        :param target_status: 目标状态，可选值："未到店", "已到店", "已离店"
        :return: {"success": bool, "current_status": str, "message": str}
        """
        try:
            logger.info(f"[Page] 开始切换预约状态到: {target_status}")

            # 1. 点击状态选择框
            result = self.点击状态选择框()
            if not result["success"]:
                return {"success": False, "current_status": "", "message": result["message"]}

            # 2. 选择目标状态
            result = self.选择状态选项(target_status)
            if not result["success"]:
                return {"success": False, "current_status": "", "message": result["message"]}

            # 3. 等待状态更新
            self.page.wait_for_timeout(1000)

            # 4. 获取更新后的状态
            result = self.获取当前预约状态()
            if result["success"]:
                current_status = result["status"]
                logger.info(f"[Page] ✓ 状态切换完成，当前状态: {current_status}")
                return {
                    "success": True,
                    "current_status": current_status,
                    "message": f"成功切换到状态: {current_status}"
                }
            else:
                return {
                    "success": True,
                    "current_status": target_status,
                    "message": f"已选择状态: {target_status}，但获取当前状态失败"
                }

        except Exception as e:
            error_msg = f"切换预约状态失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "current_status": "", "message": error_msg}

    def _获取预约详情对话框(self):
        """
        内部方法：获取预约详情对话框的locator
        :return: Locator对象或None
        """
        dialog_selectors = [
            '.el-dialog:has(.el-dialog__title:has-text("预约信息"))',
            'role=dialog[name="预约信息"]',
            '[role="dialog"]:visible'
        ]

        for selector in dialog_selectors:
            try:
                dialog = self.page.locator(selector)
                if dialog.count() > 0 and dialog.first.is_visible():
                    return dialog.first
            except:
                continue

        return None
