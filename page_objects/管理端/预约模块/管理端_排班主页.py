# -*- coding: utf-8 -*-
"""
@author: Ken
@software: PyCharm
@file: 管理端_排班主页.py
@time: 2026-04-17
"""
from datetime import date, timedelta
from pathlib import Path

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

    @property
    def 复制排班按钮(self) -> Locator:
        return self.page.get_by_role("button", name="复制排班").or_(
            self.page.get_by_text("复制排班", exact=True)
        ).first

    @property
    def 批量取消按钮(self) -> Locator:
        return self.page.get_by_role("button", name="批量取消").or_(
            self.page.get_by_text("批量取消", exact=True)
        ).first

    @property
    def 导入排班按钮(self) -> Locator:
        return self.page.get_by_role("button", name="导入排班").or_(
            self.page.get_by_text("导入排班", exact=True)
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
        dialog = self.打开批量排班弹窗()
        start_text, end_text = self._选择批量排班日期范围(dialog)
        self._选择班次(dialog, shift_name)
        self._选择服务人员(dialog, employee_names)
        self._点击确定(dialog)
        logger.info(
            f"批量排班完成，开始日期: {start_text}，结束日期: {end_text}，班次: {shift_name}，服务人员: {employee_names}"
        )

    def 复制排班(self, copy_employee_name: str, employee_names: list[str]):
        dialog = self.打开复制排班弹窗()
        start_text, end_text = self._选择复制排班日期范围(dialog)
        self._选择复制排班对象(dialog, copy_employee_name)
        self._选择服务人员(dialog, employee_names)
        self._点击确定(dialog)
        logger.info(
            f"复制排班完成，复制日期: {start_text} - {end_text}，复制对象: {copy_employee_name}，服务人员: {employee_names}"
        )

    def 编辑排班(self, employee_name: str, shift_name: str):
        dialog = self._打开编辑排班弹窗(employee_name, date.today())
        self._选择班次(dialog, shift_name)
        self._点击确定(dialog)
        logger.info(
            f"编辑排班完成，员工: {employee_name}，班次: {shift_name}，日期: {date.today().strftime('%Y-%m-%d')}"
        )

    def 取消排班(self, employee_name: str):
        self.编辑排班(employee_name, "取消排班")
        logger.info(f"取消排班完成，员工: {employee_name}，日期: {date.today().strftime('%Y-%m-%d')}")

    def 批量取消排班(self, row_index: int = 0):
        today = date.today()
        tomorrow = today + timedelta(days=1)
        self._进入批量取消模式()
        self._选择批量取消日期(row_index, [today, tomorrow])
        self._点击取消排班按钮()
        self._处理警告弹窗()
        logger.info(
            f"批量取消排班完成，行号: {row_index}，日期: {[today.strftime('%Y-%m-%d'), tomorrow.strftime('%Y-%m-%d')]}"
        )

    def 导入排班(
        self,
        file_path: str | Path,
        expected_total: int | None = None,
        expected_success: int | None = None,
        expected_failed: int = 0,
    ):
        resolved_file = Path(file_path)
        if not resolved_file.exists():
            raise FileNotFoundError(f"导入排班文件不存在: {resolved_file}")

        dialog = self._打开导入排班弹窗()
        self._上传排班文件(resolved_file)
        self._点击确认导入(
            dialog,
            expected_total=expected_total,
            expected_success=expected_success,
            expected_failed=expected_failed,
        )
        logger.info(f"已上传导入排班文件: {resolved_file}")

    def 打开批量排班弹窗(self) -> Locator:
        self.批量排班按钮.wait_for(state="visible", timeout=10000)
        self.批量排班按钮.click()
        dialog = self._获取弹窗("批量排班")
        dialog.wait_for(state="visible", timeout=10000)
        expect(dialog.locator(".el-dialog__title")).to_contain_text("批量排班")
        return dialog

    def 打开复制排班弹窗(self) -> Locator:
        self.复制排班按钮.wait_for(state="visible", timeout=10000)
        self.复制排班按钮.click()
        dialog = self._获取弹窗("复制排班")
        dialog.wait_for(state="visible", timeout=10000)
        expect(dialog.locator(".el-dialog__title")).to_contain_text("复制排班")
        return dialog

    def _打开导入排班弹窗(self) -> Locator:
        self.导入排班按钮.wait_for(state="visible", timeout=10000)
        self.导入排班按钮.click()
        self.page.wait_for_timeout(500)

        candidate_dialogs = [
            self._获取弹窗("导入排班"),
            self._获取弹窗("导入"),
            self.page.locator(".el-dialog").last,
        ]
        for dialog in candidate_dialogs:
            try:
                dialog.wait_for(state="visible", timeout=3000)
                return dialog
            except Exception:
                continue
        raise AssertionError("未找到导入排班弹窗")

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

    def _获取默认日期范围文本(self) -> tuple[str, str]:
        start_date = date.today()
        end_date = start_date + timedelta(days=30)
        return start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")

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
                raise AssertionError("排班日期范围输入框不足 2 个")
            start_input = inputs.nth(0)
            end_input = inputs.nth(1)

        start_date = date.fromisoformat(start_text)
        end_date = date.fromisoformat(end_text)
        self._通过日期面板选择范围(start_input, start_date, end_date)
        expect(start_input).to_have_value(start_text)
        expect(end_input).to_have_value(end_text)

    def _选择批量排班日期范围(self, dialog: Locator) -> tuple[str, str]:
        start_text, end_text = self._获取默认日期范围文本()
        self._填写日期范围(dialog, start_text, end_text)
        logger.info(f"已选择批量排班日期范围: {start_text} - {end_text}")
        return start_text, end_text

    def _选择复制排班日期范围(self, dialog: Locator) -> tuple[str, str]:
        start_text, end_text = self._获取默认日期范围文本()
        self._填写日期范围(dialog, start_text, end_text)
        logger.info(f"已选择复制排班日期范围: {start_text} - {end_text}")
        return start_text, end_text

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
                expect(copy_target_trigger).to_contain_text(employee_name)
        else:
            expect(copy_target_trigger).to_contain_text(employee_name)
        logger.info(f"已选择复制对象: {employee_name}")

    def _选择复制排班对象(self, dialog: Locator, employee_name: str):
        self._选择复制对象(dialog, employee_name)

    def _打开编辑排班弹窗(self, employee_name: str, target_date: date) -> Locator:
        dialog = self._获取弹窗("编辑排班")
        self._点击员工当天排班单元格(employee_name, target_date)
        dialog.wait_for(state="visible", timeout=3000)
        expect(dialog.locator(".el-dialog__title")).to_contain_text("编辑排班")
        logger.info(
            f"已打开编辑排班弹窗，员工: {employee_name}，日期: {target_date.strftime('%m月%d日')}"
        )
        return dialog

    def _点击员工当天排班单元格(self, employee_name: str, target_date: date):
        self._按坐标点击员工当天排班单元格(employee_name, target_date)
        self.page.wait_for_timeout(500)

    def _获取员工当天排班单元格(self, employee_name: str, target_date: date) -> Locator:
        employee_text = self.page.get_by_text(employee_name, exact=True).first
        employee_text.wait_for(state="visible", timeout=10000)
        employee_text.scroll_into_view_if_needed()

        date_label = target_date.strftime("%m月%d日")
        candidate_cells = [
            employee_text.locator(
                f"xpath=ancestor::tr[1]//*[self::td or self::div][contains(@title,'{date_label}') or contains(normalize-space(.),'{date_label}')]"
            ).first,
            employee_text.locator(
                "xpath=ancestor::tr[1]//*[contains(@class,'schedule') or contains(@class,'cell') or contains(@class,'roster')]"
            ).first,
            self.page.locator(
                f"//*[normalize-space(text())='{employee_name}']/ancestor::tr[1]//*[contains(@title,'{date_label}') or contains(normalize-space(.),'{date_label}')]"
            ).first,
        ]

        last_error = None
        for cell in candidate_cells:
            try:
                if cell.count() > 0:
                    cell.wait_for(state="visible", timeout=3000)
                    return cell
            except Exception as e:
                last_error = e

        row = employee_text.locator("xpath=ancestor::tr[1]").first
        if row.count() > 0:
            fallback_cells = row.locator(
                "*[self::td or self::div][contains(@class,'schedule') or contains(@class,'cell') or contains(@class,'roster')]"
            )
            if fallback_cells.count() > 0:
                return fallback_cells.nth(0)

        if last_error:
            logger.warning(f"按 DOM 未找到排班单元格，将回退坐标点击: {last_error}")
        return None

    def _按坐标点击员工当天排班单元格(self, employee_name: str, target_date: date):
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

        target_x = header_box["x"] + (header_box["width"] / 2)
        target_y = employee_box["y"] + (employee_box["height"] / 2)

        shift_blocks = self.page.locator("text=/^(通班|早班|晚班|例休|取消排班)$/")
        best_block = None
        best_score = None
        column_tolerance = max(header_box["width"], 40)
        row_tolerance = max(employee_box["height"] * 1.5, 45)
        for index in range(shift_blocks.count()):
            block = shift_blocks.nth(index)
            try:
                box = block.bounding_box()
            except Exception:
                box = None
            if not box:
                continue

            center_x = box["x"] + (box["width"] / 2)
            center_y = box["y"] + (box["height"] / 2)
            if abs(center_x - target_x) > column_tolerance:
                continue
            if abs(center_y - target_y) > row_tolerance:
                continue

            score = abs(center_x - target_x) + (abs(center_y - target_y) * 2)

            if best_score is None or score < best_score:
                best_score = score
                best_block = block

        if best_block is not None and best_score is not None:
            best_block.click(force=True)
            logger.info(
                f"已点击员工当天排班区域中的可编辑块，员工: {employee_name}，日期: {date_label}，匹配分数: {best_score:.1f}"
            )
            return

        click_x = target_x
        click_y = target_y
        self.page.mouse.click(click_x, click_y)
        logger.info(
            f"已按员工行与日期列交叉坐标点击排班区域，员工: {employee_name}，日期: {date_label}，坐标: ({click_x:.1f}, {click_y:.1f})"
        )

    def _进入批量取消模式(self):
        self.批量取消按钮.wait_for(state="visible", timeout=10000)
        self.批量取消按钮.click()
        self.page.wait_for_timeout(500)
        logger.info("已进入批量取消模式")

    def _选择批量取消日期(self, row_index: int, target_dates: list[date]):
        for target_date in target_dates:
            date_label = target_date.strftime("%m月%d日")
            self._选择日期表头复选框(date_label)

            self.page.wait_for_timeout(300)

        logger.info(
            f"已选中批量取消日期，行号参数未使用: {row_index}，日期: {[d.strftime('%m月%d日') for d in target_dates]}"
        )

    def _选择日期表头复选框(self, date_label: str):
        date_header = self.page.get_by_text(date_label, exact=True).first
        date_header.wait_for(state="visible", timeout=10000)
        date_header.scroll_into_view_if_needed()

        container = self._获取日期表头容器(date_header, date_label)
        if container is not None and self._点击日期头复选框(container, date_label):
            return

        header_box = date_header.bounding_box()
        if not header_box:
            raise AssertionError(f"无法获取日期[{date_label}]位置")

        checkbox_x = max(header_box["x"] - 26, 1)
        checkbox_y = header_box["y"] + min(header_box["height"] / 2, 18)
        self.page.mouse.click(checkbox_x, checkbox_y)
        logger.info(f"日期[{date_label}]使用坐标方式点击表头复选框")

    def _获取日期表头容器(self, date_header: Locator, date_label: str) -> Locator | None:
        candidate_containers = [
            date_header.locator("xpath=ancestor::*[self::div or self::th][1]").first,
            date_header.locator("xpath=ancestor::*[self::div or self::th][2]").first,
            date_header.locator("xpath=ancestor::*[self::div or self::th][3]").first,
            self.page.locator(
                f"xpath=//*[normalize-space(text())='{date_label}']/ancestor::*[self::div or self::th][1]"
            ).first,
        ]

        for container in candidate_containers:
            try:
                if container.count() > 0 and container.is_visible():
                    return container
            except Exception:
                continue

        return None

    def _点击日期头复选框(self, container: Locator, date_label: str) -> bool:
        candidate_targets = [
            container.locator("input[type='checkbox']").first,
            container.locator(".el-checkbox__original").first,
            container.locator(".el-checkbox__inner").first,
            container.locator(".el-checkbox").first,
            container.locator("label").first,
        ]

        for target in candidate_targets:
            try:
                if target.count() == 0:
                    continue

                target.wait_for(state="visible", timeout=1000)
                tag_name = target.evaluate("(el) => el.tagName.toLowerCase()")
                input_type = target.evaluate("(el) => el.getAttribute('type') || ''")

                if tag_name == "input" and input_type == "checkbox":
                    try:
                        target.check(force=True)
                    except Exception:
                        target.click(force=True)
                else:
                    target.click(force=True)

                self.page.wait_for_timeout(150)
                if self._日期头已选中(container):
                    logger.info(f"日期[{date_label}]使用 DOM 表头复选框定位点击并校验成功")
                    return True
            except Exception:
                continue

        return False

    def _日期头已选中(self, container: Locator) -> bool:
        try:
            checked_input = container.locator("input[type='checkbox']:checked").first
            if checked_input.count() > 0:
                return True
        except Exception:
            pass

        checked_markers = [
            ".is-checked",
            ".el-checkbox__input.is-checked",
            "[aria-checked='true']",
        ]
        for selector in checked_markers:
            try:
                if container.locator(selector).count() > 0:
                    return True
            except Exception:
                continue
        return False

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

        confirm_button = tip_dialog.get_by_role("button", name="确定")
        if confirm_button.count() == 0:
            confirm_button = tip_dialog.locator('button:has-text("确定")').last

        confirm_button.click()
        tip_dialog.wait_for(state="hidden", timeout=10000)
        self.等待页面稳定()
        logger.info("已确认批量取消警告弹窗")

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

    def _上传排班文件(self, file_path: Path):
        file_input_candidates = [
            self.page.locator("input[type='file']").last,
            self.page.locator("input.el-upload__input").last,
        ]

        for file_input in file_input_candidates:
            try:
                if file_input.count() == 0:
                    continue
                file_input.set_input_files(str(file_path))
                self.page.wait_for_timeout(1000)
                self._校验文件已挂载(file_path.name)
                return
            except Exception:
                continue

        raise AssertionError("未找到可用的导入文件 input[type='file']")

    def _校验文件已挂载(self, file_name: str):
        upload_markers = [
            self.page.get_by_text(file_name, exact=False).first,
            self.page.locator(".el-upload-list__item-name").filter(has_text=file_name).first,
            self.page.locator(".el-upload-list").filter(has_text=file_name).first,
        ]

        for marker in upload_markers:
            try:
                if marker.count() == 0:
                    continue
                marker.wait_for(state="visible", timeout=3000)
                return
            except Exception:
                continue

        logger.warning(f"页面上暂未校验到上传文件名展示: {file_name}")

    def _点击确认导入(
        self,
        dialog: Locator,
        expected_total: int | None = None,
        expected_success: int | None = None,
        expected_failed: int = 0,
    ):
        confirm_button = dialog.get_by_role("button", name="确认导入").or_(
            dialog.get_by_text("确认导入", exact=True)
        ).or_(
            dialog.get_by_role("button", name="确定")
        ).or_(
            dialog.locator('button:has-text("确定")')
        ).first

        confirm_button.wait_for(state="visible", timeout=10000)
        confirm_button.click()
        self.page.wait_for_timeout(800)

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
        self._校验导入结果(
            expected_total=expected_total,
            expected_success=expected_success,
            expected_failed=expected_failed,
        )
        self.等待页面稳定()
        logger.info("已点击确认导入并关闭导入弹窗")

    def _校验导入结果(
        self,
        expected_total: int | None = None,
        expected_success: int | None = None,
        expected_failed: int = 0,
    ):
        result_dialog = self.page.locator(".el-dialog").filter(
            has=self.page.locator('.el-dialog__title:has-text("导入结果")')
        ).last
        result_dialog.wait_for(state="visible", timeout=15000)

        expect(result_dialog.get_by_text("导入完成", exact=False).first).to_be_visible()

        result_text_locator = result_dialog.get_by_text("共导入", exact=False).first
        result_text_locator.wait_for(state="visible", timeout=5000)
        result_text = "".join(result_text_locator.inner_text().split())

        if expected_total is not None:
            assert f"共导入{expected_total}条" in result_text, (
                f"导入结果总数不符合预期，实际: {result_text}"
            )
        if expected_success is not None:
            assert f"成功{expected_success}条" in result_text, (
                f"导入结果成功数不符合预期，实际: {result_text}"
            )
        assert f"失败{expected_failed}条" in result_text, (
            f"导入结果失败数不符合预期，实际: {result_text}"
        )

        close_button = result_dialog.locator(".el-dialog__headerbtn").first
        if close_button.count() > 0:
            close_button.click()
            result_dialog.wait_for(state="hidden", timeout=5000)
        logger.info(f"已校验导入结果弹窗: {result_text}")
