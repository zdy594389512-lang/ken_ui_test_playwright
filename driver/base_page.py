# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: base_page.py
@time: 2026-01-12 10:29
"""

from playwright.sync_api import Page, Locator, expect

from config import logger, config
from utils.decorators import no_locator


class BasePage:
    """所有页面的基类，包含通用方法"""

    def __init__(self, page: Page):
        self.page = page
        # 全局最大等待时间
        self.page.set_default_timeout(config.env_data.base.time_out)
        # 存储所有excel定义的locator
        self.locators = {}

    @no_locator
    def goto(self, url):
        """导航到指定URL"""
        self.page.goto(url, wait_until="networkidle")

    def click(self, loc: Locator):
        loc.click()

    def fill(self, loc: Locator, text: str = ""):
        loc.fill(text)

    def select(self, loc: Locator, value: str = ""):
        loc.select_option(value)

    def check(self, loc: Locator):
        loc.check()

    def clear(self, loc: Locator):
        loc.clear()

    def press(self, loc: Locator, key: str = ""):
        loc.press(key)

    def be_visible(self, loc: Locator):
        try:
            expect(loc).to_be_visible()
        except Exception as e:
            raise AssertionError(f"断言失败：元素 {loc} 不可见，找不到它！错误信息：{str(e)}") from e

    def not_be_visible(self, loc: Locator):
        try:
            expect(loc).not_to_be_visible()
        except Exception as e:
            raise AssertionError(f"断言失败：元素 {loc} 应隐藏才对！错误信息：{str(e)}") from e

    def contain_text(self, loc: Locator, substring: str = ""):
        try:
            expect(loc).to_contain_text(substring)
        except Exception as e:
            raise AssertionError(f"断言失败：元素没有包含指定文本 '{substring}'，错误信息：{str(e)}") from e

    def not_contain_text(self, loc: Locator, substring: str = ""):
        try:
            expect(loc).not_to_contain_text(substring)
        except Exception as e:
            raise AssertionError(f"断言失败：元素不应该有文本 '{substring}'，错误信息：{str(e)}") from e

    def do(self, action: str, loc: Locator, param: str | None = None):
        method = getattr(self, action)
        try:
            if hasattr(method, "_no_locator"):
                return method(param)
            elif param is not None:
                return method(loc, param)
            else:
                return method(loc)
        except AssertionError:
            logger.error(f"执行关键字方法失败:【 {str(method)}】")
            raise
