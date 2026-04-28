# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: 店端_预约主页.py
@time: 2026-04-03
"""
from datetime import date, timedelta
import re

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
        """批量取消排班：选择第一行今明两天后提交"""
        today = date.today()
        tomorrow = today + timedelta(days=1)

        self.进入排班页()
        self._进入批量取消模式()
        self._选择批量取消日期单元格(row_index, [today, tomorrow])
        self._点击取消排班按钮()
        self._处理警告弹窗()

        logger.info(
            f"批量取消排班完成，行号: {row_index}，日期: {[today.strftime('%Y-%m-%d'), tomorrow.strftime('%Y-%m-%d')]}"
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
