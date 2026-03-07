# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: gen_test_dynamic.py
@time: 2026-01-19 09:52
"""

import allure
from playwright.sync_api import Page

from config import logger, config
from driver.base_page import BasePage
from dto_and_enum.excel_case_dto import TestStep
from utils.playwright_utils import highlight_shot


def locator_factory(expr: str):
    def _make(page: Page):
        safe = {"page": page, "get_by_role": page.get_by_role,
                "get_by_text": page.get_by_text, "get_by_label": page.get_by_label,
                "get_by_placeholder": page.get_by_placeholder, "locator": page.locator}
        return eval(expr, {"__builtins__": {}}, safe)

    return _make


def run_step(page: Page, step: TestStep):
    bp = BasePage(page)

    # 如果方法被标记为 no_locator，则不解析 locator
    if hasattr(getattr(bp, step.action), "_no_locator"):
        loc = None
    else:
        loc = locator_factory(step.locator)(page)

    step_info = step.case_step_name or step.locator + " - " + step.action
    logger.info(f"尝试执行excel驱动的测试步骤： {step_info}")
    with allure.step(step_info):
        # 业务步骤
        try:

            if loc is not None and step.screenshot == "Y":
                # 等待元素稳定后再截图
                from playwright.sync_api import expect
                # 检查元素是否仍在DOM中
                expect(loc).to_be_attached(timeout=config.env_data.base.time_out)
                # 截图
                highlight_shot(loc)

            # 真正的业务步骤
            bp.do(step.action, loc, step.argument)
        except AssertionError:
            # 断言失败，直接抛出failed
            logger.error(f"步骤【{step_info}】断言失败")
            raise
        except Exception as e:
            logger.error(f"步骤【{step_info}】操作异常: {e}")
            # 使套件broken
            raise AssertionError(f"步骤【{step_info}】操作异常: {e}") from e
