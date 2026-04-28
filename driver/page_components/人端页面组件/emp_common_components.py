# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: emp_common_components.py
@time: 2026-04-20 16:27
"""
import re
import time
from typing import Dict

from playwright.sync_api import Page

from config import logger


class EmpCommonComponents:

    def __init__(self, page: Page):
        self.page = page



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

            # 辅助函数：在 wheel 中点击目标文本（自动处理 '04' vs '4'）
            def select_in_wheel(wheel_locator, target_value: str, item_height=40):
                """
                精准选择 wheel 中的选项：通过滚动而非点击（避免 overlay 阻挡 + 不可见问题）
                :param wheel_locator: 滚轮容器 locator
                :param target_value: 目标文本，如 '2026', '05', '18'
                :param item_height: 每个选项高度（px），默认 40
                """
                try:
                    # 1. 获取所有选项的文本和 data-index
                    options_info = wheel_locator.locator("div[role='option']").evaluate_all(
                        "els => els.map(el => ({"
                        "  text: el.innerText.trim(),"
                        "  val: el.getAttribute('data-val'),"
                        "  index: parseInt(el.getAttribute('data-index') || '0')"
                        "}))"
                    )
                    logger.debug(f"选项列表: {options_info}")

                    # 2. 查找目标值（优先匹配 data-val，其次精确文本）
                    target_index = None
                    for i, opt in enumerate(options_info):
                        # 尝试 data-val 匹配（推荐）
                        if opt.get("val") == target_value:
                            target_index = i
                            break
                        # 精确文本匹配（注意：去除空格、前导零）
                        clean_text = opt["text"].strip()
                        if clean_text == target_value or clean_text == target_value.lstrip('0'):
                            target_index = i
                            break

                    if target_index is None:
                        available_texts = [opt["text"] for opt in options_info]
                        logger.warning(f"未找到 '{target_value}'，可用: {available_texts[:5]}")
                        return False

                    # 3. 计算滚动偏移量
                    scroll_top = target_index * item_height
                    logger.info(f"目标索引={target_index}，滚动到 scrollTop={scroll_top}px")

                    # 4. 用 JS 直接设置 scrollTop（绕过 overlay 和 click 限制）
                    wheel_locator.evaluate(f"el => el.scrollTop = {scroll_top}")

                    # 5. 等待滚动完成（可选）
                    self.page.wait_for_timeout(500)

                    # 6. 【可选】再尝试 click 一次确保选中（此时已可见）
                    try:
                        # 再次定位（可能 DOM 更新了）
                        final_option = wheel_locator.locator(f"div[role='option']:has-text('{target_value}')").first
                        if final_option.count() > 0:
                            final_option.click(force=True)
                    except:
                        pass

                    logger.info(f"✅ 成功滚动并选中: '{target_value}'")
                    return True

                except Exception as e:
                    logger.error(f"滚动选择失败: {e}", exc_info=True)
                    return False

            # 选择年
            logger.info(f"选择年份: {year}")
            if not select_in_wheel(year_wheel, year):
                raise Exception(f"年份 '{year}' 未找到")


            # 选择月（注意：有些 picker 月份带“月”字，如“4月”，但你的 HTML 显示是纯数字）
            logger.info(f"选择月份: {month}")
            if not select_in_wheel(month_wheel, month):
                # 尝试加“月”后缀（兼容不同版本）
                if not select_in_wheel(month_wheel, month + "月"):
                    raise Exception(f"月份 '{month}' 未找到")

            # 选择日
            logger.info(f"选择日期: {day}")
            if not select_in_wheel(day_wheel, day):
                raise Exception(f"日期 '{day}' 未找到")

            self.page.wait_for_timeout(30000)
            logger.info(f"成功选择日期: {year}-{month}-{day}")
            return {"success": True, "message": f"成功选择日期: {year}-{month}-{day}"}

        except Exception as e:
            logger.error(f"选择日期失败: {e}", exc_info=True)
            return {"success": False, "message": str(e)}


    def 人端预约日期选择器_up(self, year: str, month: str, day: str) -> Dict:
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

            # 辅助函数：在 wheel 中点击目标文本（自动处理 '04' vs '4'）
            def select_in_wheel(wheel_locator, target_value: str):
                # # 标准化：去掉前导零（如 '04' → '4'），但保留 '00'
                # norm_target = target_value.lstrip('0') or '0'

                option = wheel_locator.get_by_role("option", name=target_value, exact=True)
                # option = wheel_locator.locator(f"div[role='option']:has-text('{target_value}')")
                # option = wheel_locator.locator(f"div[role='option']").filter(has_text=re.compile(rf"^{target_value}$"))

                # # 尝试匹配两种格式
                # option = wheel_locator.locator(f"div[role='option']:has-text('{norm_target}')")
                # if option.count() == 0:
                #     # fallback: 用原始值匹配（如 '04'）
                #     option = wheel_locator.locator(f"div[role='option']:has-text('{target_value}')")

                if option.count() == 1:
                    logger.info(f"找到选项 '{target_value}'")
                    # 滚动到可见
                    option.scroll_into_view_if_needed(timeout=2000)
                    option.click()
                    self.page.wait_for_timeout(300)
                    return True
                elif option.count() == 3:
                    logger.info(f"找到{option.count()}个选项 '{target_value}'，点击第二个")
                    # 选择月时，会匹配多个，点击第二个
                    option = wheel_locator.locator(f"div[role='option']:has-text('{target_value}')").nth(1)
                    option.scroll_into_view_if_needed(timeout=2000)
                    option.click()
                    self.page.wait_for_timeout(300)
                    return True
                elif option.count() == 2:
                    logger.info(f"找到{option.count()}个选项 '{target_value}'，点击第一个")
                    # 选择月时，会匹配多个，点击第二个
                    option = wheel_locator.locator(f"div[role='option']:has-text('{target_value}')").nth(1)
                    option.scroll_into_view_if_needed(timeout=2000)
                    option.click()
                    self.page.wait_for_timeout(300)
                    return True
                else:
                    available = wheel_locator.locator("div[role='option']").all_inner_texts()
                    logger.warning(f"未找到选项 '{target_value}'，可用选项: {available[:5]}")
                    return False

            # 选择年
            logger.info(f"选择年份: {year}")
            if not select_in_wheel(year_wheel, year):
                raise Exception(f"年份 '{year}' 未找到")


            # 选择月（注意：有些 picker 月份带“月”字，如“4月”，但你的 HTML 显示是纯数字）
            logger.info(f"选择月份: {month}")
            if not select_in_wheel(month_wheel, month):
                # 尝试加“月”后缀（兼容不同版本）
                if not select_in_wheel(month_wheel, month + "月"):
                    raise Exception(f"月份 '{month}' 未找到")

            # 选择日
            logger.info(f"选择日期: {day}")
            if not select_in_wheel(day_wheel, day):
                raise Exception(f"日期 '{day}' 未找到")

            self.page.wait_for_timeout(30000)
            logger.info(f"成功选择日期: {year}-{month}-{day}")
            return {"success": True, "message": f"成功选择日期: {year}-{month}-{day}"}

        except Exception as e:
            logger.error(f"选择日期失败: {e}", exc_info=True)
            return {"success": False, "message": str(e)}



    def 人端预约日期选择器_ori(self, year: str, month: str, day: str) -> Dict:
        """移动端选择预约日期
        :param year: 年，如 '2026'
        :param month: 月，如 '04'
        :param day: 日，如 '18'
        :return: {"success": bool, "message": str}
        """
        confirm_button = self.page.get_by_role("button", name="确定")
        try:
            # 定位年月日选择器
            year_selector = confirm_button.locator("../../..").locator("div.mbsc-sc-whl-w.mbsc-dt-whl-y").locator("div[aria-selected='true']")
            month_selector = confirm_button.locator("../../..").locator("div.mbsc-sc-whl-w.mbsc-dt-whl-m").locator("div[aria-selected='true']").nth(1)
            day_selector = confirm_button.locator("../../..").locator("div.mbsc-sc-whl-w.mbsc-dt-whl-d").locator("div[aria-selected='true']")

            logger.info(f"当前年份：{year_selector.inner_text().strip()}")
            logger.info(f"当前月份：{month_selector.inner_text().strip().replace('月', '')}")
            logger.info(f"当前日期：{day_selector.inner_text().strip()}")

            # 处理年份选择 - 通过滚动操作
            current_year = int(year_selector.inner_text().strip())
            target_year = int(year)
            year_diff = target_year - current_year

            if year_diff != 0:
                logger.info(f"需要选择的年份：{target_year}，当前年份：{current_year}，差异：{year_diff}")

                # 移动端通过滚动来选择年份
                for _ in range(abs(year_diff)):
                    if year_diff > 0:
                        # 向下滚动选择更大的年份
                        self.page.mouse.wheel(0, 50)
                    else:
                        # 向上滚动选择更小的年份
                        self.page.mouse.wheel(0, -50)
                    self.page.wait_for_timeout(300)

            # 处理月份选择 - 通过滚动操作
            current_month = int(month_selector.inner_text().strip().replace("月", ""))
            target_month = int(month)
            month_diff = target_month - current_month

            if month_diff != 0:
                logger.info(f"需要选择的月份：{target_month}，当前月份：{current_month}，差异：{month_diff}")

                # 移动端通过滚动来选择月份
                for _ in range(abs(month_diff)):
                    if month_diff > 0:
                        # 向下滚动选择更大的月份
                        self.page.mouse.wheel(0, 50)
                    else:
                        # 向上滚动选择更小的月份
                        self.page.mouse.wheel(0, -50)
                    self.page.wait_for_timeout(300)

            # 选择具体日期
            day_locator = self.page.locator(f"text={day}")
            if day_locator.count() > 0:
                day_locator.first.click()
                self.page.wait_for_timeout(200)
            else:
                logger.warning(f"未找到目标日期: {day}")
                return {"success": False, "message": f"未找到目标日期: {day}"}

            logger.info(f"成功选择日期: {year}-{month}-{day}")
            return {"success": True, "message": f"成功选择日期: {year}-{month}-{day}"}

        except Exception as e:
            return {"success": False, "message": f"选择日期失败: {str(e)}"}

