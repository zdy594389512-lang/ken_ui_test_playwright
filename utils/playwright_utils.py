# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: playwright_utils.py
@time: 2026-01-19 09:59
"""
import allure
from playwright.sync_api import Locator
from playwright.sync_api import Page

from config import logger
from utils.common_utils import now_time


def highlight_shot(loc: Locator) -> bytes:
    """高亮元素并返回 PNG 字节"""

    if loc is None:
        logger.warning("警告: 定位器为空，跳过高亮截图")
        return

    try:
        # 1. 高亮
        loc.evaluate("element => { element.style.outline = '3px solid #f00'; }")

        # 2. 截图
        png_bytes = loc.page.screenshot(full_page=False)
        # 3. 取消高亮
        loc.evaluate("element => { element.style.outline = ''; }")

        # 4. 写 Allure
        allure.attach(
            png_bytes,
            name=f"步骤高亮_{now_time(file_name=True)}",
            attachment_type=allure.attachment_type.PNG
        )
        logger.info(f"高亮截图: {loc}")
        return png_bytes
    except Exception as e:
        logger.error(f"高亮或截图失败: {e}")
        raise


def _snapshot_when_failed(page: Page, failed_info: str):
    png_bytes = page.screenshot(full_page=False)
    try:
        allure.attach(
            png_bytes,
            name=failed_info,
            attachment_type=allure.attachment_type.PNG
        )
    except ModuleNotFoundError:
        pass
